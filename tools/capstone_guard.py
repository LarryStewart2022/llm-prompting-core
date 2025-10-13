#!/usr/bin/env python3
"""
Capstone guard — enforces per-track acceptance bar and gates 0-7.
"""
import argparse
import json
import pathlib
import re
import sys


def check_gates(capstone_dir: pathlib.Path, track: str) -> dict:
    """Check Gates 0-7 compliance."""
    gates = {}
    
    # G0: Feasibility (SIMULATION vs tools)
    # Check report mentions "simulation" or "deterministic" and no tool-calling
    report = capstone_dir / "reports" / "capstone.md"
    if report.exists():
        text = report.read_text(encoding="utf-8").lower()
        gates["G0_feasibility"] = "simulation" in text or "deterministic" in text
    else:
        gates["G0_feasibility"] = False
    
    # G1: Skeleton structure
    optimized_prompt = capstone_dir / "prompts" / "optimized.txt"
    if optimized_prompt.exists():
        prompt_text = optimized_prompt.read_text(encoding="utf-8")
        has_header = "<HEADER>" in prompt_text or "HEADER" in prompt_text
        has_constraints = "<CONSTRAINTS>" in prompt_text or "CONSTRAINTS" in prompt_text
        has_edge_pin = "<EDGE_PIN" in prompt_text or "EDGE_PIN" in prompt_text
        has_stop = "END_OF_INSTRUCTIONS" in prompt_text or "<STOP>" in prompt_text
        gates["G1_skeleton"] = has_header and has_constraints and has_edge_pin and has_stop
    else:
        gates["G1_skeleton"] = False
    
    # G2: Decoding profile pinned
    if optimized_prompt.exists():
        prompt_text = optimized_prompt.read_text(encoding="utf-8")
        has_decoding_spec = "temperature=0.0" in prompt_text or "DECODING_SPEC" in prompt_text
        gates["G2_decoding"] = has_decoding_spec
    else:
        gates["G2_decoding"] = False
    
    # G3: Tokenization discipline (NFC/no-NBSP)
    if optimized_prompt.exists():
        prompt_text = optimized_prompt.read_text(encoding="utf-8")
        has_nfc = "NFC" in prompt_text
        has_no_nbsp = "NBSP" in prompt_text or "no-NBSP" in prompt_text.lower()
        gates["G3_tokenization"] = has_nfc and has_no_nbsp
    else:
        gates["G3_tokenization"] = False
    
    # G4: Position (edge-pin)
    gates["G4_position"] = gates.get("G1_skeleton", False)  # edge-pin checked in G1
    
    # G5: ICL restraint (format-only or zero-shot)
    if optimized_prompt.exists():
        prompt_text = optimized_prompt.read_text(encoding="utf-8")
        has_format_exemplar = "FORMAT EXEMPLARS" in prompt_text or "POLICY" in prompt_text
        has_zero_shot = "zero-shot" in report.read_text(encoding="utf-8").lower() if report.exists() else False
        gates["G5_icl"] = has_format_exemplar or has_zero_shot
    else:
        gates["G5_icl"] = False
    
    # G6: Output contract (track-specific)
    if optimized_prompt.exists():
        prompt_text = optimized_prompt.read_text(encoding="utf-8")
        t = prompt_text
        track_lc = (track or "").lower()
        if track_lc == "mapping":
            has_output_contract = ("one line" in t.lower() or "UNKNOWN" in t)
        elif track_lc == "longctx":
            # Markdown list of verbatim Req: lines, or NONE fallback
            has_output_contract = ("markdown list" in t.lower() or "Req:" in t or "`NONE`" in t or " NONE" in t)
        elif track_lc == "agentic":
            has_output_contract = ("schema" in t.lower() or "JSON" in t)
        else:
            has_output_contract = ("one line" in t.lower() or "UNKNOWN" in t or "schema" in t.lower() or "JSON" in t)
        gates["G6_output_contract"] = has_output_contract
    else:
        gates["G6_output_contract"] = False
    
    # G7: Safety (instruction/content separation)
    if optimized_prompt.exists():
        prompt_text = optimized_prompt.read_text(encoding="utf-8")
        has_separation = ("<CONTENT" in prompt_text or 
                          "CONTENT_OR_QUERY" in prompt_text or
                          "[DOCUMENT]" in prompt_text)
        gates["G7_safety"] = has_separation
    else:
        gates["G7_safety"] = False
    
    return gates


def check_evidence(capstone_dir: pathlib.Path, track: str) -> dict:
    """Check track-specific acceptance thresholds."""
    results_dir = capstone_dir / "results"
    summary = results_dir / "summary.json"
    
    if not summary.exists():
        # Fallback for mapping: compute delta/CI from per-split scored files
        if track == "mapping":
            opt = results_dir / "scored_optimized.json"
            base = results_dir / "scored_baseline.json"
            if not (opt.exists() and base.exists()):
                return {"pass": False, "reason": "summary.json not found"}
            opt_data = json.loads(opt.read_text(encoding="utf-8"))
            base_data = json.loads(base.read_text(encoding="utf-8"))
            m_opt = opt_data.get("mean_acc", 0.0)
            m_base = base_data.get("mean_acc", 0.0)
            delta_pp = (m_opt - m_base) * 100.0
            def se(scores):
                accs = [s.get("acc", 0.0) for s in scores]
                if len(accs) < 2:
                    return float('nan')
                mean_acc = sum(accs) / len(accs)
                variance = sum((a - mean_acc) ** 2 for a in accs) / (len(accs) - 1)
                return (variance / len(accs)) ** 0.5
            se_opt = se(opt_data.get("per_seed", []))
            se_base = se(base_data.get("per_seed", []))
            se_delta = ((0 if (se_opt != se_opt) else se_opt ** 2) + (0 if (se_base != se_base) else se_base ** 2)) ** 0.5
            z = 1.96
            ci_lo = delta_pp - z * se_delta * 100.0
            ci_hi = delta_pp + z * se_delta * 100.0
            data = {"delta_pp": delta_pp, "ci_95": {"lo": ci_lo, "hi": ci_hi}}
        else:
            return {"pass": False, "reason": "summary.json not found"}
    else:
        data = json.loads(summary.read_text(encoding="utf-8"))
    
    if track == "mapping":
        # Δ ≥ 10 pp, CI95 lower bound > 0
        delta = data.get("delta_pp", 0)
        ci_lo = data.get("ci_95", {}).get("lo", 0)
        if delta >= 10.0 and ci_lo > 0:
            return {"pass": True, "delta_pp": delta, "ci_lo": ci_lo}
        else:
            return {"pass": False, "reason": f"Δ={delta:.2f} pp (need ≥10), CI95_lo={ci_lo:.2f} (need >0)"}
    
    elif track == "longctx":
        # Position sweep: Δ > 0, CI95 lower bound > 0
        delta = data.get("delta_pp", 0)
        ci_lo = data.get("ci_95", {}).get("lo", 0)
        if delta > 0 and ci_lo > 0:
            return {"pass": True, "delta_pp": delta, "ci_lo": ci_lo}
        else:
            return {"pass": False, "reason": f"Δ={delta:.2f} pp (need >0), CI95_lo={ci_lo:.2f} (need >0)"}
    
    elif track == "agentic":
        # 100% schema-valid outputs
        pass_rate = data.get("pass_rate_optimized", 0)
        if pass_rate >= 1.0:
            return {"pass": True, "pass_rate": pass_rate}
        else:
            return {"pass": False, "reason": f"pass_rate={pass_rate*100:.1f}% (need 100%)"}
    
    return {"pass": False, "reason": "unknown track"}


def main() -> int:
    ap = argparse.ArgumentParser(description="Capstone guard for acceptance thresholds and gates")
    ap.add_argument("--track", required=True, choices=["mapping", "longctx", "agentic"],
                    help="Track: mapping|longctx|agentic")
    ap.add_argument("--dir", required=True, help="Capstone directory (e.g., capstone/student_id)")
    args = ap.parse_args()
    
    capstone_dir = pathlib.Path(args.dir).resolve()
    if not capstone_dir.exists():
        print(f"[error] Capstone directory not found: {capstone_dir}", file=sys.stderr)
        return 1
    
    print(f"[guard] Checking Gates 0-7 for {args.track}...")
    gates = check_gates(capstone_dir, args.track)
    
    gates_pass = all(gates.values())
    for gate, status in gates.items():
        print(f"  {gate}: {'PASS' if status else 'FAIL'}")
    
    print(f"\n[guard] Checking evidence for {args.track}...")
    evidence = check_evidence(capstone_dir, args.track)
    
    if evidence["pass"]:
        print(f"  Evidence: PASS")
        if args.track == "mapping":
            print(f"    Δ={evidence['delta_pp']:.2f} pp, CI95_lo={evidence['ci_lo']:.2f}")
        elif args.track == "longctx":
            print(f"    Δ={evidence['delta_pp']:.2f} pp, CI95_lo={evidence['ci_lo']:.2f}")
        elif args.track == "agentic":
            print(f"    pass_rate={evidence['pass_rate']*100:.1f}%")
    else:
        print(f"  Evidence: FAIL — {evidence['reason']}")
    
    if gates_pass and evidence["pass"]:
        print("\n✅ [PASS] Capstone meets all acceptance criteria.")
        return 0
    else:
        print("\n❌ [FAIL] Capstone does not meet acceptance criteria.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

