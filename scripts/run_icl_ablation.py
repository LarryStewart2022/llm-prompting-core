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
    lines += ["### QUERY", f"Input: {x}", "Output:"]
    if end_marker:
        lines.append(end_marker)
    return "\n".join(lines)

def gen(model, tok, prompt, cfg):
    ipt = tok(prompt, return_tensors="pt").to(model.device)
    out = model.generate(
        **ipt,
        do_sample=cfg["profiles"]["default"]["do_sample"],
        temperature=cfg["profiles"]["default"]["temperature"],
        top_p=cfg["profiles"]["default"]["top_p"],
        max_new_tokens=cfg["profiles"]["default"]["max_new_tokens"],
    )
    txt = tok.decode(out[0], skip_special_tokens=True)
    stop_seqs = cfg["profiles"]["default"].get("stop_sequences", [])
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
    args = ap.parse_args()

    import yaml
    cfg = yaml.safe_load(open(args.decoding))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    dev = [json.loads(l) for l in open(args.dev) if l.strip()]
    exs = [json.loads(l) for l in open(args.exemplars) if l.strip()]

    device = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(args.model, use_fast=True)
    mdl = AutoModelForCausalLM.from_pretrained(
        args.model,
        torch_dtype=(torch.float16 if device == "cuda" else None),
    ).to(device).eval()

    task_header = "[INSTRUCTIONS]\nPerform deterministic mapping from Input to Output."
    constraints = "[CONSTRAINTS]\n- Output must be the exact canonical label."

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


