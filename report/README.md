# Project write-up

`final_report.tex` is the complete project write-up; `final_report.md` is a shorter text version. The report focuses on how volatility estimates affect call prices, what drives the errors, and how robust the within-snapshot ranking is. Probability and statistics are explained where used, with inline textbook references. Every model mentioned states its purpose and terms.

## Compile

Keep `final_report.tex`, `generated/`, and `figures/` together. From this directory, run:

```bash
tectonic final_report.tex
```

Or run `pdflatex -interaction=nonstopmode -halt-on-error final_report.tex` twice. The bibliography is embedded, so no BibTeX run is needed. For Overleaf, upload `latex_writeup.zip` and select `final_report.tex`. The ZIP contains only the source and assets used by the current write-up.

## Regenerate the analysis assets

From the repository root, with the original local data available:

```bash
python -m pip install -r requirements-report.txt
python scripts/run_analysis.py
python scripts/build_report_assets.py
```

The report asset script validates the tables against the original valuations and exports descriptive variance decompositions, price sensitivities, error measures, spread distances, and single-strike omission checks to `generated/analysis_details.json`. It records dependency versions and input hashes there. Numerical software checks remain in `tests/`.

The report is pinned to the November 13, 2026 snapshot. Changing the experiment requires updating both the assets and the written conclusions.
