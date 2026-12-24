---
name: check-report
description: Reconcile the aggregate figures in the toxicology example and verify a proposed JSON summary.
---

# What was the testing denominator?

1. Use `examples/report-input.json` only. The figures are a snapshot from README.md · Demo output.
2. Read the corrected count alongside the number of comparisons in the report. Keep the units and source references together.
3. Run `python -m agents.report` and compare with `examples/report-result.json`.
4. To evaluate a model answer, pass its raw JSON to `python -m agents.report check` on standard input.
   Reject mismatched values, missing sources and changed review status.
5. Explain this limit: Statistical significance in synthetic data is not evidence of toxicity. Leave approval to a human.
