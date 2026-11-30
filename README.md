# Responsive layout repair: source code vs source code + screenshots
COMP 3520 research implementation | November 2026

## Findings
Seven paired cases, 15 seeded root-cause groups, 14 AI responses. Both conditions detected and repaired 15/15 groups and passed 450/450 checks. Case 06 exploratory visual match was 1/5 vs 4/5; Case 07 5/5 vs 5/5 (export also identical). These are repeated browser assertions, not 900 independent trials.

## Structure
- `cases/case-01` through `case-07`: faulty and reference sites, AI CSS repairs, checks, raw results, screenshots, case-specific instructions.
- `trial-inputs`: actual prompts and B screenshots. Do not expose reference or ground truth during new trials.
- `results/summary.csv`: archived detection and repair scoring; `all-checks.csv`: normalized archived assertions.
- `analysis.py`: recompute aggregated counts.

## Reproduce
Python 3 and Playwright are required; install with `python -m pip install -r requirements.txt` and `python -m playwright install chromium`. Chromium 144.0.7559.96 was recorded for the hotel experiments. Browser/font differences may affect pixel equality. Optional CHROMIUM_PATH specifies a compatible installed browser. From the root, run `python analysis.py` to check the archived totals. To rerun browser tests, change into each case directory and run the commands below. Reruns may overwrite archived outputs, so make a copy first.

- Cases 01–05: `python evaluation/run_case01.py` (replace 01 with the case number).
- Case 06: `python evaluation/check_advanced.py --target websites/A-code-only --screenshots --output results/repair-A.json` and repeat for `websites/B-code-plus-screenshots`, `results/repair-B.json`. See case README for seed checks.
- Case 07: `python evaluation/check_relay.py A-code-only --output results/A.json --screenshots screenshots/A-code-only` and repeat for `B-code-plus-screenshots`, `results/B.json`, `screenshots/B-code-plus-screenshots`.

## Provenance and limitations
The hotel and relay sites are synthetic examples created with AI assistance. The relay concept was adapted from the student's supplied Claude artifact (https://claude.ai/artifact/QMczmN6ryJH2SVRrzvd3i7); no original implementation was copied. No external personal data or participant study. The optional pure visual puzzle is excluded. Case 06 has both original AI response files; Case 07 has B original and A transcribed CSS/detection summary. Earlier cases preserve prompts, transcribed CSS and archived scoring, not full verbatim responses; retain original chats separately. Exact AI model settings and chat isolation were not independently verified. No manual repair-logic changes were recorded. Reference tests and screenshot comparisons are not exhaustive. The initial pilot setup had a timeout; Case 05 was verified separately.

## Submission
Upload the exact tracked snapshot to a GitHub repository and grant instructor access. The accompanying Git bundle preserves the local submission commit. No remote repository has been created.
