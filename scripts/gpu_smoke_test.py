import argparse, time, json
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import yaml

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="EleutherAI/pythia-410m")
    ap.add_argument("--decoding", default="configs/decoding.yaml")
    ap.add_argument("--prompt", default="[INSTRUCTIONS]\nSay hello.\n[CONSTRAINTS]\n- Keep it short.\n### QUERY\nInput: test\nOutput:")
    args = ap.parse_args()

    cfg = yaml.safe_load(open(args.decoding))
    prof = cfg["profiles"]["default"]

    cuda_ok = torch.cuda.is_available()
    num_dev = torch.cuda.device_count()
    gpus = [torch.cuda.get_device_name(i) for i in range(num_dev)] if cuda_ok else []

    device = "cuda" if cuda_ok else "cpu"
    dtype = torch.float16 if device == "cuda" else None

    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(args.model, use_fast=True)
    mdl = AutoModelForCausalLM.from_pretrained(args.model, torch_dtype=dtype).to(device).eval()
    load_s = time.time() - t0

    ipt = tok(args.prompt, return_tensors="pt").to(device)
    gen_cfg = dict(
        do_sample=prof["do_sample"],
        temperature=prof["temperature"],
        top_p=prof["top_p"],
        max_new_tokens=min(64, prof.get("max_new_tokens", 128)),
    )
    g0 = time.time()
    out = mdl.generate(**ipt, **gen_cfg)
    g1 = time.time()
    txt = tok.decode(out[0], skip_special_tokens=True)
    gen_s = g1 - g0
    new_tokens = out.shape[-1] - ipt["input_ids"].shape[-1]
    tps = (new_tokens / gen_s) if gen_s > 0 else 0.0

    result = {
        "cuda_available": cuda_ok,
        "num_devices": num_dev,
        "devices": gpus,
        "load_seconds": round(load_s, 3),
        "gen_seconds": round(gen_s, 3),
        "new_tokens": int(new_tokens),
        "tokens_per_second": round(tps, 2),
        "sample_output_tail": txt[-120:],
    }
    print(json.dumps(result, indent=2))


