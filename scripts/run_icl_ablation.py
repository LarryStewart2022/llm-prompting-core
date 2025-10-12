import argparse, json, itertools, os, random
os.environ.setdefault("TRANSFORMERS_NO_TORCHVISION", "1")
os.environ.setdefault("TORCHVISION_DISABLE_NMS_OP", "1")
from pathlib import Path
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

def render_prompt(task_header, constraints, exemplars, x, end_marker):
    lines = [task_header.strip(), constraints.strip()]
    if exemplars:
        lines.append("### EXAMPLES")
        for e in exemplars:
            lines.append(f"Input: {e['input']}\nOutput: {e['label']}")
    lines += ["### QUERY", f"Input: {x}"]
    # Edge pin: restate the single most critical constraint just before output
    lines.append("### EDGE-PIN")
    lines.append("Output exactly one line (ASCII-only, Title Case; no punctuation) OR `UNKNOWN`.")
    lines.append("Output:")
    if end_marker:
        lines.append(end_marker)
    return "\n".join(lines)

def gen(model, tok, prompt, cfg):
    ipt = tok(prompt, return_tensors="pt").to(model.device)
    # Deterministic decoding for this task to reduce variance
    out = model.generate(
        **ipt,
        do_sample=False,
        temperature=0.0,
        top_p=1.0,
        max_new_tokens=min(10, cfg["profiles"]["default"].get("max_new_tokens", 128)),
    )
    txt = tok.decode(out[0], skip_special_tokens=True)
    stop_seqs = cfg["profiles"]["default"].get("stop_sequences", [])
    # Prefer an explicit stop if present
    if "END_OF_INSTRUCTIONS" not in stop_seqs:
        stop_seqs = ["END_OF_INSTRUCTIONS"] + stop_seqs
    stop = stop_seqs[0] if stop_seqs else "\n"
    return txt.split("Output:")[-1].split(stop)[0].strip()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--dev", default="data/icl/dev.jsonl")
    ap.add_argument("--exemplars", default="prompts/examples/fewshot.jsonl")
    ap.add_argument("--decoding", default="configs/decoding.yaml")
    ap.add_argument("--shots", nargs="+", type=int, default=[0,1,2])
    ap.add_argument("--seeds", nargs="+", type=int, default=[1,2,3,4,5])
    ap.add_argument("--out", default="results/module3/icl_runs.jsonl")
    ap.add_argument("--end_marker", default="")
    ap.add_argument("--exemplar_mode", choices=["file", "policy1", "policy2"], default="file",
                    help="Use exemplars from file or synthetic policy-only exemplars")
    ap.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    ap.add_argument("--max_samples", type=int, default=0, help="Limit number of dev examples (0 = all)")
    args = ap.parse_args()

    import yaml
    cfg = yaml.safe_load(open(args.decoding))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    dev = [json.loads(l) for l in open(args.dev) if l.strip()]
    if args.max_samples and args.max_samples > 0:
        dev = dev[: args.max_samples]
    exs = [json.loads(l) for l in open(args.exemplars) if l.strip()]
    # Override with policy-only exemplars if requested
    if args.exemplar_mode == "policy1":
        exs = [{"input": "<Country>", "label": "UNKNOWN"}]
    elif args.exemplar_mode == "policy2":
        exs = [
            {"input": "<Country>", "label": "UNKNOWN"},
            {"input": "South Africa", "label": "UNKNOWN"},
        ]

    if args.device == "cpu":
        device = "cpu"
    elif args.device == "cuda":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    else:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(args.model, use_fast=True)
    mdl = AutoModelForCausalLM.from_pretrained(
        args.model,
        torch_dtype=(torch.float16 if device == "cuda" else None),
    ).to(device).eval()

    task_header = "[INSTRUCTIONS]\nYou map country names to their capital cities."
    constraints = "\n".join([
        "[CONSTRAINTS]",
        "- Output ONLY the capital city name on a single line; no extra words and no punctuation.",
        "- Canonicalization: ASCII only (strip diacritics); Title Case (each word capitalized, others lowercase).",
        "- If the input is unknown or ambiguous, output exactly: UNKNOWN",
        "- Tokenization: Normalize Unicode (NFC). Do not use NBSP (non-breaking space).",
        "- Determinism: follow the exemplar’s format exactly.",
    ])

    with open(args.out, "w") as w:
        for nshot in args.shots:
            ex_subset = exs[:nshot]
            orders = [ex_subset] if nshot <= 1 else list(itertools.permutations(ex_subset))
            for seed in args.seeds:
                random.seed(seed)
                for order in orders:
                    for d in dev:
                        p = render_prompt(task_header, constraints, list(order), d["input"], args.end_marker)
                        y = gen(mdl, tok, p, cfg)
                        rec = {
                            "id": d["id"],
                            "nshot": nshot,
                            "order": [e["input"] for e in order],
                            "seed": seed,
                            "input": d["input"],
                            "label": d["label"],
                            "pred": y,
                        }
                        w.write(json.dumps(rec) + "\n")


