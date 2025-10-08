import argparse, json, torch
from transformer_lens import HookedTransformer
from tuned_lens.nn.lenses import TunedLens

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="pythia-160m")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--target_id", type=int, required=True)
    ap.add_argument("--out", default="tmp/module1/tuned_commit.json")
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    mdl = HookedTransformer.from_pretrained(args.model, device=device, dtype=torch.float32)
    lens = TunedLens.from_model(mdl)

    toks = mdl.to_tokens(args.prompt)
    with torch.no_grad():
        _, cache = mdl.run_with_cache(toks)

    layer_ps = []
    for L in range(mdl.cfg.n_layers):
        resid = cache[("resid_post", L)]
        logits = lens[("ln", L)](resid)
        p = logits.softmax(-1)[0, -1, args.target_id].item()
        layer_ps.append(p)

    with torch.no_grad():
        final_p = mdl(toks)[:,-1,:].softmax(-1)[0, args.target_id].item()

    commit_layer = max(range(len(layer_ps)), key=lambda i: layer_ps[i]) if layer_ps else -1
    out = {
        "prompt": args.prompt,
        "model": args.model,
        "target_id": args.target_id,
        "p_target_final": final_p,
        "p_target_by_layer": layer_ps,
        "commit_layer": commit_layer,
        "p_at_commit": (layer_ps[commit_layer] if commit_layer >= 0 else None),
    }
    print(json.dumps(out, indent=2))
    with open(args.out, "w") as f:
        json.dump(out, f, indent=2)

if __name__ == "__main__":
    main()


