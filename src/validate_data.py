import numpy as np
import pandas as pd

from .build_panel import KEY
from .clean_data import STATES, DR, SALES, SECTORS
from .download_data import YEARS

DERIVED = {
    "actual_potential_pct": ("percent", "100 × actual / positive potential. Separately observed subtotals; partial response and unmatched reporting may affect this ratio."),
    "paired_actual_potential_pct": ("percent", "100 × paired actual / paired potential, conditional on reported actual and positive potential."),
    "incentives_per_enrollment_usd": ("nominal dollars per enrollment", "1000 × incentives / positive enrollment."),
    "incentives_per_actual_mw_usd": ("nominal dollars per MW", "1000 × annual incentives / positive reported actual peak reduction."),
    "mwh_per_account": ("MWh per account", "Annual retail sales divided by positive account count."),
    "potential_kw_per_account": ("kW per account", "1000 × reported potential MW divided by positive account count."),
    "enrollment_growth_pct": ("percent", "100 × (current enrollment / positive preceding year enrollment − 1)."),
    "log_mwh_per_account": ("natural log", "Natural log of positive MWh per retail account."),
    "asinh_adoption": ("IHS units", "Inverse hyperbolic sine of enrollment per 100 retail accounts."),
}
DR_UNITS = dict(zip(DR.values(), ["reported enrollments", "MWh", "MW", "MW", "nominal thousand dollars", "nominal thousand dollars"]))
SALES_UNITS = dict(zip(SALES.values(), ["nominal thousand dollars", "MWh", "reported accounts"]))


def dictionary(panel):
    definitions = {
        "state": ("US postal code", "One of the 50 states."),
        "year": ("calendar year", "EIA reporting year."),
        "dr_rows": ("rows", "Number of demand-response source rows; blank for no filing."),
        "sales_rows": ("rows", "Number of sales source rows."),
        "ops_rows": ("rows", "Number of operational source rows."),
        "reported_summer_mw": ("MW", "Sum of reporter-level summer peaks; timing and service footprints may overlap."),
        "reported_winter_mw": ("MW", "Sum of reporter-level winter peaks; timing and service footprints may overlap."),
        "operational_sales_mwh": ("MWh", "Operations schedule reported retail sales subtotal; audit only."),
        "accounts_all_services": ("reported accounts", "All service types, including overlapping competitive records; audit only."),
        "dr_positive_potential_missing_actual_rows": ("rows", "Demand response rows with positive total potential and blank total actual savings."),
        "paired_actual_mw": ("MW", "Actual savings summed over rows with a reported actual value and positive potential."),
        "paired_potential_mw": ("MW", "Positive potential savings summed over rows with a reported actual value."),
        **DERIVED,
    }
    for prefix, units in (DR_UNITS | SALES_UNITS).items():
        for sector in SECTORS:
            if prefix == "accounts":
                rule = "Bundled and delivery account counts. Energy-only accounts excluded to avoid overlap."
            elif prefix == "sales_mwh":
                rule = "Bundled and energy-only volumes. Delivery volumes excluded to avoid overlap."
            elif prefix == "revenue_kusd":
                rule = "Bundled, energy-only and delivery-only revenue components."
            else:
                rule = "Sum of numeric demand-response records. Numeric zero retained; all blank yields missing."
            definitions[f"{prefix}_{sector}"] = (units, f"{sector.title()} {prefix.replace('_',' ')}. {rule}")
        if prefix in DR_UNITS:
            definitions[f"{prefix}_total_observed_rows"] = ("rows", f"Demand response rows with numeric {prefix} total.")
    for sector in SECTORS:
        definitions[f"adoption_pct_{sector}"] = ("enrollments per 100 accounts", f"{sector.title()} enrollments / positive retail accounts × 100.")
        definitions[f"price_cents_{sector}"] = ("nominal cents per kWh", f"{sector.title()} revenues in $1,000 / positive MWh × 100.")
        if sector != "total":
            definitions[f"sales_share_pct_{sector}"] = ("percent", f"{sector.title()} MWh / positive total MWh × 100.")
    return pd.DataFrame([(field, *definitions[field]) for field in panel], columns=["variable", "unit", "definition"])


def validate(panel, national, benchmark, legacy=None):
    expect = pd.MultiIndex.from_product([STATES, YEARS], names=KEY)
    if len(panel) != len(expect) or not pd.MultiIndex.from_frame(panel[KEY]).equals(expect):
        raise ValueError("Expected one row for every state-year")
    if np.isinf(panel.select_dtypes(include="number")).any().any():
        raise ValueError("Unexpected infinite value")
    if not panel[["accounts_total","sales_mwh_total","revenue_kusd_total"]].gt(0).all().all():
        raise ValueError("Missing or invalid retail denominator")
    if panel.loc[panel.dr_rows.isna(), "enrollment_total"].notna().any():
        raise ValueError("No-filing rows must have blank enrollments")
    missingness = panel.groupby("year").agg(
        scaffold_rows=("state","size"), sales_keys=("sales_rows","count"), ops_keys=("ops_rows","count"),
        dr_keys=("dr_rows","count"), enrollment_numeric=("enrollment_total","count"),
        actual_numeric=("actual_mw_total","count"), potential_numeric=("potential_mw_total","count"),
        incentives_numeric=("incentives_kusd_total","count"), summer_numeric=("reported_summer_mw","count")
    ).reset_index()
    completeness = pd.concat([
        panel.groupby("year")[field].agg(observed="count",
            zeros=lambda series: series.eq(0).sum(), missing=lambda series: series.isna().sum()).reset_index().assign(variable=field)
        for field in panel.select_dtypes(include="number").columns if field != "year"
    ], ignore_index=True)
    reconciliation = national.merge(benchmark, on="year", suffixes=("_raw", "_epa"), validate="one_to_one")
    columns = list(benchmark.columns.drop("year"))
    tolerances = {**dict.fromkeys(columns, .501), "accounts_total": 1., "sales_mwh_total": 501.,
                  "revenue_kusd_total": 501., "enrollment_total": 0.}
    checks = []
    for col in columns:
        check = reconciliation[["year", f"{col}_raw", f"{col}_epa"]].rename(
            columns={f"{col}_raw": "reconstructed", f"{col}_epa": "published"}).dropna(subset=["published"])
        check["difference"] = check.reconstructed - check.published
        check["tolerance"] = tolerances[col]
        checks.append(check.assign(variable=col, within_rounding=lambda table: table.difference.abs().le(table.tolerance)))
    checks = pd.concat(checks, ignore_index=True)
    if not checks.within_rounding.all():
        raise ValueError(f"Totals diverge from EIA publication: {checks[~checks.within_rounding].to_dict('records')}")
    anomalies = panel[KEY].copy()
    anomalies["no_dr_record"] = panel.dr_rows.isna()
    anomalies["dr_row_but_blank_total_enrollment"] = panel.dr_rows.notna() & panel.enrollment_total.isna()
    anomalies["actual_exceeds_potential"] = panel.actual_mw_total.gt(panel.potential_mw_total)
    anomalies["adoption_exceeds_100"] = panel.adoption_pct_total.gt(100)
    anomalies["actual_missing_with_positive_potential"] = panel.dr_positive_potential_missing_actual_rows.gt(0)
    flags = [col for col in anomalies if col not in KEY]
    anomalies = anomalies[anomalies[flags].any(axis=1)]
    results = {"panel_coverage": missingness, "variable_missingness": completeness, "anomalies": anomalies,
               "published_reconciliation": checks}
    if legacy is not None:
        original = pd.read_csv(legacy, keep_default_na=False)
        original = original.assign(in_scope=original.state.isin(STATES))
        audit = original.groupby("year").agg(original_rows=("state","size"), original_50_state_rows=("in_scope","sum"))
        audit["original_outside_50"] = audit.original_rows - audit.original_50_state_rows
        results["legacy_key_audit"] = missingness[missingness.year.le(2023)].merge(
            audit.reset_index(), on="year", how="left", validate="one_to_one").fillna(0)
        results["legacy_excluded_keys"] = original.loc[~original.in_scope, KEY]
    return results
