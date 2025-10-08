import argparse, json, torch
from transformer_lens import HookedTransformer

def zero_ffn_at_layers(model, layers):
    for L in layers:
        W_in = model.W_in[L]; W_out = model.W_out[L]; b_in = model.b_in[L]; b_out = model.b_out[L]
        W_in.data.zero_(); W_out.data.zero_(); b_in.data.zero_(); b_out.data.zero_()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="pythia-160m")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--layers", nargs="+", type=int, default=[-1,-2])  # last two layers
    ap.add_argument("--out", default="results/module1/ffn_ablation.json")
    ap.add_argument("--target_id", type=int, default=7785, help="token id for target token, e.g., ' Paris' -> 7785")
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    base = HookedTransformer.from_pretrained(args.model, device=device, dtype=torch.float32)
    tokens = base.to_tokens(args.prompt)

    with torch.no_grad():
        base_logits = base(tokens)[:,-1,:]              # (batch, vocab)
        base_probs  = base_logits.softmax(-1)
        base_max    = float(base_probs.max().item())
        base_target = float(base_probs[0, args.target_id].item())

    ablated = HookedTransformer.from_pretrained(args.model, device=device, dtype=torch.float32)
    zero_ffn_at_layers(ablated, [l % ablated.cfg.n_layers for l in args.layers])
    with torch.no_grad():
        abl_logits = ablated(tokens)[:,-1,:]
        abl_probs  = abl_logits.softmax(-1)
        abl_max    = float(abl_probs.max().item())
        abl_target = float(abl_probs[0, args.target_id].item())

    out = {
        "prompt": args.prompt,
        "model": args.model,
        "layers_ablated": args.layers,
        "target_id": args.target_id,
        "base": {"p_max": base_max, "p_target": base_target},
        "ablated": {"p_max": abl_max, "p_target": abl_target},
        "delta": {
            "p_max": abl_max - base_max,
            "p_target": abl_target - base_target
        }
    }
    with open(args.out,"w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))

