import argparse, json, torch
from transformer_lens import HookedTransformer

def zero_attn_out_at_layers(model, layers):
    for L in layers:
        model.W_O[L].data.zero_()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="pythia-160m")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--layers", nargs="+", type=int, default=[-1,-2])
    ap.add_argument("--target_id", type=int, required=True)
    ap.add_argument("--out", default="tmp/module1/attn_ablation.json")
    args = ap.parse_args()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    base = HookedTransformer.from_pretrained(args.model, device=dev, dtype=torch.float32)
    toks = base.to_tokens(args.prompt)
    with torch.no_grad():
        base_p = base(toks)[:,-1,:].softmax(-1)[0, args.target_id].item()

    abl = HookedTransformer.from_pretrained(args.model, device=dev, dtype=torch.float32)
    zero_attn_out_at_layers(abl, [l % abl.cfg.n_layers for l in args.layers])
    with torch.no_grad():
        abl_p = abl(toks)[:,-1,:].softmax(-1)[0, args.target_id].item()

    out = {
        "prompt": args.prompt,
        "model": args.model,
        "layers": args.layers,
        "target_id": args.target_id,
        "base_p_target": base_p,
        "abl_p_target": abl_p,
        "delta": abl_p - base_p,
    }
    print(json.dumps(out, indent=2))
    with open(args.out, "w") as f:
        json.dump(out, f, indent=2)


