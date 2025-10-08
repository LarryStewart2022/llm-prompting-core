import argparse, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

def read_jsonl(path):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)

def audit_nbsp_and_token_lengths(records):
    has_nbsp = 0
    token_lens = []
    for r in records:
        text = r.get("text", "")
        has_nbsp += ("\u00A0" in text)
        token_lens.append(r.get("len", 0))
    return has_nbsp, token_lens

def pick_delimiter(candidate_tokens):
    # Heuristic: prefer delimiters that are short (<=2 tokens) and uncommon in text
    # This function expects precomputed token lengths per delimiter if available; here we approximate.
    scored = []
    for delim, lengths in candidate_tokens.items():
        avg_len = statistics.mean(lengths) if lengths else 9e9
        # lower is better
        scored.append((avg_len, delim))
    scored.sort()
    return scored[0][1] if scored else None

def analyze_decoding_variance(path):
    # Measures output length variance per strategy as a simple proxy
    by_strategy = defaultdict(list)
    for r in read_jsonl(path):
        strat = r.get("strategy", "?")
        txt = r.get("text", "")
        by_strategy[strat].append(len(txt))
    summary = {}
    for k, v in by_strategy.items():
        if len(v) >= 2:
            summary[k] = {
                "n": len(v),
                "mean_len": statistics.mean(v),
                "stdev_len": statistics.stdev(v),
            }
        else:
            summary[k] = {"n": len(v), "mean_len": (v[0] if v else 0), "stdev_len": 0.0}
    # choose lowest variance as default
    choice = None
    if summary:
        choice = min(summary.items(), key=lambda kv: kv[1]["stdev_len"])[0]
    return summary, choice

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--token_audit", default="results/module0/tokenize_audit.jsonl")
    ap.add_argument("--decoding", default="results/module0/decoding_sweep.jsonl")
    ap.add_argument("--out", default="results/module0/analysis_summary.json")
    args = ap.parse_args()

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    # Token audit
    audit_records = list(read_jsonl(args.token_audit))
    has_nbsp, token_lens = audit_nbsp_and_token_lengths(audit_records)

    # Delimiter heuristic placeholder: without per-delimiter tokenization, report guidance only
    candidate_tokens = {"###": [1,1], "@@": [1,1], "<END>": [1,1], "<|END|>": [2,2], "§§§": [1,1]}
    delimiter_choice = pick_delimiter(candidate_tokens)

    # Decoding variance
    dec_summary, decoding_choice = analyze_decoding_variance(args.decoding)

    result = {
        "has_nbsp": bool(has_nbsp),
        "token_len_mean": (sum(token_lens)/len(token_lens)) if token_lens else 0,
        "delimiter_choice": delimiter_choice,
        "decoding_summary": dec_summary,
        "decoding_choice": decoding_choice,
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))

