from app.api.main import app, catalog
from app.repositories.local import Local
from fastapi.testclient import TestClient


def test_access_and_rejection(tmp_path):
    app.dependency_overrides[catalog] = lambda: Local(tmp_path)
    try:
        with TestClient(app, headers={"X-Ops-Session": "a" * 64}) as client:
            data = {"file": ("test.csv", b'Product,Sales\n"<b>box</b>",2\nB,3')}
            url = "/api/v1/import"
            assert (
                client.post(
                    url, files=data, headers={"Origin": "https://other.example"}
                ).status_code
                == 403
            )
            p = client.post(url, files=data, data={"options": '{"publish":true}'}).json()
            path = "/api/v1/datasets/" + p["id"]
            assert client.get(path).json()["rows"] == 2
            assert client.get(path, headers={"X-Ops-Session": "b" * 64}).status_code == 404
            labels = path + "/labels"
            change = {"labels": {"c1": "Revenue"}}
            denied = client.post(labels, json=change, headers={"X-Ops-Session": "b" * 64})
            assert denied.status_code == 404
            for bad in ({"c1": "product"}, {"c1": " "}, {"c9": "Other"}):
                assert client.post(labels, json={"labels": bad}).status_code == 422
            assert client.get(path).json()["columns"][1]["name"] == "Sales"
            assert client.post(labels, json=change).status_code == 200
            saved = client.get(path).json()["columns"][1]
            assert saved["original_name"] == "Sales" and saved["name"] == "Revenue"
            table = client.post(path + "/query", json={"chart": {"kind": "table", "title": "T"}})
            assert table.json()["labels"] == ["Product", "Revenue"]
            original = path + "/original"
            download = client.get(original)
            assert download.content == data["file"][1]
            assert download.headers["content-disposition"] == "attachment; filename*=UTF-8''test.csv"
            assert download.headers["cache-control"] == "no-store"
            denied = client.get(original, headers={"X-Ops-Session": "b" * 64})
            assert denied.status_code == 404
            assert "content-disposition" not in denied.headers
            source = tmp_path / "uploads" / p["id"]
            source.write_bytes(b"changed")
            assert client.get(original).status_code == 404
            source.unlink()
            assert client.get(original).status_code == 404
            query = path + "/query"
            assert client.post(query, json={"formulas": [{"op": "evaluate"}]}).status_code == 422
            assert (
                client.post(
                    query, json={"chart": {"kind": "bar", "title": "Bars", "x": "c0"}}
                ).json()["count"]
                == 2
            )
    finally:
        app.dependency_overrides.clear()
