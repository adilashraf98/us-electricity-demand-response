import logging
from zipfile import ZipFile

import numpy as np
import pandas as pd

from .clean_data import SECTORS, STATES, deduplicate, label, read_sheet

KEY = ["state", "year"]
ACCOUNT_SERVICES = {"bundled", "delivery", "delivery only"}
RETAIL_SERVICES = ACCOUNT_SERVICES | {"energy", "energy only"}


def divide(numerator, denominator):
    return numerator / denominator.where(denominator.gt(0))


def summarize(frame, columns):
    return frame.groupby(KEY)[columns].sum(min_count=1)


def assemble(inputs, intermediate):
    results, raw_dr, raw_sales, grain, benchmarks = [], [], [], [], []
    intermediate.mkdir(parents=True, exist_ok=True)
    for year, path in inputs:
        logging.info("Reading Form 861 %s", year)
        with ZipFile(path) as archive:
            dr, dr_fields = read_sheet(archive, "dr", year)
            sales, sales_fields = read_sheet(archive, "sales", year)
            ops, ops_fields = read_sheet(archive, "ops", year)
        counts = [len(dr), len(sales), len(ops)]
        dr_key = KEY + ["utility"] + (["ba"] if "ba" in dr else [])
        sales["service"] = sales.service.map(label)
        unknown = set(sales.service) - RETAIL_SERVICES
        if unknown:
            raise ValueError(f"Unknown retail services {unknown} in {year}")
        legacy_split = dr.utility.eq(40211) & dr.state.eq("IN") & dr.year.le(2016)
        sales_pseudo = sales.utility.isin([88888, 99999])
        ops_pseudo = ops.utility.isin([88888, 99999])
        sales_key = KEY + ["utility", "ba", "service", "part", "data_type"]
        ops_key = KEY + ["utility", "nerc", "data_type"]
        split_counts = [int((frame.duplicated(key, keep=False) & split).sum())
                        for frame, key, split in [(dr, dr_key, legacy_split), (sales, sales_key, sales_pseudo),
                                                 (ops, ops_key, ops_pseudo)]]
        dr, dr_removed = deduplicate(dr, dr_key, dr_fields, legacy_split)
        sales, sales_removed = deduplicate(sales, sales_key, sales_fields, sales_pseudo)
        ops, ops_removed = deduplicate(ops, ops_key, ops_fields, ops_pseudo)
        dr_coverage = dr.groupby(KEY).size().rename("dr_rows").to_frame()
        for field in dr_fields:
            if field.endswith("_total"):
                dr_coverage[f"{field}_observed_rows"] = dr.groupby(KEY)[field].count()
        dr_coverage["dr_positive_potential_missing_actual_rows"] = (
            dr.assign(flag=dr.potential_mw_total.gt(0) & dr.actual_mw_total.isna()).groupby(KEY).flag.sum()
        )
        paired = dr.loc[dr.potential_mw_total.gt(0) & dr.actual_mw_total.notna()]
        paired_metrics = summarize(paired, ["actual_mw_total", "potential_mw_total"]).rename(
            columns={"actual_mw_total": "paired_actual_mw", "potential_mw_total": "paired_potential_mw"})
        dr_coverage = dr_coverage.join(paired_metrics)
        excluded = sorted((set(dr.state) | set(sales.state) | set(ops.state)) - set(STATES))
        grain.append(dict(year=year, dr_raw=counts[0], sales_raw=counts[1], ops_raw=counts[2],
                          dr_identical_removed=dr_removed, sales_identical_removed=sales_removed,
                          ops_identical_removed=ops_removed, excluded_codes="|".join(excluded),
                          dr_split_rows=split_counts[0], sales_split_rows=split_counts[1], ops_split_rows=split_counts[2],
                          dr_multi_ba_utility_states=int((dr.groupby(["state", "utility"]).size() > 1).sum()),
                          dr_blank_state_rows=int(dr.state.eq("").sum()),
                          sales_blank_state_rows=int(sales.state.eq("").sum())))
        benchmark = dr[dr.state.isin([*STATES, "DC"])][dr_fields].sum(min_count=1).to_dict()
        benchmark["year"] = year
        scaffold = pd.MultiIndex.from_product([STATES, [year]], names=KEY).to_frame(index=False)
        accounts = [name for name in sales_fields if name.startswith("accounts")]
        volumes = [name for name in sales_fields if name.startswith("sales_mwh")]
        revenues = [name for name in sales_fields if name.startswith("revenue")]
        measures = [
            summarize(dr, dr_fields).join(dr_coverage),
            summarize(sales[sales.service.isin(ACCOUNT_SERVICES)], accounts)
            .join(summarize(sales[~sales.service.isin({"delivery", "delivery only"})], volumes))
            .join(summarize(sales, revenues))
            .join(sales.groupby(KEY).size().rename("sales_rows"))
            .join(summarize(sales, ["accounts_total"]).rename(columns={"accounts_total": "accounts_all_services"})),
            summarize(ops, ops_fields).join(ops.groupby(KEY).size().rename("ops_rows"))
        ]
        for measure in measures:
            scaffold = scaffold.merge(measure.reset_index(), on=KEY, how="left", validate="one_to_one")
        retail = measures[1].reset_index().loc[lambda table: table.state.isin([*STATES, "DC"])]
        benchmark.update(retail[["accounts_total", "sales_mwh_total", "revenue_kusd_total"]].sum().to_dict())
        benchmarks.append(benchmark)
        results.append(scaffold)
        raw_dr.append(dr)
        raw_sales.append(sales)
    pd.concat(raw_dr, ignore_index=True).to_csv(intermediate / "demand_response_records.csv.gz", index=False)
    pd.concat(raw_sales, ignore_index=True).to_csv(intermediate / "retail_sales_records.csv.gz", index=False)
    return (derive(pd.concat(results, ignore_index=True)), pd.DataFrame(grain), pd.DataFrame(benchmarks))


def derive(panel):
    panel = panel.sort_values(KEY).reset_index(drop=True)
    for sector in SECTORS:
        panel[f"adoption_pct_{sector}"] = 100 * divide(panel[f"enrollment_{sector}"], panel[f"accounts_{sector}"])
        panel[f"price_cents_{sector}"] = 100 * divide(panel[f"revenue_kusd_{sector}"], panel[f"sales_mwh_{sector}"])
        if sector != "total":
            panel[f"sales_share_pct_{sector}"] = 100 * divide(panel[f"sales_mwh_{sector}"], panel.sales_mwh_total)
    panel["actual_potential_pct"] = 100 * divide(panel.actual_mw_total, panel.potential_mw_total)
    panel["paired_actual_potential_pct"] = 100 * divide(panel.paired_actual_mw, panel.paired_potential_mw)
    panel["incentives_per_enrollment_usd"] = 1000 * divide(panel.incentives_kusd_total, panel.enrollment_total)
    panel["incentives_per_actual_mw_usd"] = 1000 * divide(panel.incentives_kusd_total, panel.actual_mw_total)
    panel["mwh_per_account"] = divide(panel.sales_mwh_total, panel.accounts_total)
    panel["potential_kw_per_account"] = 1000 * divide(panel.potential_mw_total, panel.accounts_total)
    prev = panel.groupby("state").enrollment_total.shift()
    panel["enrollment_growth_pct"] = 100 * (divide(panel.enrollment_total, prev) - 1)
    panel["log_mwh_per_account"] = np.log(panel.mwh_per_account.where(panel.mwh_per_account.gt(0)))
    panel["asinh_adoption"] = np.arcsinh(panel.adoption_pct_total)
    return panel
