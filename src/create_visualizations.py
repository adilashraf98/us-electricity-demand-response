import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize, TwoSlopeNorm
from matplotlib.patches import Polygon
import numpy as np

from .clean_data import STATES
from .econometric_analysis import PRICE

NAVY = "#142639"
TEAL = "#147d76"
RUST = "#bd6244"
GRAY = "#dbe3e8"
SOURCE = "Source: U.S. Energy Information Administration, Form EIA-861. 50 states."


def plot_all(panel, tables, folder, config):
    folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": NAVY, "axes.labelcolor": NAVY,
                         "axes.edgecolor": "#adbdc7", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titleweight": "bold",
                         "font.size": 10, "xtick.color": NAVY, "ytick.color": NAVY,
                         "legend.frameon": False, "pdf.fonttype": 42})

    def start(title, wide=False):
        figure, axis = plt.subplots(figsize=(8.7, 5.0 if not wide else 5.9))
        figure.text(.105, .93, title, fontsize=16, fontweight="bold")
        figure.subplots_adjust(left=.11, right=.92, top=.83, bottom=.21)
        return figure, axis

    def finish(figure, axis, filename, note, xlabel="", ylabel="", grid=True):
        axis.set(xlabel=xlabel, ylabel=ylabel)
        if grid:
            axis.grid(axis="y", alpha=.22)
            axis.set_axisbelow(True)
        figure.text(.105, .086, SOURCE, fontsize=8, color="#425869")
        figure.text(.105, .050, note, fontsize=8, color="#425869")
        figure.savefig(folder / f"{filename}.png", dpi=300, facecolor="white")
        figure.savefig(folder / f"{filename}.pdf", facecolor="white")
        plt.close(figure)

    annual = tables["annual_trends"]
    years = annual.year
    figure, axis = start("Reported demand response enrollment")
    axis.plot(years, annual.enrollment_total / 1e6, marker="o", color=TEAL, lw=2.4)
    finish(figure, axis, "01_enrollment", "The series sums numeric filings. Accounts may appear in multiple programs.",
           "Reporting year", "Reported enrollments (millions)")

    figure, axis = start("Reported peak reductions and potential")
    axis.plot(years, annual.potential_mw / 1000, marker="o", color=NAVY, label="Potential")
    axis.plot(years, annual.actual_mw / 1000, marker="o", color=TEAL, label="Actual")
    axis.set_ylim(bottom=0)
    axis.legend(loc="center right")
    finish(figure, axis, "02_peak_savings", "Summed reporter-level measures can refer to different system peak hours.",
           "Reporting year", "Reported peak savings (GW)")

    figure, axis = start("Residential programs account for most enrollment")
    sector_wide = tables["sectors"].pivot(index="year", columns="sector", values="enrollment")
    ordered = ["residential", "commercial", "industrial", "transportation"]
    axis.stackplot(years, *(sector_wide[sector].fillna(0) / 1e6 for sector in ordered),
                   labels=[sector.title() for sector in ordered], colors=[TEAL, NAVY, RUST, "#c8a77d"])
    axis.legend(loc="lower center", bbox_to_anchor=(.5, 1.01), ncol=4, fontsize=8)
    finish(figure, axis, "03_sectors", "Bands show sums of reported numeric counts. Empty sector counts contribute no plotted area.",
           "Reporting year", "Reported enrollments (millions)")

    boundaries = json.loads((config / "us-states.geojson").read_text(encoding="utf-8"))["features"]
    if sorted(feature["properties"]["state"] for feature in boundaries) != STATES:
        raise ValueError("State boundaries must match all 50 panel states exactly")
    latest = tables["latest_state_rankings"].set_index("state")

    def choropleth(series, title, filename, color, scale, unit, note):
        figure, axis = start(title, wide=True)
        insets = {"AK": figure.add_axes([.12, .19, .16, .19]), "HI": figure.add_axes([.28, .20, .12, .14])}
        palette = plt.get_cmap(color)
        for feature in boundaries:
            state = feature["properties"]["state"]
            value = series.get(state, np.nan)
            land = feature["geometry"]
            polygons = land["coordinates"] if land["type"] == "MultiPolygon" else [land["coordinates"]]
            place = insets.get(state, axis)
            for polygon in polygons:
                coordinates = np.array(polygon[0])
                if state == "AK":
                    coordinates[:, 0] = np.where(coordinates[:, 0] > 0, coordinates[:, 0] - 360, coordinates[:, 0])
                place.add_patch(Polygon(coordinates, facecolor=palette(scale(value)) if np.isfinite(value) else GRAY,
                                        edgecolor="white", linewidth=.57))
        axis.set(xlim=(-125,-66), ylim=(24,50), aspect=1.27)
        for state, inset in insets.items():
            inset.autoscale_view()
            inset.set_aspect(1.30)
            inset.set_title(state, loc="left", fontsize=8)
            inset.axis("off")
        axis.axis("off")
        bar_ax = figure.add_axes([.55, .157, .32, .022])
        bar = figure.colorbar(plt.cm.ScalarMappable(norm=scale, cmap=palette), cax=bar_ax, orientation="horizontal",
                              extend="both" if isinstance(scale, TwoSlopeNorm) else "max")
        bar.set_label(unit, fontsize=9)
        finish(figure, axis, filename, note, grid=False)

    rate = latest.adoption_pct_total
    choropleth(rate, "Demand response enrollment per 100 accounts, 2025", "04_state_adoption", "GnBu",
                Normalize(0, rate.quantile(.95), clip=True), "Enrollments per 100 retail accounts",
                "Gray indicates missing enrollment. Colors saturate at the 95th percentile. Boundaries: U.S. Census Bureau.")
    change = tables["endpoint_change"].set_index("state").change_pp
    limit = change.abs().quantile(.93)
    choropleth(change, "Change in reported enrollment rates, 2013–2025", "05_state_change", "BrBG",
                TwoSlopeNorm(0, -limit, limit), "Change (percentage points)",
                "Gray indicates a missing endpoint. Colors saturate at the 93rd percentile. Boundaries: U.S. Census Bureau.")

    figure, axis = start("Retail prices and enrollment across states, 2025")
    axis.scatter(latest[PRICE], rate, c=TEAL, alpha=.72, edgecolor="white", s=45)
    for state, row in latest.head(4).iterrows():
        axis.annotate(state, (row[PRICE], row.adoption_pct_total), xytext=(4, 4), textcoords="offset points", fontsize=8)
    finish(figure, axis, "06_price_scatter", "Each dot represents one state with both measures. Prices are nominal revenue per kWh.",
           "Average retail price (cents per kWh)", "Enrollments per 100 retail accounts")

    figure, axis = start("Reported incentives and actual peak reductions, 2025")
    cost = latest[latest.incentives_kusd_total.gt(0) & latest.actual_mw_total.gt(0)]
    axis.scatter(cost.incentives_kusd_total / 1000, cost.actual_mw_total, c=TEAL, alpha=.74, s=43)
    axis.set(xscale="log", yscale="log")
    finish(figure, axis, "07_incentives", "Positive reported amounts only. Incentives are annual nominal payments.",
           "Reported incentives ($ million, log scale)", "Reported actual peak reduction (MW, log scale)")

    figure, axis = start("Price estimates vary across model specifications", wide=True)
    order = ["Pooled adjusted", "State fixed effects", "Two-way fixed effects", "Balanced complete cases",
             "Customer-weighted", "Full window 2013–25", "No filing equals zero scenario"]
    estimates = tables["models"].query("term == @PRICE").set_index("model").loc[order].iloc[::-1]
    figure.subplots_adjust(left=.33)
    positions = range(len(estimates))
    axis.axvline(0, color="#8ea1ac", lw=1.1)
    axis.errorbar(estimates.coefficient, positions,
                  xerr=[estimates.coefficient-estimates.ci_low, estimates.ci_high-estimates.coefficient],
                  fmt="o", color=TEAL, capsize=3)
    axis.set_yticks(list(positions), estimates.index)
    finish(figure, axis, "08_coefficients", "95% confidence intervals use state-clustered standard errors.",
           "Change in enrollments per 100 accounts per 1 cent/kWh", grid=False)

    figure, axis = start("Demand response enrollment coverage by state", wide=True)
    coverage = panel.pivot(index="state", columns="year", values="enrollment_total").notna()
    figure.subplots_adjust(left=.105, right=.92, top=.84, bottom=.225)
    axis.imshow(coverage, cmap=matplotlib.colors.ListedColormap([GRAY, TEAL]), aspect="auto", interpolation="none")
    axis.set_xticks(range(len(years)), years, fontsize=8)
    axis.set_yticks(range(0, len(coverage), 2), coverage.index[::2], fontsize=6)
    finish(figure, axis, "09_coverage", "Teal indicates a numeric state total. Gray indicates missing enrollment.",
           "Reporting year", grid=False)
