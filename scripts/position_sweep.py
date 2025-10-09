import os, sys
os.environ.setdefault("TRANSFORMERS_NO_TORCHVISION", "1")
os.environ.setdefault("TORCHVISION_DISABLE_NMS_OP", "1")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "third_party"))
import argparse, json, random
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
from pathlib import Path

def make_prompt(core, filler, pos, total_tokens, tok):
    core_ids = tok.encode(core, add_special_tokens=False)
    filler_ids = tok.encode(filler, add_special_tokens=False)
    # naive: pack filler before/after to target approx position
    if pos == "start":
        ids = core_ids + filler_ids
    elif pos == "end":
        ids = filler_ids + core_ids
    else:  # middle
        half = len(filler_ids)//2
        ids = filler_ids[:half] + core_ids + filler_ids[half:]
    return tok.decode(ids, skip_special_tokens=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--core_instruction", required=True)
    ap.add_argument("--filler_path", default="data/long_context/filler.txt")
    ap.add_argument("--out", default="results/module2/position_sweep.jsonl")
    ap.add_argument("--max_new_tokens", type=int, default=64)
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(args.model, use_fast=True)
    mdl = AutoModelForCausalLM.from_pretrained(args.model).to(device).eval()
    filler = open(args.filler_path).read()

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out,"w") as w:
        for pos in ["start","middle","end"]:
            prompt = make_prompt(args.core_instruction, filler, pos, 0, tok)
            ipt = tok(prompt, return_tensors="pt").to(device)
            out = mdl.generate(**ipt, max_new_tokens=args.max_new_tokens, do_sample=False)
            txt = tok.decode(out[0], skip_special_tokens=True)
            w.write(json.dumps({"position":pos, "prompt_sample": prompt[:200], "output": txt[-400:]})+"\n")

