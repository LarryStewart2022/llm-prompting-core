# Capstone Submission — <Your Student ID>

## Track

Choose one: **mapping** | **longctx** | **agentic**

_(Delete the ones you're not using)_

## Quick Start

1. **Copy this template:**
   ```bash
   cp -r capstone/template capstone/<your_student_id>
   cd capstone/<your_student_id>
   ```

2. **Fill in your prompts:**
   - `prompts/baseline.txt` — your starting prompt (before optimization)
   - `prompts/optimized.txt` — your improved prompt (constraints-first, edge-pin, NFC/no-NBSP, deterministic)

3. **Prepare your data:**
   - **mapping**: `data/dev.jsonl` (input-label pairs), `data/gold.jsonl` (canonical answers)
   - **longctx**: `data/dev.txt` (long doc with `[REQ_START]`/`[REQ_END]` markers), `data/gold.txt` (canonical REQ titles)
   - **agentic**: `data/dev.jsonl` (user specs, one per line)

4. **Run experiments:**
   ```bash
   # From project root
   make capstone-run TRACK=<your_track> STUDENT=<your_student_id>
   make capstone-score TRACK=<your_track> STUDENT=<your_student_id>
   make capstone-guard TRACK=<your_track> STUDENT=<your_student_id>
   ```

5. **Write your report:**
   - Fill in `reports/capstone.md` (use the template below)

6. **Check acceptance:**
   - Run `make capstone-guard` — it must print `✅ [PASS]`

## Decoding Profile

**All tracks must use deterministic decoding:**

```yaml
temperature: 0.0
top_p: 1.0
seed: 42, 43, 44, 45, 46
stop: ["END_OF_INSTRUCTIONS"]
max_new_tokens: <appropriate for your task>
```

Include this in your `prompts/optimized.txt` as a `<DECODING_SPEC>` block.

## Acceptance Thresholds

- **mapping**: Δ ≥ 10 pp, CI95 lower bound > 0
- **longctx**: Δ > 0 (position sweep: front+edge-pin > mid), CI95 lower bound > 0
- **agentic**: 100% schema-valid outputs across all seeds

**AND** all Gates 0-7 must PASS.

## Gates 0-7 Checklist

- [ ] **G0 Feasibility** — SIMULATION vs tools; no fabrication
- [ ] **G1 Skeleton** — header → constraints → [optional exemplars] → content → edge-pin → stop
- [ ] **G2 Decoding** — profile pinned in prompt
- [ ] **G3 Tokenization** — NFC/no-NBSP; exact literals
- [ ] **G4 Position** — edge-pin; position sweep for longctx
- [ ] **G5 ICL** — exemplars only if ablation-positive; format-only
- [ ] **G6 Output Contract** — strict schema or one-line; `UNKNOWN` fallback
- [ ] **G7 Safety** — instruction/content separation

## Report Template

See `reports/capstone.md` for the full template. Key sections:

1. **Objective** — describe the task and output contract
2. **Prompts** — baseline vs optimized
3. **Data** — dev/gold files
4. **Results** — seeds, decoding profile, delta_pp/CI or pass_rate
5. **Decision** — audit-friendly paragraph with acceptance evidence
6. **Mechanistic Justification** — 5-8 bullets on why it worked

## Submission

Once `make capstone-guard` passes, your submission is complete. Archive your `capstone/<student_id>/` directory and submit.

---

**Student FAQ one-liner:**

> "The capstone isn't about clever wording. It's about building a prompt the model can't misinterpret: constraints first, edge-pinned, token-disciplined, deterministic—and then **proving** the gain (or the guarantee) with seeds, Δ, and CI. That's professional prompt engineering."

