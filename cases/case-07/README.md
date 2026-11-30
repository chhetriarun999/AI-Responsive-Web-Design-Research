# Case 07 — Flip-Flop Relay evaluation

Both conditions detect and repair five seeded defect groups. Each passes 126/126 checks (14 widths × 9 checks). Reference 126/126, faulty 104/126. Both match all five captured website screenshot states and the exported contact sheet pixel-for-pixel in this environment. Visual matching is exploratory. B lists seven confirmed symptoms, grouped into five root causes by the original ground truth. Potential risk counts use the categories in the two responses.

## Reproduce
Install dependencies from evaluation/requirements.txt and Chromium (`python -m playwright install chromium`), then run `python evaluation/check_relay.py A-code-only --output results/A.json --screenshots screenshots/A-code-only` and repeat for B-code-plus-screenshots. The unchanged runner inlines local CSS and JS to avoid file loading restrictions. HTML/JS are copied unchanged from faulty. A CSS was transcribed from the chat with whitespace normalized; B CSS was extracted directly from the uploaded Markdown. No repair logic was manually changed. Preserve original A response from chat separately; its summary here is not a verbatim transcript.

Checks cover frame stepping, reveal/hide, new puzzle, nine frames and layout geometry, not all playback, slider usability or speed behavior. Exported contact sheet was compared as a supplementary output. Exact model settings and isolation unverified. Optional pure vision puzzle is not included in responsive repair totals.
