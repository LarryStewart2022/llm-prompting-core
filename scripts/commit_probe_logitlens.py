import argparse, json, torch
from transformer_lens import HookedTransformer

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="pythia-160m")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--target_id", type=int, required=True)
    ap.add_argument("--out", default="tmp/module1/commit_probe_logitlens.json")
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    m = HookedTransformer.from_pretrained(args.model, device=device, dtype=torch.float32)
    toks = m.to_tokens(args.prompt)
    with torch.no_grad():
        _, cache = m.run_with_cache(toks)

    layer_ps = []
    for L in range(m.cfg.n_layers):
        resid = cache[("resid_post", L)]  # (1, seq, d_model)
        logits = m.unembed(m.ln_final(resid))  # (1, seq, vocab)
        p = logits.softmax(-1)[0, -1, args.target_id].item()
        layer_ps.append(p)

    with torch.no_grad():
        final_p = m(toks)[:,-1,:].softmax(-1)[0, args.target_id].item()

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


