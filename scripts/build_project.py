"""Build processed data, results tables, and charts for the emptiest state project.

Sources (see PROVENANCE.md):
- Census Vintage 2024 county population estimates, July 1, 2024 (POPESTIMATE2024)
- Census 2024 Gazetteer county and state land area
Contest scope: the 50 states. District of Columbia is kept only as a labeled
contrast. Puerto Rico is excluded because the county estimates file does not
cover it, and it is not a state.
"""
import io
import os
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")
RESULTS = os.path.join(ROOT, "results")
CHARTS = os.path.join(ROOT, "charts")
DOC_CHARTS = os.path.join(ROOT, "docs", "charts")
for d in (PROC, RESULTS, CHARTS, DOC_CHARTS):
    os.makedirs(d, exist_ok=True)

NAVY = "#12355B"
CYAN = "#00A6C6"
TEAL = "#2A9D8F"
SAND = "#E9C46A"
CORAL = "#E76F51"
GRAY = "#6C757D"
LIGHT = "#EAF6FA"
CANDIDATES = ["Alaska", "Wyoming", "Montana", "North Dakota", "South Dakota",
              "New Mexico", "Nevada"]
COLORS = {"Alaska": CYAN, "Wyoming": TEAL, "Montana": "#457B9D",
          "North Dakota": SAND, "South Dakota": "#BC6C25",
          "New Mexico": CORAL, "Nevada": "#7B2CBF"}

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": "#CCCCCC", "axes.grid": True,
    "grid.color": "#E5E5E5", "grid.linewidth": 0.6,
    "font.family": "DejaVu Sans", "axes.titlesize": 13,
    "axes.titleweight": "bold", "axes.labelsize": 10,
})


def read_gazetteer(path, geoid_len):
    zf = zipfile.ZipFile(path)
    df = pd.read_csv(io.BytesIO(zf.read(zf.namelist()[0])), sep="\t",
                     encoding="latin-1", dtype=str)
    df.columns = [c.strip() for c in df.columns]
    for c in ["ALAND", "AWATER", "ALAND_SQMI", "AWATER_SQMI", "INTPTLAT", "INTPTLONG"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["GEOID"] = df["GEOID"].str.strip().str.zfill(geoid_len)
    return df


def load_counties():
    pop = pd.read_csv(os.path.join(RAW, "co-est2024-alldata.csv"),
                      encoding="latin-1", low_memory=False)
    gaz = read_gazetteer(os.path.join(RAW, "2024_Gaz_counties_national.zip"), 5)
    cty = pop[pop["SUMLEV"] == 50].copy()
    cty["GEOID"] = (cty["STATE"].astype(str).str.zfill(2)
                    + cty["COUNTY"].astype(str).str.zfill(3))
    d = cty.merge(gaz[["GEOID", "USPS", "ALAND_SQMI", "AWATER_SQMI",
                       "INTPTLAT", "INTPTLONG"]], on="GEOID", how="inner")
    assert len(d) == len(cty) == 3144, (len(d), len(cty))
    out = pd.DataFrame({
        "geoid": d["GEOID"],
        "state": d["STNAME"],
        "state_abbr": d["USPS"],
        "county": d["CTYNAME"],
        "population_2024": d["POPESTIMATE2024"].astype(int),
        "land_sq_mi": d["ALAND_SQMI"].round(3),
        "water_sq_mi": d["AWATER_SQMI"].round(3),
        "latitude": d["INTPTLAT"],
        "longitude": d["INTPTLONG"],
    })
    out["density_per_sq_mi"] = out["population_2024"] / out["land_sq_mi"]
    return out.sort_values(["state", "county"]).reset_index(drop=True)


def state_metrics(counties):
    rows = []
    for state, g in counties.groupby("state"):
        pop_t = g["population_2024"].sum()
        land = g["land_sq_mi"].sum()
        weighted = float((g["population_2024"] * g["density_per_sq_mi"]).sum() / pop_t)
        by_density = g.sort_values("density_per_sq_mi", ascending=False)
        cum_pop = by_density["population_2024"].cumsum()
        k = int((cum_pop < 0.90 * pop_t).sum()) + 1
        top = by_density.iloc[:k]
        empty = g[g["density_per_sq_mi"] < 1.0]
        biggest = g.loc[g["population_2024"].idxmax()]
        rows.append({
            "state": state,
            "state_abbr": g["state_abbr"].iloc[0],
            "population_2024": int(pop_t),
            "land_sq_mi": round(float(land), 3),
            "county_equivalents": int(len(g)),
            "raw_density": pop_t / land,
            "lived_density_weighted": weighted,
            "land_share_for_90pct_pct": float(top["land_sq_mi"].sum() / land * 100),
            "counties_for_90pct": k,
            "pop_share_in_those_counties_pct": float(top["population_2024"].sum() / pop_t * 100),
            "empty_land_share_pct": float(empty["land_sq_mi"].sum() / land * 100),
            "empty_land_sq_mi": float(empty["land_sq_mi"].sum()),
            "empty_counties": int(len(empty)),
            "largest_county": biggest["county"],
            "largest_county_pop_share_pct": float(biggest["population_2024"] / pop_t * 100),
        })
    m = pd.DataFrame(rows)
    states50 = m[m["state"] != "District of Columbia"].copy()
    for col, rank_col, asc in [
        ("raw_density", "rank_raw", True),
        ("lived_density_weighted", "rank_lived", True),
        ("land_share_for_90pct_pct", "rank_concentration", True),
        ("empty_land_share_pct", "rank_empty", False),
    ]:
        states50[rank_col] = states50[col].rank(method="min", ascending=asc).astype(int)
    dc = m[m["state"] == "District of Columbia"].copy()
    for c in ["rank_raw", "rank_lived", "rank_concentration", "rank_empty"]:
        dc[c] = np.nan
    out = pd.concat([states50, dc], ignore_index=True)
    out["in_contest_50_states"] = out["state"] != "District of Columbia"
    return out.sort_values("raw_density").reset_index(drop=True)


def save_chart(fig, name):
    for folder in (CHARTS, DOC_CHARTS):
        fig.savefig(os.path.join(folder, name), dpi=170, bbox_inches="tight")
    plt.close(fig)
    print("chart", name)


def barh(df, col, title, xlabel, name, fmt="{:,.1f}", highlight=None):
    d = df.iloc[::-1]
    colors = [COLORS.get(s, "#B9D6E2") for s in d["state"]]
    if highlight:
        colors = [CORAL if s == highlight else c for s, c in zip(d["state"], colors)]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    bars = ax.barh(d["state"], d[col], color=colors, edgecolor=NAVY, linewidth=0.5)
    for bar, v in zip(bars, d[col]):
        ax.text(bar.get_width() * 1.02, bar.get_y() + bar.get_height() / 2,
                fmt.format(v), va="center", fontsize=9, color=NAVY)
    ax.set_title(title, color=NAVY, loc="left")
    ax.set_xlabel(xlabel)
    ax.set_xlim(0, d[col].max() * 1.22)
    ax.grid(axis="y", visible=False)
    save_chart(fig, name)


def main():
    counties = load_counties()
    metrics = state_metrics(counties)
    counties.to_csv(os.path.join(PROC, "counties_2024.csv"), index=False)
    metrics.to_csv(os.path.join(PROC, "state_metrics_2024.csv"), index=False)
    s50 = metrics[metrics["in_contest_50_states"]].copy()

    # Results tables, one per round plus the scoreboard.
    s50.nsmallest(10, "raw_density").to_csv(
        os.path.join(RESULTS, "round1_raw_density_bottom10.csv"), index=False)
    s50.nsmallest(10, "lived_density_weighted").to_csv(
        os.path.join(RESULTS, "round2_lived_density_bottom10.csv"), index=False)
    s50.nsmallest(10, "land_share_for_90pct_pct").to_csv(
        os.path.join(RESULTS, "round3_concentration_top10.csv"), index=False)
    s50.nlargest(10, "empty_land_share_pct").to_csv(
        os.path.join(RESULTS, "round4_empty_land_top10.csv"), index=False)
    cand = s50[s50["state"].isin(CANDIDATES)].copy()
    cand = cand.sort_values("raw_density")
    cand.to_csv(os.path.join(RESULTS, "candidate_scoreboard.csv"), index=False)
    counties.nsmallest(15, "density_per_sq_mi").to_csv(
        os.path.join(RESULTS, "emptiest_counties_15.csv"), index=False)
    s50.nlargest(5, "raw_density").to_csv(
        os.path.join(RESULTS, "densest_states_top5.csv"), index=False)
    for st in ["Alaska", "Nevada", "Wyoming"]:
        counties[counties["state"] == st].sort_values(
            "density_per_sq_mi", ascending=False).to_csv(
            os.path.join(RESULTS, f"counties_{st.lower()}.csv"), index=False)

    # Charts.
    barh(s50.nsmallest(10, "raw_density"), "raw_density",
         "Round 1: raw density, the emptiest states on paper",
         "People per square mile of land, 2024 estimate",
         "01_round1_raw_density.png", fmt="{:,.2f}")
    barh(s50.nsmallest(10, "lived_density_weighted"), "lived_density_weighted",
         "Round 2: lived density, where people actually are",
         "Population-weighted county density, people per square mile",
         "02_round2_lived_density.png", fmt="{:,.1f}")
    barh(s50.nsmallest(10, "land_share_for_90pct_pct"), "land_share_for_90pct_pct",
         "Round 3: how little land holds 90 percent of the people",
         "Share of state land in the densest counties holding 90 percent, percent",
         "03_round3_concentration.png", fmt="{:,.1f}%")
    barh(s50.nlargest(10, "empty_land_share_pct"), "empty_land_share_pct",
         "Round 4: land in counties under 1 person per square mile",
         "Share of state land, percent",
         "04_round4_empty_land.png", fmt="{:,.1f}%")

    # Rank bump chart for candidates.
    fig, ax = plt.subplots(figsize=(9, 5.4))
    rounds = ["rank_raw", "rank_lived", "rank_concentration", "rank_empty"]
    labels = ["Round 1\nraw density", "Round 2\nlived density",
              "Round 3\nconcentration", "Round 4\nempty land"]
    for _, r in cand.iterrows():
        y = [r[c] for c in rounds]
        ax.plot(range(4), y, marker="o", linewidth=2.4,
                color=COLORS[r["state"]], label=r["state"])
        ax.annotate(r["state"], (3.05, y[-1]), fontsize=9,
                    color=COLORS[r["state"]], va="center", fontweight="bold")
    ax.set_xticks(range(4), labels)
    ax.set_ylabel("Rank among the 50 states, 1 is emptiest by that definition")
    ax.set_title("The crown keeps moving: candidate ranks by round",
                 color=NAVY, loc="left")
    ax.invert_yaxis()
    ax.set_xlim(-0.1, 3.75)
    ax.grid(axis="x", visible=False)
    save_chart(fig, "05_candidate_rank_bump.png")

    # Scatter raw vs lived, log log.
    fig, ax = plt.subplots(figsize=(9, 5.6))
    others = s50[~s50["state"].isin(CANDIDATES)]
    ax.scatter(others["raw_density"], others["lived_density_weighted"],
               s=42, color="#B9D6E2", edgecolor=NAVY, linewidth=0.4, label="Other states")
    for _, r in cand.iterrows():
        ax.scatter(r["raw_density"], r["lived_density_weighted"], s=110,
                   color=COLORS[r["state"]], edgecolor=NAVY, linewidth=0.7, zorder=5)
        ax.annotate(r["state"], (r["raw_density"], r["lived_density_weighted"]),
                    xytext=(6, 6), textcoords="offset points", fontsize=9,
                    fontweight="bold", color=NAVY)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Raw density, people per square mile (log scale)")
    ax.set_ylabel("Lived density, weighted (log scale)")
    ax.set_title("Empty on paper is not the same as empty where you live",
                 color=NAVY, loc="left")
    ax.legend(frameon=False, fontsize=9)
    save_chart(fig, "06_raw_vs_lived_scatter.png")

    # County density strip for Alaska, Nevada, Wyoming.
    fig, ax = plt.subplots(figsize=(9, 4.8))
    for i, st in enumerate(["Wyoming", "Nevada", "Alaska"]):
        g = counties[counties["state"] == st]
        y = np.random.default_rng(7).normal(i, 0.06, len(g))
        ax.scatter(g["density_per_sq_mi"], y, s=70, color=COLORS[st],
                   edgecolor=NAVY, linewidth=0.5, alpha=0.9)
    ax.axvline(1.0, color=CORAL, linestyle="--", linewidth=1.6)
    ax.text(1.08, 2.42, "1 person per square mile", color=CORAL, fontsize=9)
    ax.set_yticks(range(3), ["Wyoming counties", "Nevada counties", "Alaska county equivalents"])
    ax.set_xscale("log")
    ax.set_xlabel("County density, people per square mile (log scale). Each dot is one county.")
    ax.set_title("Inside the finalists: one dot per county", color=NAVY, loc="left")
    ax.grid(axis="y", visible=False)
    save_chart(fig, "07_county_density_strip.png")

    # Contrast chart: densest vs emptiest.
    contrast = pd.concat([s50.nlargest(3, "raw_density"),
                          s50.nsmallest(3, "raw_density")])
    barh(contrast.sort_values("raw_density", ascending=False), "raw_density",
         "The other extreme: densest states vs emptiest states",
         "People per square mile of land, 2024 estimate (note the scale)",
         "08_densest_vs_emptiest.png", fmt="{:,.1f}")

    print(metrics[metrics["state"].isin(CANDIDATES + ["New Jersey", "District of Columbia"])]
          .round(3).to_string(index=False))
    print("counties:", len(counties), "states in contest:", int(s50.shape[0]))


if __name__ == "__main__":
    main()
