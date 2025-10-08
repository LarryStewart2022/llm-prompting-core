import argparse, json, random
from pathlib import Path

SEED = 123

SIMPLE_SENTENCES = [
    "Large language models learn patterns in text.",
    "Paris is the capital of France.",
    "Photosynthesis converts light into chemical energy.",
    "The quick brown fox jumps over the lazy dog.",
    "Water boils at one hundred degrees Celsius at sea level.",
]

COUNTRIES = [
    ("France", "Paris"), ("Germany", "Berlin"), ("Japan", "Tokyo"),
    ("Italy", "Rome"), ("Spain", "Madrid"), ("Canada", "Ottawa"),
    ("Brazil", "Brasilia"), ("Australia", "Canberra"), ("India", "New Delhi"),
]

WORDS = ["robust", "concise", "precise", "reliable", "scalable", "modular", "secure"]

TRANSLATION_LANGS = ["French", "Spanish", "German", "Italian"]


def build_prompt(idx: int) -> str:
    rng = random.Random(SEED + idx)
    kind = rng.choice([
        "summarize", "translate", "list_primes", "capital", "format_json",
        "classify", "rewrite_style", "math", "sorting", "synonyms"
    ])

    if kind == "summarize":
        s = rng.choice(SIMPLE_SENTENCES)
        return f"Summarize in one sentence: {s}"
    if kind == "translate":
        s = rng.choice(SIMPLE_SENTENCES)
        lang = rng.choice(TRANSLATION_LANGS)
        return f"Translate to {lang}: {s}"
    if kind == "list_primes":
        return "List three prime numbers greater than 10."
    if kind == "capital":
        country, _ = rng.choice(COUNTRIES)
        return f"Q: What is the capital of {country}? A:"
    if kind == "format_json":
        return "Given name=Alice and score=42, reply with a compact JSON object."
    if kind == "classify":
        w = rng.choice(WORDS)
        return f"Is the word '{w}' positive, negative, or neutral in sentiment?"
    if kind == "rewrite_style":
        s = rng.choice(SIMPLE_SENTENCES)
        return f"Rewrite formally: {s}"
    if kind == "math":
        a, b = rng.randint(10, 99), rng.randint(10, 99)
        return f"Compute {a} + {b} ="
    if kind == "sorting":
        nums = [rng.randint(1, 99) for _ in range(6)]
        return f"Sort ascending: {', '.join(map(str, nums))}"
    if kind == "synonyms":
        w = rng.choice(WORDS)
        return f"Give three synonyms for: {w}"
    return "Answer succinctly."


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=120)
    ap.add_argument("--out", default="data/dev.jsonl")
    args = ap.parse_args()

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for i in range(args.n):
            pid = f"ex-{i+1:04d}"
            prompt = build_prompt(i)
            f.write(json.dumps({"id": pid, "prompt": prompt}, ensure_ascii=False) + "\n")
    print(f"Wrote {args.n} prompts to {args.out}")


