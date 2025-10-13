#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, os, pathlib, sys, unicodedata

sys.path.append(str(pathlib.Path(__file__).parent.parent))
from llm.ollama_client import generate as ollama_generate, DEFAULT_MODEL_NAME


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def read_text(p: pathlib.Path) -> str:
    return nfc(p.read_text(encoding="utf-8"))


def inject(template: str, scenario: str) -> str:
    return template.replace("{{SCENARIO}}", scenario)


def split_system_user(prompt: str) -> tuple[str, str]:
    system = "Follow the prompt exactly; output STRICT JSON only."
    user = prompt
    return system, user


def call_ollama(model: str, prompt: str, seed: int, max_tokens: int = 800) -> str:
    options = {
        "temperature": 0.0,
        "top_p": 1.0,
        "seed": seed,
        "num_predict": max_tokens,
        "stop": ["END_OF_INSTRUCTIONS"],
    }
    resp = ollama_generate(prompt=prompt, model=model or DEFAULT_MODEL_NAME, options=options, stream=False)
    txt = (resp.get("response") or "").strip()
    return txt


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True, help="agentic skeleton template (txt)")
    ap.add_argument("--scenario", required=True, help="scenario file (txt/md)")
    ap.add_argument("--out", required=True, help="output dir (runs/optimized or runs/baseline)")
    ap.add_argument("--seeds", nargs="+", type=int, default=[42,43,44,45,46])
    ap.add_argument("--model", default=os.environ.get("OLLAMA_MODEL", DEFAULT_MODEL_NAME))
    args = ap.parse_args()

    prompt_t = read_text(pathlib.Path(args.prompt).resolve())
    scenario = read_text(pathlib.Path(args.scenario).resolve())
    prompt = inject(prompt_t, scenario)
    # The longctx runner does not use system/user separation when calling Ollama; keep consistent
    _sys, _user = split_system_user(prompt)
    full_prompt = f"{_sys}\n\n{_user}"

    outdir = pathlib.Path(args.out).resolve(); outdir.mkdir(parents=True, exist_ok=True)

    for seed in args.seeds:
        txt = call_ollama(args.model, full_prompt, seed, max_tokens=800)
        if txt.startswith("```"):
            t = txt.strip("` \n")
            if t.lower().startswith("json"):
                txt = t[4:].lstrip()
            else:
                txt = t
        try:
            obj = json.loads(txt)
        except Exception:
            obj = {"_raw": txt}
        (outdir / f"out_seed{seed}.json").write_text(json.dumps(obj, indent=2), encoding="utf-8")

    print(f"[ok] wrote agentic outputs → {outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


