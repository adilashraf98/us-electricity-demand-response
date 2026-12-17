# U.S. electricity demand response, 2013–2025

How has reported demand response enrollment changed, where is it concentrated, and how does it move with retail prices? This project rebuilds the state panel from Form EIA-861 and compares enrollment with reported actual and potential peak reductions.

## Findings

- **11.70 million reported enrollments in 2025**, up from 9.17 million in 2013 across the 50 states. Minnesota, Maryland and Colorado had the highest rates in 2025.
- **13.40 GW actual and 31.80 GW potential peak reductions** in 2025, summed across filings. Reporters can peak at different hours.
- **Retail price estimates depend on weighting.** The primary two-way fixed-effects model estimates −0.48 enrollments per 100 retail accounts per additional cent/kWh (95% CI −1.04 to 0.09). Customer weighting gives −1.08 (95% CI −1.61 to −0.56). These are conditional associations.
- **650 state-year keys, 617 numeric enrollment rates.** Thirty-two state-years lack a demand-response filing and one filing lacks a numeric total. Reported zeros are preserved.

![State enrollment rates, 2025](outputs/figures/04_state_adoption.png)

[Working paper](report/working_paper.pdf) · [State-year panel](data/processed/state_year.csv) · [Results tables](outputs/tables/) · [Data audit](data/documentation/AUDIT.md)

## Data and methods

The demand response schedule supplies enrollment, savings and costs. The retail schedule supplies sector sales, revenues and accounts. To avoid repeated unbundled volumes and accounts, the pipeline uses bundled plus energy-only sales volume and bundled plus delivery-only counts. Revenues include both energy and delivery charges. Operational peaks are retained as diagnostics. The pipeline checks annual national aggregates from the survey against 107 published figures. [EIA Form 861 final releases](https://www.eia.gov/electricity/data/eia861/) · [Electric Power Annual benchmarks](https://www.eia.gov/electricity/annual/html/epa_01_02.html)

The main study window is 2017–2025, when the demand response sheets include balancing authority and no pre-2017 split key exception occurs. Models compare pooled, state-only and two-way fixed effects with state-clustered uncertainty. The full period, balanced cohorts, alternate outcomes, missing filing assumptions, customer weights, lagged prices and each state exclusion are available as robustness checks. The [paper](report/working_paper.md) explains predictor selection and interpretation.

## Reproduce

Use Python 3.12 from this project directory. Install the dependencies in a virtual environment. The first run downloads the 13 pinned archives from the [source manifest](config/sources.csv) and verifies each SHA-256 hash before opening it. Allow about 65 MB for the data cache and generated intermediate files.

```sh
python -m pip install -r requirements.txt
python run_pipeline.py
python -m unittest discover -s tests -v
python report/render_report.py
```

The PDF renderer uses Times New Roman. On systems without `C:/Windows/Fonts`, set `TNR_FONT_DIR` to a directory containing `times.ttf`, `timesbd.ttf`, `timesi.ttf`, and `timesbi.ttf`.

To use a verified local cache, run `python run_pipeline.py --offline`. To point to the archives in a different directory, add `--raw-dir path/to/archives`. The archive-dependent test skips when its fixtures are unavailable in the default cache. The pipeline rejects changed archives, unexpected column layouts, conflicting filing keys and benchmark misses. The report source contains the narrative and verified figures for this research vintage.

The GitHub workflow runs the tests on pull requests. Its manual run also downloads the pinned archives, rebuilds the analysis, and renders the working paper.

Verified on Windows with Python 3.12.14, pandas 3.0.3, NumPy 2.5.0, SciPy 1.18.0, Matplotlib 3.11.0, openpyxl 3.1.5, xlrd 2.0.2 and ReportLab 4.4.9.

| Location | Contents |
| --- | --- |
| `config/` | Source URLs, SHA-256 manifest, EIA benchmarks and state boundaries |
| `data/raw/`, `data/intermediate/` | Local caches for release archives and parsed respondent records |
| `data/processed/`, `data/documentation/` | State panel, machine-readable dictionary and audit |
| `src/`, `run_pipeline.py`, `tests/` | Preparation, validation, models, graphics and tests |
| `outputs/tables/`, `outputs/figures/` | CSV estimates and diagnostics, 300 dpi PNGs and PDFs |
| `report/`, `legacy/` | Paper, original scripts and original export |

## Interpretation and citation

Enrollment is an administrative count. Multiple program entries and aggregator overlap cannot be measured directly from the public records. Retail accounts approximate the scale of each market, and program eligibility counts are unavailable. The actual-to-potential quotient measures reported reductions relative to reported potential. State-level grid planning requires coincident and locational delivery measures. The EIA documents a change in the energy savings series in 2023. All dollar amounts are nominal.

Suggested citation for this draft. *Electricity Demand Response across U.S. States: Reported Enrollment, Delivered Peak Reductions, and Retail Price Associations, 2013–2025*. December 2026 working paper. Cite the underlying annual releases as U.S. Energy Information Administration, *Form EIA-861, Annual Electric Power Industry Report*, 2013–2025.

See [rights and attribution](RIGHTS.md) for source terms and map credits.
