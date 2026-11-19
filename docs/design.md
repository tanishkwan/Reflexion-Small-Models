# Locked Experimental Design

*Locked: 16 November 2026. Amended: 19 November 2026 (added the oracle-feedback diagnostic).*

## Question
Small models are known to struggle with self-correction. Is that because their reflections are poor, or because their self-generated tests are unreliable?

## Fixed choices and why

| Choice | Value | Reason |
|---|---|---|
| Models | Qwen2.5-Coder 1.5B / 7B Instruct | Same models as close prior work, so results are comparable |
| Benchmark | HumanEval+ | Same problems as HumanEval with much stronger hidden tests |
| Max attempts | 3 for every method | Equal budget, so no method wins just by getting more chances |
| Self-tests | ≤ 6, AST-filtered, shared across methods | Same "exam" for every method; 6 matches the Reflexion paper |
| Attempt 1 | Shared across methods | Identical before any failure; saves compute; Baseline = attempt 1 |
| Memory | 1 reflection | Matches the Reflexion paper's coding setup |
| Temperature | 0.7 (top_p 0.95) | Retries must be able to differ; matches the Reflexion paper |
| Seeds | 3 | Separates real differences from sampling luck |
| Final grading | Hidden tests, once, on the final answer | Keeps pass@1 fair: the model never sees the answer key |

## What we measure
1. pass@1 (model × method, mean ± std)
2. Self-test confusion matrix: TP / FN / FP / TN
   - FP = self-tests pass, code actually wrong → the loop stops early on a wrong answer
   - FN = self-tests fail, code actually right → the model may "fix" correct code
3. FN recovery rate: in FN cases, did the model keep its correct code?
4. Hand-labeled reflection categories (~50 samples)

Self-test correctness is checked after the experiments, against the canonical solution, for analysis only. The model never sees it.

## Diagnostic condition: Reflexion with oracle feedback

**Why:** in normal Reflexion, the reflection is written in response to the self-tests. If the self-tests are wrong, the reflection is misled too, so the two causes are tangled. To separate them, we change only one thing: the source of the feedback.

| | Normal Reflexion | Oracle Reflexion (diagnostic) |
|---|---|---|
| Attempt 1 | shared | shared (same code) |
| Feedback ("you failed, this test broke") | model's own self-tests | HumanEval+ hidden tests, shown in the same format |
| Reflection, retry, max 3 attempts | identical | identical |

**How to read it:**
- Oracle helps a lot, normal Reflexion doesn't → the self-tests (signal) are the bottleneck
- Neither helps → the reflection or the repair step is the bottleneck
- Both help → small models can reflect usefully

**Reporting rule:** oracle Reflexion uses hidden-test feedback inside the loop, so its accuracy is **not a valid pass@1 score**. It is reported in a separate diagnostic table as "oracle-feedback accuracy", never in the main pass@1 table, and only used to locate the bottleneck.

## Out of scope (for this paper)
Rust / other languages, MBPP, a "no self-tests" condition (already shown harmful in the Reflexion ablation). Possible bonuses: one small reasoning model, LiveCodeBench.
