import os, sys
os.environ.setdefault("TRANSFORMERS_NO_TORCHVISION", "1")
os.environ.setdefault("TORCHVISION_DISABLE_NMS_OP", "1")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "third_party"))
import json, unicodedata, argparse
from transformers import AutoTokenizer
from pathlib import Path

def normalize(s, form="NFC"):
    return unicodedata.normalize(form, s)

def audit_line(tok, s):
    ids = tok.encode(s, add_special_tokens=False)
    return {"text": s, "tokens": tok.convert_ids_to_tokens(ids), "len": len(ids)}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--input", default="data/dev.jsonl")
    ap.add_argument("--form", default="NFC")
    ap.add_argument("--out", default="results/module0/tokenize_audit.jsonl")
    args = ap.parse_args()

    tok = AutoTokenizer.from_pretrained(args.model, use_fast=True)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    with open(args.input) as f, open(args.out, "w") as w:
        for line in f:
            obj = json.loads(line)
            raw = obj["prompt"]
            norm = normalize(raw, args.form)
            for tag, txt in [("raw", raw), ("norm", norm)]:
                rec = {"id": obj.get("id"), "variant": tag}
                rec.update(audit_line(tok, txt))
                w.write(json.dumps(rec) + "\n")

