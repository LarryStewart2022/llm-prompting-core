# Capstone Quick Reference Card

## 🎯 Your Goal

Build a prompt the model can't misinterpret, then **prove** it works with seeds, Δ, and CI.

---

## 📋 Checklist (Do These, Get PASS)

### 1. Choose Your Track
- [ ] **Mapping** (country→capital): Need Δ ≥ 10 pp, CI95_lo > 0
- [ ] **Longctx** (REQ extraction): Need Δ > 0 (front+edge > mid), CI95_lo > 0
- [ ] **Agentic** (JSON schema): Need 100% schema-valid outputs

### 2. Build Optimized Prompt (Gates 0-7)
```
<HEADER>
You <task>.

<CONSTRAINTS>
- NFC/no-NBSP
- One line OR strict schema
- UNKNOWN fallback

<CONTENT_OR_QUERY>
Input: <YOUR_INPUT>
Output:

<EDGE_PIN_RESTATEMENT>
<Repeat critical constraint>

<STOP>
END_OF_INSTRUCTIONS

<DECODING_SPEC>
temperature=0.0; seed=42; stop=["END_OF_INSTRUCTIONS"]
```

### 3. Prepare Data
- [ ] `data/dev.*` (NFC, no NBSP)
- [ ] `data/gold.*` (mapping/longctx only)

### 4. Run & Check
```bash
# From project root
make capstone-all TRACK=<your_track> STUDENT=<your_id>
```

### 5. Must Print This
```
✅ [PASS] Capstone meets all acceptance criteria.
```

---

## 🔑 The 7 Gates (All Must PASS)

| Gate | What to Check | Where to Look |
|------|---------------|---------------|
| **G0** | Simulation (not tools) | Report mentions "deterministic" |
| **G1** | Skeleton structure | `<HEADER>`, `<CONSTRAINTS>`, `<EDGE_PIN>`, `END_OF_INSTRUCTIONS` |
| **G2** | Decoding pinned | `temperature=0.0` in prompt |
| **G3** | Token discipline | "NFC" and "NBSP" in prompt |
| **G4** | Edge-pin present | Restatement near generation |
| **G5** | ICL restraint | Format-only OR zero-shot |
| **G6** | Output contract | "one line" OR "UNKNOWN" OR "schema" |
| **G7** | Safety | `<CONTENT_OR_QUERY>` block |

---

## 📊 Evidence Requirements

### Mapping
```json
{
  "delta_pp": 15.2,        // Must be ≥ 10
  "ci_95": { "lo": 10.5 }  // Must be > 0
}
```

### Longctx
```json
{
  "delta_pp": 25.0,        // Must be > 0
  "ci_95": { "lo": 18.0 }  // Must be > 0
}
```

### Agentic
```json
{
  "pass_rate_optimized": 1.0  // Must be 1.0 (100%)
}
```

---

## 🚫 Common Fails (How to Fix)

### ❌ "Δ too small"
**Fix:** Make constraints explicit at top AND edge-pin them near generation

### ❌ "CI lower bound ≤ 0"
**Fix:** Run more seeds (42-46); ensure deterministic (t=0.0)

### ❌ "Gate G1 FAIL: missing edge-pin"
**Fix:** Add `<EDGE_PIN_RESTATEMENT>` section before `<STOP>`

### ❌ "Gate G3 FAIL: no NFC/NBSP"
**Fix:** Add to `<CONSTRAINTS>`: "Normalize Unicode to NFC; do not use NBSP"

### ❌ "Gate G6 FAIL: no output contract"
**Fix:** Add to `<CONSTRAINTS>`: "Output exactly one line, or `UNKNOWN`"

### ❌ "Schema validation failed"
**Fix:** Be more explicit: "Output JSON with exactly these keys: `nodes`, `connections`"

---

## 💡 Pro Tips

### Why Edge-Pin Works
Model attention peaks at **start** (primacy) and **end** (recency). Mid-prompt constraints get lost.

### Why NFC/No-NBSP Matters
Hidden Unicode drift breaks exact-match scoring. NFC normalization + no non-breaking spaces = determinism.

### Why Zero-Shot Often Wins
Exemplars can leak knowledge or confuse format. If ablation shows Δ≈0, drop them.

### Why t=0.0 Is Critical
Temperature > 0 = sampling = variance. Capstone needs reproducibility, not creativity.

---

## 🎓 The One-Liner

> "Constraints first, edge-pinned, token-disciplined, deterministic—then **prove** it with seeds, Δ, and CI."

---

## 🆘 Need Help?

1. **Read the template**: `capstone/template/reports/capstone.md`
2. **See a passing example**: `releases/v1.1-skeleton/module4/`
3. **Check your guard output**: `make capstone-guard TRACK=... STUDENT=...`
4. **Review Gates 0-7**: `capstone/README.md`

---

## 📁 What to Submit

```
capstone/<your_id>/
├─ prompts/baseline.txt
├─ prompts/optimized.txt
├─ data/dev.* + gold.*
├─ runs/baseline/ + optimized/
├─ results/summary.json
└─ reports/capstone.md
```

**Final check:** `make capstone-guard` must print `✅ [PASS]`

---

## Version
- **Framework**: v1.1-skeleton
- **Seeds**: 42, 43, 44, 45, 46
- **Decoding**: temperature=0.0, stop=["END_OF_INSTRUCTIONS"]

