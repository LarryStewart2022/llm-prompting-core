from typing import Dict, Any
import torch
from transformer_lens import HookedTransformer

def get_layerwise_topk(model_name: str, prompt: str, k: int = 5) -> Dict[str, Any]:
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = HookedTransformer.from_pretrained(model_name, device=device, dtype=torch.float32)
    tokens = model.to_tokens(prompt)
    with torch.no_grad():
        cache = model.run_with_cache(tokens)
    result = {}
    for l in range(model.cfg.n_layers):
        resid = cache[("resid_post", l)]
        logits = model.unembed(model.ln_final(resid))
        vals, idx = torch.topk(logits[0, -1], k=k)
        result[str(l)] = [(int(i), float(v)) for v, i in zip(vals, idx)]
    return result

