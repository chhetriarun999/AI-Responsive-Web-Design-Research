# Case 05 — Incorrect room-card columns

One seeded defect: mobile `.room-grid` forces three columns; the intended count is one. Both supplied AI responses detect the root cause and propose the correct repair. Cramped text and split prices are symptoms, not separate defects. Potential risks are recorded separately from confirmed defects; A reports three categories and B two (the two navigation concerns in A are distinct stated risks).

The CSS was transcribed with normalized formatting from the supplied responses by matching their declarations to the earlier case CSS (A has the same declarations as Case 04 A; B has the same declarations as Case 04 B, with Case 05 comments). No repair logic was manually changed. Original HTML, JS and SVG are unchanged. Full original chat responses and exact model settings should be preserved separately; model settings and independent chat isolation are not verified here.

## Reproduction

Install Python dependencies using `pip install -r requirements.txt`, then `python -m playwright install chromium`. Run `python evaluation/run_case05.py`, then `python evaluation/compare_screenshots.py`. For system Chromium, set `CHROMIUM_PATH` to its executable path. Browser version is recorded in results. Six checks at six widths are repeated measures, not independent AI trials. Booking is a demo submission check; other regressions are not ruled out.

The aggregate CSV uses existing archived browser results for Cases 01–04 and newly executed checks for Case 05. Detection and qualitative risk counts are coded from the supplied responses, not automatically inferred from Playwright. All five cases are a pilot on one synthetic site; no general superiority or equivalence can be concluded.
