import argparse, json

def load_jsonl(path):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)

def heuristic_score(output_text: str) -> float:
    # crude: shorter, more recent text weighted (favor end-pinned clarity)
    return len(output_text.strip())

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--position_results", default="results/module2/position_sweep.jsonl")
    ap.add_argument("--out", default="results/module2/analysis_summary.json")
    args = ap.parse_args()

    data = list(load_jsonl(args.position_results))
    by_pos = {"start": [], "middle": [], "end": []}
    for r in data:
        pos = r.get("position")
        out = r.get("output", "")
        if pos in by_pos:
            by_pos[pos].append(heuristic_score(out))

    avg = {k: (sum(v)/len(v) if v else 0.0) for k,v in by_pos.items()}
    # Recommend edge pinning if end >= middle (proxy for better conditioned outputs)
    recommend_edge_pinning = (avg.get("end",0) >= avg.get("middle",0))
    result = {"avg_scores": avg, "recommend_edge_pinning": recommend_edge_pinning}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))

