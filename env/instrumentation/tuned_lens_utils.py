from typing import Dict, Any

try:
    from tuned_lens.nn.lenses import TunedLens
    from tuned_lens.nn.lenses import load
except Exception:  # keep optional
    TunedLens = None
    load = None

def is_tuned_lens_available() -> bool:
    return TunedLens is not None and load is not None


