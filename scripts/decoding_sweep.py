import os, sys
os.environ.setdefault("TRANSFORMERS_NO_TORCHVISION", "1")
os.environ.setdefault("TORCHVISION_DISABLE_NMS_OP", "1")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "third_party"))
import argparse, json, random, numpy as np
from pathlib import Path
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

def set_seed(seed):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--prompts", default="data/dev.jsonl")
    ap.add_argument("--out", default="results/module0/decoding_sweep.jsonl")
    ap.add_argument("--temperature", nargs="+", type=float, default=[0.0,0.2,0.3,0.7])
    ap.add_argument("--top_p", nargs="+", type=float, default=[0.9,0.95,1.0])
    ap.add_argument("--greedy", action="store_true")
    ap.add_argument("--beam", nargs="+", type=int, default=[2,5])
    ap.add_argument("--max_new_tokens", type=int, default=256)
    ap.add_argument("--seed", type=int, default=123)
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(args.model, use_fast=True)
    mdl = AutoModelForCausalLM.from_pretrained(args.model).to(device).eval()
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    set_seed(args.seed)

    with open(args.prompts) as f, open(args.out,"w") as w:
        for line in f:
            ex = json.loads(line)
            ipt = tok(ex["prompt"], return_tensors="pt").to(device)
            # greedy
            if args.greedy:
                out = mdl.generate(**ipt, do_sample=False, max_new_tokens=args.max_new_tokens)
                txt = tok.decode(out[0], skip_special_tokens=True)
                w.write(json.dumps({"id":ex.get("id"),"strategy":"greedy","text":txt})+"\n")
            # beam
            for b in args.beam:
                out = mdl.generate(**ipt, num_beams=b, do_sample=False, max_new_tokens=args.max_new_tokens)
                txt = tok.decode(out[0], skip_special_tokens=True)
                w.write(json.dumps({"id":ex.get("id"),"strategy":f"beam_{b}","text":txt})+"\n")
            # nucleus/temperature
            for t in args.temperature:
                for p in args.top_p:
                    out = mdl.generate(**ipt, do_sample=True, temperature=t, top_p=p,
                                       max_new_tokens=args.max_new_tokens)
                    txt = tok.decode(out[0], skip_special_tokens=True)
                    w.write(json.dumps({"id":ex.get("id"),"strategy":f"top_p_{p}_temp_{t}","text":txt})+"\n")

