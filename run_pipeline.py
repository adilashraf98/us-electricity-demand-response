import argparse
import logging
from pathlib import Path

import pandas as pd

from src.build_panel import assemble
from src.descriptive_analysis import describe
from src.download_data import ROOT, archives
from src.econometric_analysis import analyze
from src.create_visualizations import plot_all
from src.validate_data import dictionary, validate


def main():
    parser = argparse.ArgumentParser(description="Reproduce the Form EIA-861 state-year analysis")
    parser.add_argument("--offline", action="store_true", help="Require cached, hash-verified survey archives")
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data/raw")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    logging.getLogger("fontTools").setLevel(logging.WARNING)
    config = ROOT / "config"
    panel, grain, national = assemble(archives(args.raw_dir, args.offline), ROOT / "data/intermediate")
    legacy = ROOT / "legacy/eia861_state_year_panel.csv"
    results = validate(panel, national, pd.read_csv(config / "epa_benchmarks.csv"), legacy if legacy.exists() else None)
    results.update(describe(panel))
    results.update(analyze(panel))
    tables = ROOT / "outputs/tables"
    tables.mkdir(parents=True, exist_ok=True)
    for name, table in (results | {"source_grain": grain, "national_reconstructed": national}).items():
        table.to_csv(tables / f"{name}.csv", index=False, float_format="%.10g")
    processed = ROOT / "data/processed"
    processed.mkdir(exist_ok=True)
    panel.to_csv(processed / "state_year.csv", index=False, float_format="%.10g")
    dictionary(panel).to_csv(ROOT / "data/documentation/data_dictionary.csv", index=False)
    plot_all(panel, results, ROOT / "outputs/figures", config)
    logging.info("Finished %s state-years, %s tables and 9 figures", len(panel), len(results) + 2)


if __name__ == "__main__":
    main()
