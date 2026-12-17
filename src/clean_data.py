"""Read the published worksheet grain and retain survey blanks."""
from io import BytesIO
from pathlib import PurePosixPath
import re

import pandas as pd

STATES = sorted("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split())
SECTORS = ["residential", "commercial", "industrial", "transportation", "total"]
DR = {
    "number of customers enrolled": "enrollment",
    "energy savings (mwh)": "energy_mwh",
    "potential peak demand savings (mw)": "potential_mw",
    "actual peak demand savings (mw)": "actual_mw",
    "customer incentives (thousand dollars)": "incentives_kusd",
    "all other costs (thousand dollars)": "other_kusd",
}
SALES = {"thousand dollars": "revenue_kusd", "megawatthours": "sales_mwh", "count": "accounts"}
PATTERNS = {"dr": "Demand_Response", "sales": "Sales_Ult_Cust", "ops": "Operational_Data"}
MARKERS = {"", ".", "-", "--", "na", "n/a", "nan", "none"}


def label(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()


def numeric(series):
    text = series.astype("string").str.strip().str.replace(",", "", regex=False)
    missing = text.isna() | text.str.lower().isin(MARKERS)
    return pd.to_numeric(text.mask(missing), errors="raise").astype(float)


def read_sheet(archive, kind, year):
    pattern = re.compile(rf"{PATTERNS[kind]}_{year}\.xlsx?", re.I)
    members = [name for name in archive.namelist() if pattern.fullmatch(PurePosixPath(name).name)]
    if len(members) != 1:
        raise ValueError((year, kind, members))
    with pd.ExcelFile(BytesIO(archive.read(members[0]))) as workbook:
        state_sheet = "demand response states" if kind == "dr" else "states"
        sheets = [name for name in workbook.sheet_names if label(name) == state_sheet]
        if len(sheets) != 1:
            raise ValueError((year, kind, workbook.sheet_names))
        raw = workbook.parse(sheets[0], header=None, dtype=object, keep_default_na=False)
    header_matches = raw.index[raw.iloc[:, 0].map(label).eq("data year")].tolist()
    if len(header_matches) != 1:
        raise ValueError((year, kind, header_matches))
    header = header_matches[0]
    fields = raw.iloc[header].map(label)
    groups = raw.iloc[header - (2 if kind == "sales" else 1)].replace("", pd.NA).ffill().map(label)
    body = raw.iloc[header + 1:].copy()
    mapping = {"data year": "year", "utility number": "utility", "utility name": "utility_name", "state": "state",
               "ba code": "ba", "nerc region": "nerc", "service type": "service",
               "part": "part", "data type o observed i imputed": "data_type"}
    columns = {index: mapping[field] for index, field in fields.items() if field in mapping}
    metrics = {}
    if kind == "dr":
        dr_labels = {label(key): val for key, val in DR.items()}
        metrics = {index: f"{dr_labels[groups[index]]}_{field}" for index, field in fields.items()
                   if field in SECTORS and groups[index] in dr_labels}
        expected = {f"{name}_{sector}" for name in DR.values() for sector in SECTORS}
    elif kind == "sales":
        metrics = {index: f"{SALES[field]}_{groups[index]}" for index, field in fields.items()
                   if field in SALES and groups[index] in SECTORS}
        expected = {f"{name}_{sector}" for name in SALES.values() for sector in SECTORS}
    else:
        names = {"summer peak demand": "reported_summer_mw", "winter peak demand": "reported_winter_mw",
                 "retail sales": "operational_sales_mwh", "sales to ultimate customers": "operational_sales_mwh"}
        metrics = {index: names[field] for index, field in fields.items() if field in names}
        expected = set(names.values())
    if set(metrics.values()) != expected or len(metrics) != len(expected):
        raise ValueError((year, kind, expected - set(metrics.values()), metrics))
    out = body[list(columns) + list(metrics)].rename(columns=columns | metrics)
    parsed_year = pd.to_numeric(out.year, errors="coerce")
    parsed_utility = pd.to_numeric(out.utility, errors="coerce")
    row_mask = parsed_year.notna() & parsed_utility.notna()
    if not parsed_year[row_mask].eq(year).all():
        raise ValueError(f"Unexpected year in {kind} workbook for {year}")
    if out.loc[~row_mask, [*metrics.values()]].apply(
        lambda column: pd.to_numeric(column, errors="coerce").notna()
    ).any().any():
        raise ValueError(f"Nonrecord rows with numeric values in {kind} {year}")
    out = out.loc[row_mask].copy()
    out["year"] = year
    out["source_row"] = out.index + 1
    out["utility"] = parsed_utility.loc[row_mask].astype(int)
    out["state"] = out.state.astype("string").str.strip().str.upper()
    for field in expected:
        out[field] = numeric(out[field])
    return out, sorted(expected)


def deduplicate(frame, key, metrics, split=None):
    """Retain audited split records and reject unrecognized key collisions."""
    split = pd.Series(False, index=frame.index) if split is None else split
    unique = frame.loc[~split].drop_duplicates(key + metrics)
    conflicts = unique[unique.duplicated(key, keep=False)]
    if not conflicts.empty:
        raise ValueError(f"Conflicting keys {key}: {conflicts.head(8).to_dict('records')}")
    return pd.concat([unique, frame.loc[split]]).sort_index(), int((~split).sum() - len(unique))
