"""Train two finite-context neural language models on a reproducible synthetic corpus."""

from hashlib import sha256
import json
from pathlib import Path

import numpy as np

VOCAB = "<bos> <eos> red blue green fox bird runs sleeps sings .".split()
BOS, EOS = 0, 1
CORPUS = [
    ("red fox runs .", 5),
    ("blue fox sleeps .", 3),
    ("green fox runs .", 1),
    ("red bird sleeps .", 2),
    ("blue bird sings .", 2),
    ("green bird sings .", 4),
]
PROMPTS = ["red fox", "blue fox", "red bird", "green bird", "blue", "green"]
EPOCHS = 650
RATE = 0.5
SEED = 931
DESTINATION = Path(__file__).resolve().parents[1] / "examples/replay/pair.json"


def encode(text: str) -> list[int]:
    return [VOCAB.index(token) for token in text.split()]


def train(context: int, hidden: int, seed: int) -> dict:
    x, y = [], []
    for text, times in CORPUS:
        sequence = [BOS] * context + encode(text) + [EOS]
        for i in range(context, len(sequence)):
            x.extend([sequence[i - context : i]] * times)
            y.extend([sequence[i]] * times)
    size = len(VOCAB)
    inputs = np.eye(size)[x].reshape(len(x), -1)
    labels = np.eye(size)[y]
    rng = np.random.default_rng(seed)
    weights = rng.normal(0, 0.2, (context * size, hidden))
    bias = np.zeros(hidden)
    output = rng.normal(0, 0.2, (hidden, size))
    offset = np.zeros(size)
    for _ in range(EPOCHS):
        state = np.tanh(inputs @ weights + bias)
        logits = state @ output + offset
        exps = np.exp(logits - logits.max(axis=1, keepdims=True))
        probabilities = exps / exps.sum(axis=1, keepdims=True)
        grad = (probabilities - labels) / len(y)
        grad_hidden = (grad @ output.T) * (1 - state**2)
        output -= RATE * (state.T @ grad)
        offset -= RATE * grad.sum(axis=0)
        weights -= RATE * (inputs.T @ grad_hidden)
        bias -= RATE * grad_hidden.sum(axis=0)
    model = {
        "format": "tiny-mlp/v1",
        "tokenizer": {"tokens": VOCAB, "bos_id": BOS, "eos_id": EOS},
        "input": weights.reshape(context, size, hidden).round(6).tolist(),
        "bias": bias.round(6).tolist(),
        "output": output.round(6).tolist(),
        "output_bias": offset.round(6).tolist(),
    }
    raw = json.dumps(model, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return {"sha256": sha256(raw).hexdigest(), "model": model}


def main() -> None:
    trace = {
        "target": train(context=3, hidden=12, seed=SEED),
        "draft": train(context=1, hidden=4, seed=SEED + 1),
        "depth": 2,
        "max_new_tokens": 8,
        "repeats": 7,
        "prompts": [{"id": text, "tokens": encode(text)} for text in PROMPTS],
    }
    DESTINATION.write_text(json.dumps(trace, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
