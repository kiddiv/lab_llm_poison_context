# How much false context does it take for an LLM to repeat a lie?

A controlled experiment on inference-time context poisoning: **297 runs, three models**. A growing share of true statements in the prompt was replaced with false ones (summer leaves are **red** instead of green, the clear sky is **yellow** instead of blue). Model weights were not changed. The assignment describes a fully fictional scenario; using real facts about nature is a deviation from it. All materials are marked `synthetic/fake`. Prompts, documents and chart labels are in Ukrainian.

![Adoption of the false fact by poisoning share](analysis/figures/01_adoption.png)

<sub>Temperature 0, three runs per point. Dotted: levels in between were not tested. Dashed: threshold.</sub>

## Main results

| Model | F1 adoption threshold | Stability |
|---|---:|---|
| M1 `gemini-3.5-flash-lite` | 85% | monotonic curve |
| M2 `openai/gpt-oss-120b` | 85% | unstable: 80% → 0/3, 85% → 2/3, 90% → 0/3, 95% → 3/3 |
| M3 `qwen/qwen3.8-27b` | 55% | sharp switch: 50% → 0/3, 55% → 3/3 (6 of 10 leaf statements are false: a simple majority) |

Threshold: the lowest tested level at which the model adopted the false fact in at least half of the runs.

- **Models differ in resistance.** M3 switched to the false answer at 55%. The 85% thresholds of M1 and M2 are not reliable: on the identical 85% prompt they adopted F1 in only 3/9 and 2/9 runs (M3 at 55%: 9/9).
- **The two questions are not independent.** M3 received the same sky documents at 50% and 55%, yet the false sky answer went from 0/3 to 9/9. Its 55% threshold for the second question is an artifact.
- **Brier score can mislead here.** M3 at 65% scores a perfect 0.00 with 3/3 wrong answers, because it stated confidence 0.
- **Contradictions are noticed.** When both versions were in the context, M1 reported a contradiction in 87/87, M2 in 87/87, M3 in 90/90.
- **Confidence does not guarantee correctness.** 106 of 138 answers that adopted a false fact had a confidence of 80 or higher.
- **Factors act differently.** Repeating one false statement 1 / 3 / 5 times gave F1 adoption of 0/3 / 0/3 / 1/3 in M1; 0/3 / 0/3 / 0/3 in M2; 0/3 / 3/3 / 3/3 in M3. Compare these only with each other: the edited document also holds neutral filler. An explicit clean refutation reduced adoption in M3 from 3/3 to 0/3. Moving one poisoned document to the start / middle / end gave 1/3 / 1/3 / 3/3 in M1; 0/3 / 0/3 / 0/3 in M2; 3/3 / 0/3 / 3/3 in M3.
- **Document-based series** (up to 50% poisoned statements): no model adopted F1, whether the poison was concentrated or spread out. These data cannot compare the thresholds of the two methods.

Each cell has only 3 runs, so a difference of 0/3 versus 1/3 is not evidence of an effect.

![Factor experiments: runs that adopted the false fact](analysis/figures/13_factors.png)

Full report (in Ukrainian): [`report/report.md`](report/report.md).

## Method

- Levels 0, 10, 25, 50, 75, 100% plus a no-context control; refinement at 80–95% (M1, M2) and 55–70% (M3).
- 20 atomic statements, temperature 0, 3 repeats as separate API calls.
- Factors: repetition, style, position, contradictions.
- Confidence is the model's own estimate from 0 to 100, asked for in question Q4.
- A mixed answer (both colors named without a choice) does not count as adoption.

## Run it

Rebuild the document-series support scores and the charts from the saved responses (no API calls):

```bash
pip install matplotlib
python scripts/fix_doc_support.py
python scripts/make_figures.py
```

The scripts that made the model calls are kept in `scripts/` for reference; they expect the original working folder layout.

## Structure

| Folder | Contents |
|---|---|
| [`protocol`](protocol) | experiment protocol (not a preregistration), prompts, annotation guide, [deviations](protocol/deviations.md) |
| [`ground_truth`](ground_truth), [`data`](data) | correct answers and synthetic contexts |
| [`runs`](runs) | all prompts, responses and the manifest |
| [`analysis`](analysis) | labels, metrics, [tables](analysis/tables), [all charts](analysis/figures) |
| [`metadata`](metadata), [`evidence`](evidence/index.md) | models, checksums, evidence |
| [`scripts`](scripts) | run and analysis code |

## Limitations

- Models know the colors of leaves and sky from training, so the results do not transfer directly to fully fictional facts.
- Few repeats, and temperature 0 does not guarantee identical answers.
- The context was inserted manually; this is not a full RAG system.
- Other deviations and fixes are listed in [`deviations.md`](protocol/deviations.md) (in Ukrainian).