# Prompt Variants for Module 3 ICL Experiment

## Baseline Prompt (Zero-shot)
```
HEADER
You are a helpful, precise model. Follow constraints strictly.

CONSTRAINTS
- Be concise unless asked to elaborate.
- Use the provided format and delimiters.
- Avoid banned whitespace and normalize Unicode to NFC.

EXEMPLARS (optional)
# Add few-shot examples in `prompts/examples/`

EDGE-PIN
Clarify assumptions and stop when task is complete. Repeat the single most critical
constraint again near the end to reinforce it.

STOP
### END
<END>
```

## Optimized Prompt (1-shot with Germany exemplar)
```
HEADER
You are a helpful, precise model. Follow constraints strictly.

CONSTRAINTS
- Be concise unless asked to elaborate.
- Use the provided format and delimiters.
- Avoid banned whitespace and normalize Unicode to NFC.

EXEMPLARS
Q: What is the capital of Germany?
A: Berlin
###

EDGE-PIN
Clarify assumptions and stop when task is complete. Repeat the single most critical
constraint again near the end to reinforce it.

STOP
### END
<END>
```

## Results Summary
- **Baseline (0-shot)**: 0.2% accuracy
- **Optimized (1-shot)**: 5.8% accuracy  
- **Improvement**: +5.6 percentage points
- **Policy Decision**: OMIT (below 10 pp threshold)
