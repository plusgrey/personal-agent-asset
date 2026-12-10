---
name: researching
description: Conduct AI research from literature review and hypothesis generation through experimental code, benchmark verification, and a reproducible paper draft. Also use for focused evidence reviews, technical comparisons, or experiments.
---

# Researching

Use only the stages needed for the requested deliverable. For end-to-end research, do the next feasible step within the current task and budget instead of stopping at a proposal. Stop when the question is answered, the budget is exhausted, or a material dependency or permission is missing. Do not schedule future runs or publish or submit work without explicit authorization.

## Literature Review

Define the question and the evidence that would change the answer. Proactively search for the closest prior methods, strong baselines, and contradictory findings. For a substantial review, record the sources searched, queries, and cutoff date. For each relevant work, capture the claim, experimental setting, result, and limitation. Link primary sources; distinguish full-text evidence from abstract-only or inaccessible material. A gap in the search is not proof of novelty.

## Hypothesis and Method

Separate assumptions from hypotheses. Generate competing explanations or methods and give each a measurable prediction, comparator, and result that would refute it. Consolidate compatible ideas into the smallest method that tests the proposed contribution. Explain what it adds beyond the nearest prior work and why alternatives were deferred. Set the evaluation split, primary metric, and success criterion before inspecting held-out results. Label post-hoc ideas as exploratory.

## Implementation and Benchmarks

1. Implement or reuse a runnable baseline and implement the proposed method. Start with a small pilot to verify inputs, outputs, and metrics before scaling. Record data versions, splits, environment, configs, seeds, commands, and raw results so the runs can be repeated.
2. Hold evaluation data, metrics, and unrelated preprocessing fixed; document method-specific differences and make tuning and compute budgets comparable. Check for leakage or contamination, and keep test data out of tuning. Compare against strong relevant baselines and ablate the proposed changes where that would isolate their effect. Report variability across seeds or appropriate uncertainty, and measure costs for efficiency claims.
3. Verify that each reported number traces back to a run or a cited source. Label paper-reported numbers separately from reproduced results and do not rank incomparable settings together. Distinguish smoke tests from completed benchmarks. Report negative results and missing evaluations rather than extrapolating from a pilot.

## Paper and Artifacts

For a paper-style deliverable, write the question and contribution, related work, method, experimental setup, results, limitations, and relevant ethics or data constraints. Tie each contribution claim to a citation or experiment. Include artifact paths and exact reproduction commands. State whether the benchmark supports, contradicts, or leaves each hypothesis unresolved in the tested setting. For inconclusive results, identify the next experiment.

Example: For a search reranker, review the closest retrieval methods, hypothesize that hard-negative training improves nDCG@10 at a fixed latency budget, and implement a baseline and the proposed variant. Evaluate both on the same held-out queries, ablate hard negatives, and report ranking quality and latency with commands and raw results. If only the pilot ran, report no full-benchmark claim.
