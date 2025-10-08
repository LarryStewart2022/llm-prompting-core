## Module 1 — Negative Example (Diffuse Commitment)

**Setup**
- **Model**: `pythia-160m` and `pythia-410m`
- **Prompts**: `Q: Capital of France? A:` and `Q: Capital of France?\nA:`
- **Target token**: `" Paris"` (id 7785)
- **Diagnostics**: Tuned/Logit Lens commit layer, single-layer ablations (FFN/Attention), cumulative attention ablations top-down.

**Findings**
- **Commit layers**: 160m → L=10; 410m → L=21 (p_at_commit≈0.0127; final p≈0.00916).
- **Ablations**:
  - Single-layer FFN and Attention at commit layers: **Δp_target = 0.0**.
  - Cumulative Attention (410m, L=21→16): **Δp_target = 0.0**.
- **Conclusion**: The model’s commitment is **diffuse/compensated** across upper layers/heads for these facts/prompts; no single sublayer is individually causal.

**Implications (ties back to course policy)**
- The **constraints-first** and **edge-pinning** policies remain valid: they target global attention/recency biases and FFN memory use, **without relying** on a single causal layer.
- This example teaches that **not all facts localize cleanly**—an expected outcome at smaller scales or low base probabilities. The framework is robust to such cases.

**Record (brief)**
- Commit layer(s), base `p_target`, and **all Δp_target = 0.0** for tested ablations.
- One-liner: “For 160m/410m on Paris prompts, commitment is diffuse; policies apply regardless (constraints-first + edge-pinning).”

---

## Module 3 — ICL Circuits (Execution Checklist)

**Prepare**
- Create 3–5 minimal exemplars for a simple task (e.g., word translation, list sorting).
- Fix a dev set (n≈100) for evaluation.

**Run**
1. **Order/Count Ablations**
   - 0/1/2-shot; shuffle exemplar order.
   - Record accuracy, variance; keep decoding pinned (from Module 0).
2. **Robustness**
   - Insert one misleading/irrelevant exemplar; measure degradation or resilience.
3. **(Optional) TLens snapshot**
   - Capture where copying behavior appears (induction-style heads) to illustrate mechanism.

**Decide**
- Include exemplars **only if** they yield a statistically significant gain and low variance; otherwise prefer zero-shot + constraints-first.


