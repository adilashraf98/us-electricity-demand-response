import numpy as np
import pandas as pd

from .clean_data import SECTORS

VARIABLES = ["enrollment_total", "adoption_pct_total", "actual_mw_total", "potential_mw_total",
             "actual_potential_pct", "incentives_per_enrollment_usd", "incentives_per_actual_mw_usd",
             "incentives_kusd_total",
             "price_cents_total", "sales_share_pct_industrial", "sales_share_pct_commercial",
             "mwh_per_account", "enrollment_growth_pct"]


def describe(panel):
    records = []
    for year, group in panel.groupby("year"):
        eligible = group.dropna(subset=["adoption_pct_total"])
        matched = group.dropna(subset=["actual_mw_total", "potential_mw_total"])
        paired = matched[matched.potential_mw_total.gt(0)]
        enrollment = group.enrollment_total.sum(min_count=1)
        shares = group.enrollment_total / enrollment
        records.append(dict(year=year, reporting_states=group.dr_rows.notna().sum(),
                            adoption_states=len(eligible), enrollment_total=enrollment,
                            weighted_adoption_pct=100 * eligible.enrollment_total.sum() / eligible.accounts_total.sum(),
                            unweighted_adoption_pct=eligible.adoption_pct_total.mean(),
                            all_accounts_scenario_pct=100 * enrollment / group.accounts_total.sum(),
                            top5_share_pct=100 * shares.nlargest(5).sum(), hhi=(shares ** 2).sum(),
                            actual_mw=group.actual_mw_total.sum(min_count=1),
                            potential_mw=group.potential_mw_total.sum(min_count=1),
                            matched_actual_potential_pct=100 * paired.actual_mw_total.sum() / paired.potential_mw_total.sum(),
                            matched_peak_states=len(paired),
                            matched_reporter_actual_potential_pct=100 * group.paired_actual_mw.sum() / group.paired_potential_mw.sum(),
                            energy_mwh=group.energy_mwh_total.sum(min_count=1)))
    annual = pd.DataFrame(records)
    sectors = []
    for sector in SECTORS[:-1]:
        for year, group in panel.groupby("year"):
            paired = group.dropna(subset=[f"adoption_pct_{sector}"])
            sectors.append(dict(year=year, sector=sector, matched_states=len(paired),
                                enrollment=group[f"enrollment_{sector}"].sum(min_count=1),
                                actual_mw=group[f"actual_mw_{sector}"].sum(min_count=1),
                                weighted_adoption_pct=(100 * paired[f"enrollment_{sector}"].sum() /
                                                       paired[f"accounts_{sector}"].sum()) if len(paired) else np.nan))
    first_positive = panel[panel.enrollment_total.gt(0)].groupby("state").year.min()
    cohort = panel.assign(first_reported_positive=panel.state.map(first_positive))
    cohort["cohort"] = np.select(
        [cohort.first_reported_positive.le(2015), cohort.first_reported_positive.notna()],
        ["Positive by 2015", "First positive after 2015"], default="No positive filing"
    )
    cohorts = cohort.groupby("cohort").agg(states=("state", "nunique"),
                                            mean_adoption_pct=("adoption_pct_total", "mean"),
                                            observed_rates=("adoption_pct_total", "count")).reset_index()
    first_threshold = panel[panel.adoption_pct_total.ge(5)].groupby("state").year.min()
    threshold = panel.assign(first_5pct_year=panel.state.map(first_threshold))
    threshold["cohort"] = np.select(
        [threshold.first_5pct_year.le(2016), threshold.first_5pct_year.notna()],
        ["Reached 5 by 2016", "First reached 5 after 2016"], default="Never observed at 5"
    )
    threshold_results = threshold[threshold.year.ge(2017)].groupby("cohort").agg(
        states=("state","nunique"), mean_adoption_pct=("adoption_pct_total","mean"),
        observed_rates=("adoption_pct_total","count"),
        median_potential_kw_per_account=("potential_kw_per_account","median")
    ).reset_index()
    summaries = []
    for name, subset in [("full scaffold", panel), ("2017–25", panel[panel.year.ge(2017)]),
                         ("positive enrollment", panel[panel.enrollment_total.gt(0)]),
                         ("2025", panel[panel.year.eq(panel.year.max())])]:
        summary = subset[VARIABLES].describe(percentiles=[.1, .5, .9]).T.reset_index(names="variable")
        summaries.append(summary.assign(sample=name, missing=lambda table: len(subset)-table["count"]))
    latest = panel[panel.year.eq(panel.year.max())].sort_values("adoption_pct_total", ascending=False)
    pair = panel[panel.year.isin([panel.year.min(), panel.year.max()])].pivot(index="state", columns="year", values="adoption_pct_total")
    change = (pair.iloc[:, 1] - pair.iloc[:, 0]).rename("change_pp").reset_index()
    return {"annual_trends": annual, "sectors": pd.DataFrame(sectors), "cohorts": cohorts,
            "state_cohorts": cohort[["state", "first_reported_positive", "cohort"]].drop_duplicates(),
            "threshold_cohorts": threshold_results,
            "state_threshold_cohorts": threshold[["state", "first_5pct_year", "cohort"]].drop_duplicates(),
            "summary_statistics": pd.concat(summaries), "latest_state_rankings": latest,
            "endpoint_change": change,
            "descriptive_correlations": panel[VARIABLES].corr().reset_index()}
