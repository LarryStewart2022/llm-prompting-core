import argparse, json
import torch
from transformer_lens import HookedTransformer

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="pythia-160m")  # compatible with TLens
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", default="results/module1/logit_lens.json")
    args = ap.parse_args()

    model = HookedTransformer.from_pretrained(
        args.model,
        device="cuda" if torch.cuda.is_available() else "cpu",
        dtype=torch.float32,
    )
    tokens = model.to_tokens(args.prompt)
    with torch.no_grad():
        _, cache = model.run_with_cache(tokens)
    logits_per_layer = {}
    for l in range(model.cfg.n_layers):
        resid = cache[("resid_post", l)]
        logits = model.unembed(model.ln_final(resid))  # tuned lens analog would use learned projectors
        top = torch.topk(logits[0,-1], k=5)
        logits_per_layer[str(l)] = [(int(i), float(v)) for v,i in zip(top.values, top.indices)]
    with open(args.out, "w") as f:
        json.dump({"prompt": args.prompt, "topk_by_layer": logits_per_layer}, f, indent=2)

