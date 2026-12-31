# Small Mirrors: Where Does Reflexion Break for Small Code Models?

**Does verbal self-reflection help a small code model, and if not, which link breaks: the self-tests, the reflection, or the repair?**

> 📄 Preprint in preparation (target: January 2027). This repository holds the code, raw results and analysis behind the paper.

## Summary

[Reflexion](https://arxiv.org/abs/2303.11366) (Shinn et al., 2023) lets a language model test its own code, write a note about what went wrong, and try again, with no retraining. With GPT-4 it raised HumanEval pass@1 from 80% to 91%.

We test the same loop on a small open model, **Qwen2.5-Coder-1.5B-Instruct**, on **HumanEval+** (164 problems) over **3 seeds**:

| Method | Pass@1 after 3 attempts (mean ± SD) |
|---|---|
| First attempt (shared by all methods) | 58.3 ± 2.5 |
| **Retry** (just tries again) | **62.6 ± 1.4** |
| EPM (sees old code + failed self-tests) | 38.6 ± 0.7 |
| **Reflexion** (EPM + its own written note) | **37.0 ± 0.9** |
| Oracle Retry *(diagnostic)* | 73.2 ± 0.0 |
| Oracle Reflexion *(diagnostic)* | 63.8 ± 2.3 |

Oracle methods get feedback from the hidden tests, so they are upper bounds, not fair pass@1 scores.

![Pass rate after each attempt](figures/fig1_pass_vs_attempt.png)

**Finding A: the signal breaks.** The model's own tests are unreliable: only 34.7% of test sets were fully correct, and 98% of the correct answers Reflexion broke (119 of 121) had at least one wrong self-test. Most of the drop comes from acting on failed self-tests (Retry → EPM: −24 points), not from the written note (EPM → Reflexion: −1.6).

**Finding B: diagnosis and repair are weak too.** None of 1,099 reflections questioned a test, and even with perfect feedback, reflection repaired code worse than simply retrying (Oracle Reflexion fixed 9.0 wrong answers per seed vs. 24.3 for Oracle Retry).

## Experimental design

| | |
|---|---|
| **Model** | Qwen2.5-Coder-1.5B-Instruct |
| **Benchmark** | HumanEval+ (164 problems), graded with the official EvalPlus checker |
| **Attempt budget** | Max 3 code attempts, identical for every method |
| **Seeds** | 3 (1, 2, 3), reported as mean ± SD |
| **Sampling** | temperature 0.7, top_p 0.95 |
| **Final grading** | HumanEval+ hidden tests, used once on the final answer only (fair pass@1) |

### Methods

| Method | What the next attempt sees | Stops when |
|---|---|---|
| **Retry** | Nothing new, just tries again | its own self-tests pass |
| **EPM** (episodic memory) | Its previous code + the self-tests it failed | its own self-tests pass |
| **Reflexion** | Previous code + failed self-tests + its own written note | its own self-tests pass |
| **Oracle Retry** *(diagnostic)* | Nothing new, just tries again | the hidden tests pass |
| **Oracle Reflexion** *(diagnostic)* | Like Reflexion, but the failed tests come from the hidden tests | the hidden tests pass |

The Retry → EPM → Reflexion ladder adds exactly one thing per step, so neighbouring methods show what each piece is worth. The two oracle diagnostics replace the model's own tests with perfect feedback, to separate unreliable self-tests from weak reflection and repair.

### Self-tests

The model writes 8 tests from the problem text. We read every code block in its reply, convert unittest- or pytest-style tests into plain asserts, and drop tests that don't parse or call the wrong function; up to 6 are kept (5.6 per problem on average). Self-tests are written once per problem per seed and shared by all methods, and attempt 1 is shared too, so methods differ only in what happens after a failure. For analysis only, each test is also checked against the official reference solution (a test is "wrong" if the reference solution fails it).

## Repository structure

```
notebooks/        Colab notebooks (03_reflexion_v3.ipynb is the final v3.2 pipeline used for all seeds)
results/          Raw results, one JSON record per problem, for seeds 1-3
src/analysis/     analyze.py (all statistics for one seed), three_seeds.py (means across seeds)
figures/          Figure 1
docs/             Research design notes
```

## Reproducing

1. **Run the experiment:** open `notebooks/03_reflexion_v3.ipynb` in Google Colab with a T4 GPU, set `SEED` (1, 2 or 3), and run all cells. It saves a `results_v32_..._seed{N}.jsonl` file.
2. **Analyse one seed:** `python src/analysis/analyze.py results/results_v32_Qwen2.5-Coder-1.5B-Instruct_seed1.jsonl`
3. **Average across seeds:** `python src/analysis/three_seeds.py`

## Progress

- [x] Literature review and experimental design
- [x] Baseline pipeline, self-tests, Retry / EPM / Reflexion loops
- [x] Oracle diagnostics (Oracle Reflexion, Oracle Retry)
- [x] Full runs: 1 model × 5 methods × 3 seeds
- [x] Analysis, hand-labelled reflections, Figure 1
- [x] Paper draft
- [ ] Preprint on arXiv

## Related work

- Shinn et al. (2023). *Reflexion: Language Agents with Verbal Reinforcement Learning.*
- Madaan et al. (2023). *Self-Refine: Iterative Refinement with Self-Feedback.*
- Huang et al. (2024). *Large Language Models Cannot Self-Correct Reasoning Yet.*
- Chen et al. (2024). *Teaching Large Language Models to Self-Debug.*
- Olausson et al. (2024). *Is Self-Repair a Silver Bullet for Code Generation?*
- Chen et al. (2023). *CodeT: Code Generation with Generated Tests.*
- Zhang et al. (2024). *Small Language Models Need Strong Verifiers to Self-Correct Reasoning.*
- Liu et al. (2023). *Is Your Code Generated by ChatGPT Really Correct?* (EvalPlus / HumanEval+)

## Author

**Tanishk Wankhade**, independent student researcher, Maharashtra, India.

Claude (Anthropic) was used as a writing and coding assistant; all research decisions, experiments and conclusions are the author's own.

## License

MIT
