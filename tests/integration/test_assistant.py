from unittest.mock import Mock

import pytest
from app.api.main import app, catalog
from app.llm.local import LocalModel
from app.repositories.local import Local
from fastapi.testclient import TestClient

RAW = b"Quantity,Price,Note\n2,5,private-123\n3,0,secret\n,2,x"
PRODUCT = {"op": "*", "left": "c0", "right": "c1", "name": "Gross"}


@pytest.fixture
def assistant(tmp_path):
    model = Mock()
    app.dependency_overrides[catalog] = lambda: Local(tmp_path)
    app.dependency_overrides[LocalModel] = lambda: model
    try:
        with TestClient(app, headers={"X-Ops-Session": "a" * 64}) as client:
            p = client.post(
                "/api/v1/import",
                files={"file": ("test.csv", RAW)},
                data={"options": '{"publish":true}'},
            ).json()
            yield client, "/api/v1/datasets/" + p["id"] + "/assistant", model
    finally:
        app.dependency_overrides.clear()


def test_interrupt_refine_recover_and_approve(assistant):
    client, url, model = assistant
    model.interpret.side_effect = [
        {"op": "clarify", "question": "Which columns?"},
        PRODUCT,
        dict(PRODUCT, op="percent", name="Ratio"),
    ]
    first = client.post(url, json={"requirement": "Calculate a product"}).json()
    assert first["status"] == "clarify"
    path = url + "/" + first["thread"]
    assert client.post(path, json={"action": "approve", "revision": 1}).status_code == 422
    assert client.get(path, headers={"X-Ops-Session": "b" * 64}).status_code == 404
    second = client.post(
        path, json={"action": "refine", "revision": 1, "feedback": "Quantity times Price"}
    ).json()
    assert second["preview"]["rows"] == [[2, 5, 10], [3, 0, 0], [None, 2, None]]
    assert not second["executed"] and not second["approved"]
    assert client.get(path).json()["preview"] == second["preview"]
    third = client.post(
        path, json={"action": "refine", "revision": 2, "feedback": "Quantity as a percent of Price"}
    ).json()
    assert third["preview"]["rows"] == [[2, 5, 40], [3, 0, None], [None, 2, None]]
    assert third["preview"]["warnings"]
    assert client.post(path, json={"action": "approve", "revision": 2}).status_code == 422
    assert (
        client.post(path, json={"action": "approve", "revision": 3, "spec": {}}).status_code == 422
    )
    approved = client.post(path, json={"action": "approve", "revision": 3}).json()
    assert approved["status"] == "applied" and approved["executed"]
    assert approved["proposal"] == third["proposal"]
    assert client.post(path, json={"action": "approve", "revision": 3}).status_code == 422
    assert client.get(url.removesuffix("/assistant") + "/original").content == RAW
    assert model.interpret.call_count == 3
    payload = model.interpret.call_args.args[0]
    assert "private-123" not in str(payload) and "secret" not in str(payload)
    assert "Quantity times Price" in str(payload)
    assert payload["requirement"] == "Calculate a product"


def test_metric_and_prior_formula(assistant):
    client, url, model = assistant
    model.interpret.return_value = {"op": "average", "left": "f0", "name": "Mean gross"}
    launch = {"requirement": "Average Gross", "formulas": [dict(PRODUCT, id="f0")]}
    result = client.post(url, json=launch).json()
    assert result["preview"]["metric"] == 5
    assert result["proposal"]["spec"]["agg"] == "average"
    assert client.post(
        url + "/" + result["thread"], json={"action": "approve", "revision": 1}
    ).json()["executed"]


@pytest.mark.parametrize(
    "reply",
    [
        {"op": "unsupported"},
        {"op": "exec", "code": "print(1)"},
        dict(PRODUCT, left="c2"),
        dict(PRODUCT, right="c9"),
        dict(PRODUCT, name="Price"),
    ],
)
def test_reject_and_cancel(assistant, reply):
    client, url, model = assistant
    model.interpret.return_value = reply
    r = client.post(url, json={"requirement": "Quantity times Price"}).json()
    assert r["status"] in ("clarify", "unsupported") and not r["proposal"]
    path = url + "/" + r["thread"]
    assert (
        client.post(path, json={"action": "cancel", "revision": 1}).json()["status"] == "cancelled"
    )
    assert client.get(path).status_code == 404


def test_stale_schema(assistant):
    client, url, model = assistant
    model.interpret.return_value = PRODUCT
    r = client.post(url, json={"requirement": "Quantity times Price"}).json()
    client.post(url.removesuffix("assistant") + "labels", json={"labels": {"c1": "Amount"}})
    assert (
        client.post(url + "/" + r["thread"], json={"action": "approve", "revision": 1}).status_code
        == 422
    )


@pytest.mark.parametrize(
    "request_text",
    [
        "Calculate something with Quantity and Price",
        "Multiply Quantity by Price and add Quantity",
        "Multiply Quantity by Price when Price is positive",
        "Multiply Quantity by Revenue",
    ],
)
def test_model_cannot_fill_in_missing_logic(assistant, request_text):
    client, url, model = assistant
    model.interpret.return_value = PRODUCT
    r = client.post(url, json={"requirement": request_text}).json()
    assert r["status"] in ("clarify", "unsupported") and not r["proposal"]


def test_invalid_existing_formula_rejected_before_inference(assistant):
    client, url, model = assistant
    response = client.post(
        url,
        json={
            "requirement": "Average Gross",
            "formulas": [dict(PRODUCT, id="f0", left="c9")],
        },
    )
    assert response.status_code == 422
    model.interpret.assert_not_called()
