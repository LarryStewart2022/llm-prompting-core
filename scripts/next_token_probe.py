import argparse, json, torch
from transformer_lens import HookedTransformer

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="pythia-160m")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--target_id", type=int, required=True)
    ap.add_argument("--topk", type=int, default=10)
    ap.add_argument("--out", default="tmp/module1/next_token_probe.json")
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = HookedTransformer.from_pretrained(args.model, device=device, dtype=torch.float32)
    tokens = model.to_tokens(args.prompt)
    with torch.no_grad():
        logits = model(tokens)[:,-1,:]
        probs = logits.softmax(-1)[0]
        vals, idx = torch.topk(probs, k=args.topk)
    top = [(int(i), float(v)) for v, i in zip(vals, idx)]
    out = {
        "prompt": args.prompt,
        "target_id": args.target_id,
        "p_target": float(probs[args.target_id].item()),
        "topk": top,
    }
    print(json.dumps(out, indent=2))
    with open(args.out, "w") as f:
        json.dump(out, f, indent=2)


