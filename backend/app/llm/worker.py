"""One isolated, time-limited local inference. Never load model-supplied Python."""

import sys
from pathlib import Path

from app.llm.local import SYSTEM


def main():
    from mlx_lm import generate, load

    path = Path(sys.argv[1])
    model, tokenizer = load(str(path), tokenizer_config={"trust_remote_code": False})
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": sys.stdin.read()},
    ]
    tokens = tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=True)
    if len(tokens) > 12000:
        raise ValueError("Input limit exceeded")
    print(generate(model, tokenizer, prompt=tokens, max_tokens=180, verbose=False))


if __name__ == "__main__":
    main()
