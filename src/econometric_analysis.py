"""Linear panel associations with state-clustered CR1 inference."""
import numpy as np
import pandas as pd
from scipy.stats import t

OUTCOME = "adoption_pct_total"
PRICE = "price_cents_total"
CONTROLS = ["sales_share_pct_industrial", "sales_share_pct_commercial", "log_mwh_per_account"]
TERMS = [PRICE, *CONTROLS]


def design(frame, terms, effects):
    intercept = pd.DataFrame({"intercept": 1.0}, index=frame.index)
    dummies = [pd.get_dummies(frame[col].astype(str), prefix=col, dtype=float, drop_first=True) for col in effects]
    return pd.concat([intercept, frame[terms], *dummies], axis=1)


def fit(data, name, terms, outcome=OUTCOME, effects=("state", "year"), weight=None, eligible=None):
    eligible = len(data) if eligible is None else eligible
    sample = data.dropna(subset=[outcome, *terms, *([weight] if weight else [])]).copy()
    design_frame = design(sample, terms, effects)
    weights = np.sqrt(sample[weight].to_numpy()) if weight else np.ones(len(sample))
    matrix = design_frame.to_numpy(dtype=float) * weights[:, None]
    target = sample[outcome].to_numpy(dtype=float) * weights
    coefficients, _, rank, _ = np.linalg.lstsq(matrix, target, rcond=None)
    count, parameters = matrix.shape
    clusters = sample.state.nunique()
    if rank != parameters or count <= rank or clusters < 2:
        raise ValueError(f"{name} is unidentified, with rank {rank}/{parameters} and {clusters} clusters")
    residual = target - matrix @ coefficients
    scores = pd.DataFrame(matrix * residual[:, None], index=sample.state).groupby(level=0).sum().to_numpy()
    inverse_design = np.linalg.pinv(matrix)
    bread = inverse_design @ inverse_design.T
    correction = clusters / (clusters - 1) * (count - 1) / (count - rank)
    covariance = correction * bread @ (scores.T @ scores) @ bread
    stderr = np.sqrt(np.maximum(0, np.diag(covariance)))
    total = ((target - np.average(sample[outcome], weights=weights ** 2) * weights) ** 2).sum()
    fit_rows = pd.DataFrame({
        "model": name, "term": design_frame.columns, "coefficient": coefficients, "cluster_se": stderr,
        "ci_low": coefficients - t.ppf(.975, clusters - 1) * stderr,
        "ci_high": coefficients + t.ppf(.975, clusters - 1) * stderr,
        "p_value": 2 * t.sf(np.abs(coefficients / stderr), clusters - 1),
        "observations": count, "state_clusters": clusters, "r_squared": 1 - residual @ residual / total,
        "outcome": outcome, "effects": "+".join(effects) or "none", "weight": weight or "none",
    })
    tracking = dict(model=name, eligible_rows=eligible, input_rows=len(data), observations=count,
                    missing_complete_case=len(data) - count, states=clusters,
                    start=sample.year.min(), end=sample.year.max(), parameters=rank)
    missing = data[[outcome, *terms, *([weight] if weight else [])]].isna().sum().rename("missing").reset_index()
    missing.columns = ["variable", "missing"]
    return fit_rows[fit_rows.term.isin(terms)], tracking, sample, missing.assign(model=name)


def analyze(panel):
    main = panel[panel.year.ge(2017)].copy()
    common = main.dropna(subset=[OUTCOME, *TERMS])
    balanced_states = common.groupby("state").size().loc[lambda count: count.eq(main.year.nunique())].index
    lead_state = main.groupby("state").enrollment_total.sum(min_count=1).idxmax()
    largest_rate = main.groupby("state")[OUTCOME].max().idxmax()
    cutoff = common[OUTCOME].quantile(.99)
    scenario = main.copy()
    scenario.loc[scenario.dr_rows.isna(), OUTCOME] = 0
    lagged = main.assign(lag_price=main.groupby("state")[PRICE].shift())
    specifications = [
        ("Pooled price only", common, [PRICE], {"effects": (), "eligible": len(main)}),
        ("Pooled adjusted", main, TERMS, {"effects": ()}),
        ("State fixed effects", main, TERMS, {"effects": ("state",)}),
        ("Two-way fixed effects", main, TERMS, {}),
        ("Full window 2013–25", panel, TERMS, {}),
        ("Legacy window 2013–23", panel[panel.year.le(2023)], TERMS, {}),
        ("Pre-2020 BA era", main[main.year.le(2019)], TERMS, {}),
        ("2020 onward", main[main.year.ge(2020)], TERMS, {}),
        ("2017–22 before energy reclassification", main[main.year.le(2022)], TERMS, {}),
        ("Balanced complete cases", main[main.state.isin(balanced_states)], TERMS, {}),
        ("Customer-weighted", main, TERMS, {"weight": "accounts_total"}),
        ("Exclude largest enrollment state", main[main.state.ne(lead_state)], TERMS, {}),
        ("Exclude highest adoption state", main[main.state.ne(largest_rate)], TERMS, {}),
        ("Trim top 1% of adoption", main[main[OUTCOME].le(cutoff) | main[OUTCOME].isna()], TERMS, {}),
        ("No filing equals zero scenario", scenario, TERMS, {}),
        ("Inverse hyperbolic sine", main, TERMS, {"outcome": "asinh_adoption"}),
        ("Residential adoption", main, ["price_cents_residential", *CONTROLS], {"outcome": "adoption_pct_residential"}),
        ("Potential kW per account", main, TERMS, {"outcome": "potential_kw_per_account"}),
        ("One-year lagged price", lagged, ["lag_price", *CONTROLS], {}),
    ]
    results, tracking, missing, loo = [], [], [], []
    for name, data, terms, options in specifications:
        table, record, _, counts = fit(data, name, terms, **options)
        results.append(table)
        tracking.append(record)
        missing.append(counts)
    for state in sorted(common.state.unique()):
        table, _, _, _ = fit(main[main.state.ne(state)], state, TERMS)
        loo.append(table[table.term.eq(PRICE)].rename(columns={"model": "excluded_state"}))
    variation = []
    effects = design(common, [], ("state", "year")).to_numpy()
    predictors = common[TERMS].to_numpy()
    residualized = predictors - effects @ np.linalg.lstsq(effects, predictors, rcond=None)[0]
    corr = pd.DataFrame(residualized, columns=TERMS).corr()
    vif = np.diag(np.linalg.inv(corr.to_numpy()))
    for index, term in enumerate(TERMS):
        variation.append(dict(term=term, pooled_sd=common[term].std(),
                              within_state_sd=(common[term] - common.groupby("state")[term].transform("mean")).std(),
                              twfe_sd=residualized[:, index].std(ddof=1), twfe_vif=vif[index]))
    return {"models": pd.concat(results), "model_samples": pd.DataFrame(tracking),
            "model_missingness": pd.concat(missing), "leave_one_state_out": pd.concat(loo),
            "within_variation": pd.DataFrame(variation), "within_correlations": corr.reset_index()}
