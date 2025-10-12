#!/usr/bin/env python3
from __future__ import annotations
import argparse, pathlib, json, os, sys, time

sys.path.append(str(pathlib.Path(__file__).parent.parent))
from llm.ollama_client import generate as ollama_generate, DEFAULT_MODEL_NAME


def read_text(p: pathlib.Path) -> str:
    return p.read_text(encoding="utf-8")


def inject(doc: str, prompt_template: str) -> str:
    return prompt_template.replace("{{LONG_DOC_CONTENT_HERE}}", doc)


def split_system_user(prompt: str) -> tuple[str, str]:
    system = "You must follow the prompt exactly and produce only the requested output."
    user = prompt
    return system, user


def call_ollama(model: str, prompt: str, temperature: float, top_p: float, seed: int, stop: list[str], max_tokens: int) -> str:
    options = {
        "temperature": temperature,
        "top_p": top_p,
        "seed": seed,
        "num_predict": max_tokens,
        "stop": stop,
    }
    resp = ollama_generate(prompt=prompt, model=model or DEFAULT_MODEL_NAME, options=options, stream=False)
    txt = (resp.get("response") or "").strip()
    return txt


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True, help="Prompt template path (txt)")
    ap.add_argument("--doc", default="data/longctx/dev.txt", help="Long document path")
    ap.add_argument("--out", required=True, help="Output dir")
    ap.add_argument("--seeds", nargs="+", type=int, default=[42,43,44,45,46])
    ap.add_argument("--model", default=os.environ.get("OLLAMA_MODEL", DEFAULT_MODEL_NAME))
    ap.add_argument("--max_tokens", type=int, default=256)
    args = ap.parse_args()

    outdir = pathlib.Path(args.out).resolve(); outdir.mkdir(parents=True, exist_ok=True)
    doc = read_text(pathlib.Path(args.doc).resolve())
    prompt_template = read_text(pathlib.Path(args.prompt).resolve())
    prompt = inject(doc, prompt_template)

    # Deterministic decoding — must match our decoding policy
    temperature, top_p, stop = 0.0, 1.0, ["END_OF_INSTRUCTIONS"]

    records = []
    for seed in args.seeds:
        txt = call_ollama(args.model, prompt, temperature, top_p, seed, stop, args.max_tokens)
        of = outdir / f"out_seed{seed}.out"
        of.write_text(txt, encoding="utf-8")
        records.append({"seed": seed, "output_path": str(of)})

    summary = {"prompt_path": str(pathlib.Path(args.prompt).resolve()),
               "doc_path": str(pathlib.Path(args.doc).resolve()),
               "model": args.model,
               "seeds": args.seeds,
               "n_outputs": len(records),
               "generated_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    (outdir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[ok] wrote {outdir} with {len(records)} outputs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


