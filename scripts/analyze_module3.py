import argparse, json, collections, statistics as stats
from pathlib import Path

def acc(recs):
    return sum(1 for r in recs if r["pred"].strip() == r["label"].strip()) / max(1, len(recs))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/module3/icl_runs.jsonl")
    ap.add_argument("--out", default="results/module3/icl_summary.json")
    args = ap.parse_args()

    rows = [json.loads(l) for l in open(args.runs)]
    by = collections.defaultdict(list)
    for r in rows:
        key = (r["nshot"], tuple(r["order"]))
        by[key].append(r)
    summary = []
    for (nshot, order), recs in by.items():
        seeds = collections.defaultdict(list)
        for r in recs:
            seeds[r["seed"].__str__()].append(r)
        accs = [acc(v) for v in seeds.values()]
        summary.append({
            "nshot": nshot,
            "order": list(order),
            "mean_acc": (sum(accs) / len(accs)) if accs else 0.0,
            "stdev_acc": (stats.pstdev(accs) if len(accs) > 1 else 0.0),
            "n_seeds": len(accs),
        })
    best = sorted(summary, key=lambda x: (-x["mean_acc"], x["stdev_acc"]))[0] if summary else {}
    Path(Path(args.out).parent).mkdir(parents=True, exist_ok=True)
    json.dump({"summary": summary, "best": best}, open(args.out, "w"), indent=2)
    print(json.dumps({"best": best}, indent=2))


