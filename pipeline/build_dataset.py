"""Build the emptiest-state dataset package: raw -> staging -> modeled.

One command: python3 pipeline/build_dataset.py
Reads the untouched Census downloads in data/raw (re-downloads any missing
file from the URLs in PROVENANCE.md), writes cleaned staging tables and a
star schema in data/modeled ready for Power BI and R, then runs data
quality checks and fails loudly if any check breaks.
"""
import io
import os
import sys
import urllib.request
import zipfile

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
STAGING = os.path.join(ROOT, "data", "staging")
MODELED = os.path.join(ROOT, "data", "modeled")
for d in (RAW, STAGING, MODELED):
    os.makedirs(d, exist_ok=True)

RAW_FILES = {
    "co-est2024-alldata.csv":
        "https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv",
    "2024_Gaz_counties_national.zip":
        "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_counties_national.zip",
    "2024_Gaz_state_national.zip":
        "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_state_national.zip",
}

CANDIDATES = ["Alaska", "Wyoming", "Montana", "North Dakota", "South Dakota",
              "New Mexico", "Nevada"]


def ensure_raw():
    for name, url in RAW_FILES.items():
        path = os.path.join(RAW, name)
        if not os.path.exists(path):
            print(f"Downloading {name} from Census")
            urllib.request.urlretrieve(url, path)


def read_gazetteer(name, geoid_len):
    zf = zipfile.ZipFile(os.path.join(RAW, name))
    df = pd.read_csv(io.BytesIO(zf.read(zf.namelist()[0])), sep="\t",
                     encoding="latin-1", dtype=str)
    df.columns = [c.strip() for c in df.columns]
    for c in ["ALAND_SQMI", "AWATER_SQMI", "INTPTLAT", "INTPTLONG"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["GEOID"] = df["GEOID"].str.strip().str.zfill(geoid_len)
    return df


def build_staging():
    """Cleaned, typed tables. Rules: trim names, zero-pad GEOIDs, keep only
    county-equivalent rows (SUMLEV 50), drop Puerto Rico municipios at the
    inner join because the estimates file has no population for them,
    no imputation, nulls stay null and are counted in checks."""
    pop = pd.read_csv(os.path.join(RAW, "co-est2024-alldata.csv"),
                      encoding="latin-1", low_memory=False)
    cty = pop[pop["SUMLEV"] == 50].copy()
    stg_pop = pd.DataFrame({
        "county_geoid": (cty["STATE"].astype(str).str.zfill(2)
                         + cty["COUNTY"].astype(str).str.zfill(3)),
        "state_name": cty["STNAME"].str.strip(),
        "county_name": cty["CTYNAME"].str.strip(),
        "population_2024": cty["POPESTIMATE2024"].astype(int),
    }).sort_values("county_geoid").reset_index(drop=True)

    gaz = read_gazetteer("2024_Gaz_counties_national.zip", 5)
    stg_land = pd.DataFrame({
        "county_geoid": gaz["GEOID"],
        "state_abbr": gaz["USPS"].str.strip(),
        "land_sq_mi": gaz["ALAND_SQMI"].round(3),
        "water_sq_mi": gaz["AWATER_SQMI"].round(3),
        "latitude": gaz["INTPTLAT"],
        "longitude": gaz["INTPTLONG"],
    }).sort_values("county_geoid").reset_index(drop=True)

    gaz_state = read_gazetteer("2024_Gaz_state_national.zip", 2)
    stg_state_land = pd.DataFrame({
        "state_geoid": gaz_state["GEOID"],
        "state_abbr": gaz_state["USPS"].str.strip(),
        "state_land_sq_mi_gazetteer": gaz_state["ALAND_SQMI"].round(3),
    }).sort_values("state_geoid").reset_index(drop=True)

    stg_pop.to_csv(os.path.join(STAGING, "stg_county_population.csv"), index=False)
    stg_land.to_csv(os.path.join(STAGING, "stg_county_land.csv"), index=False)
    stg_state_land.to_csv(os.path.join(STAGING, "stg_state_land.csv"), index=False)
    return stg_pop, stg_land, stg_state_land


def build_modeled(stg_pop, stg_land):
    counties = stg_pop.merge(stg_land, on="county_geoid", how="inner")
    assert len(counties) == len(stg_pop) == 3144, (len(counties), len(stg_pop))
    counties["state_geoid"] = counties["county_geoid"].str[:2]
    counties["density_per_sq_mi"] = (counties["population_2024"]
                                     / counties["land_sq_mi"])

    # dim_state: 50 states plus DC flagged as contrast, never ranked.
    rows = []
    for (geoid, name), g in counties.groupby(["state_geoid", "state_name"]):
        pop_t = int(g["population_2024"].sum())
        land = float(g["land_sq_mi"].sum())
        biggest = g.loc[g["population_2024"].idxmax()]
        rows.append({
            "state_geoid": geoid,
            "state_name": name,
            "state_abbr": g["state_abbr"].iloc[0],
            "in_contest_50_states": name != "District of Columbia",
            "is_candidate": name in CANDIDATES,
            "county_equivalents": int(len(g)),
            "population_2024": pop_t,
            "land_sq_mi": round(land, 3),
            "largest_county_name": biggest["county_name"],
            "largest_county_pop_share_pct": float(
                biggest["population_2024"] / pop_t * 100),
        })
    dim_state = pd.DataFrame(rows).sort_values("state_name").reset_index(drop=True)

    dim_county = counties[["county_geoid", "state_geoid", "state_name",
                           "state_abbr", "county_name", "land_sq_mi",
                           "water_sq_mi", "latitude", "longitude"]].copy()
    dim_county = dim_county.sort_values("county_geoid").reset_index(drop=True)

    fact_county = counties[["county_geoid", "state_geoid", "population_2024",
                            "land_sq_mi", "density_per_sq_mi"]].copy()
    fact_county["is_empty_under_1_per_sq_mi"] = (
        fact_county["density_per_sq_mi"] < 1.0)
    fact_county = fact_county.sort_values("county_geoid").reset_index(drop=True)

    dim_round = pd.DataFrame([
        {"round_number": 1, "round_name": "Raw density",
         "metric_name": "raw_density_per_sq_mi", "metric_unit": "people per sq mi",
         "winner_rule": "lowest wins",
         "definition": "State population divided by state land area, water excluded."},
        {"round_number": 2, "round_name": "Lived density",
         "metric_name": "lived_density_per_sq_mi", "metric_unit": "people per sq mi",
         "winner_rule": "lowest wins",
         "definition": "Population-weighted county density. Average county density experienced by a resident."},
        {"round_number": 3, "round_name": "Concentration",
         "metric_name": "land_share_for_90pct_pct", "metric_unit": "percent of state land",
         "winner_rule": "lowest wins",
         "definition": "Land share of densest whole counties holding at least 90 percent of state population."},
        {"round_number": 4, "round_name": "Empty land",
         "metric_name": "empty_land_share_pct", "metric_unit": "percent of state land",
         "winner_rule": "highest wins",
         "definition": "Share of state land in counties under 1 person per sq mi."},
    ])

    # fact_state_rounds: one row per state per round, 50 states only.
    contest = dim_state[dim_state["in_contest_50_states"]]
    round_rows = []
    for _, s in contest.iterrows():
        g = counties[counties["state_geoid"] == s["state_geoid"]]
        pop_t, land = s["population_2024"], s["land_sq_mi"]
        lived = float((g["population_2024"] * g["density_per_sq_mi"]).sum() / pop_t)
        by_density = g.sort_values("density_per_sq_mi", ascending=False)
        cum = by_density["population_2024"].cumsum()
        k = int((cum < 0.90 * pop_t).sum()) + 1
        top = by_density.iloc[:k]
        empty = g[g["density_per_sq_mi"] < 1.0]
        values = {
            1: (pop_t / land, None, None),
            2: (lived, None, None),
            3: (float(top["land_sq_mi"].sum() / land * 100), k,
                float(top["population_2024"].sum() / pop_t * 100)),
            4: (float(empty["land_sq_mi"].sum() / land * 100),
                int(len(empty)), float(empty["land_sq_mi"].sum())),
        }
        for rnd, (value, support_count, support_value) in values.items():
            round_rows.append({
                "state_geoid": s["state_geoid"],
                "state_name": s["state_name"],
                "round_number": rnd,
                "metric_value": value,
                "support_count": support_count,
                "support_value": support_value,
            })
    fact_rounds = pd.DataFrame(round_rows)
    fact_rounds["rank_in_round"] = 0
    fact_rounds["is_winner"] = False
    for rnd in (1, 2, 3, 4):
        asc = rnd != 4
        ranks = fact_rounds.loc[fact_rounds["round_number"] == rnd,
                                "metric_value"].rank(method="min", ascending=asc)
        fact_rounds.loc[fact_rounds["round_number"] == rnd, "rank_in_round"] = (
            ranks.astype(int))
    fact_rounds["is_winner"] = fact_rounds["rank_in_round"] == 1
    fact_rounds = fact_rounds.sort_values(
        ["round_number", "rank_in_round"]).reset_index(drop=True)

    tables = {"dim_state": dim_state, "dim_county": dim_county,
              "dim_round": dim_round,
              "fact_county_population": fact_county,
              "fact_state_rounds": fact_rounds}
    for name, df in tables.items():
        df.to_csv(os.path.join(MODELED, f"{name}.csv"), index=False)
        print(f"modeled/{name}.csv  {len(df)} rows")
    return tables


def run_checks(stg_pop, stg_land, tables):
    dim_state = tables["dim_state"]
    dim_county = tables["dim_county"]
    fact_county = tables["fact_county_population"]
    fact_rounds = tables["fact_state_rounds"]
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS" if cond else "FAIL"), name)

    def close(a, b, tol=0.001):
        return abs(a - b) <= tol

    def metric(state, rnd):
        r = fact_rounds[(fact_rounds["state_name"] == state)
                        & (fact_rounds["round_number"] == rnd)].iloc[0]
        return r

    check("staging population 3144 rows, no duplicate keys",
          len(stg_pop) == 3144 and stg_pop["county_geoid"].is_unique)
    check("staging land keys unique", stg_land["county_geoid"].is_unique)
    check("dim_state 51 rows, 50 in contest, DC flagged out",
          len(dim_state) == 51
          and int(dim_state["in_contest_50_states"].sum()) == 50
          and not dim_state.set_index("state_name").loc[
              "District of Columbia", "in_contest_50_states"])
    check("dim_county 3144 rows, keys unique, no null land",
          len(dim_county) == 3144 and dim_county["county_geoid"].is_unique
          and dim_county["land_sq_mi"].notna().all())
    check("fact_county_population 3144 rows, no nulls in measures",
          len(fact_county) == 3144
          and fact_county[["population_2024", "density_per_sq_mi"]]
          .notna().all().all())
    check("fact_state_rounds 200 rows, one per state per round",
          len(fact_rounds) == 200
          and not fact_rounds.duplicated(["state_geoid", "round_number"]).any())
    winners = fact_rounds[fact_rounds["is_winner"]].sort_values("round_number")
    check("round winners Alaska, Wyoming, Nevada, Alaska",
          list(winners["state_name"]) == ["Alaska", "Wyoming", "Nevada", "Alaska"])
    check("Alaska raw density 1.296", close(metric("Alaska", 1)["metric_value"], 1.296))
    check("Wyoming lived density 12.932", close(metric("Wyoming", 2)["metric_value"], 12.932))
    nv3 = metric("Nevada", 3)
    check("Nevada concentration 13.064 pct, 3 counties, 90.722 pct people",
          close(nv3["metric_value"], 13.064) and nv3["support_count"] == 3
          and close(nv3["support_value"], 90.722))
    ak4 = metric("Alaska", 4)
    check("Alaska empty land 85.930 pct, 17 counties",
          close(ak4["metric_value"], 85.930) and ak4["support_count"] == 17)
    check("New Jersey raw density 1291.762",
          close(metric("New Jersey", 1)["metric_value"], 1291.762, 0.01))
    yk = fact_county.nsmallest(1, "density_per_sq_mi").iloc[0]
    yk_name = dim_county.set_index("county_geoid").loc[yk["county_geoid"], "county_name"]
    check("emptiest county Yukon-Koyukuk 5099 people, 0.035 per sq mi",
          yk_name == "Yukon-Koyukuk Census Area"
          and yk["population_2024"] == 5099
          and close(yk["density_per_sq_mi"], 0.035))
    ds = dim_state.set_index("state_name")
    check("Anchorage share 39.128 pct of Alaska",
          close(ds.loc["Alaska", "largest_county_pop_share_pct"], 39.128))
    check("Clark County share 73.417 pct of Nevada",
          close(ds.loc["Nevada", "largest_county_pop_share_pct"], 73.417))
    check("70 counties under 1 per sq mi",
          int(fact_county["is_empty_under_1_per_sq_mi"].sum()) == 70)
    check("only 12 states have empty land",
          int((fact_rounds[fact_rounds["round_number"] == 4]["metric_value"] > 0).sum()) == 12)

    failed = [n for n, ok in checks if not ok]
    print(f"\nPipeline checks: {len(checks) - len(failed)}/{len(checks)} passed")
    if failed:
        raise SystemExit(f"PIPELINE CHECKS FAILED: {failed}")


def main():
    ensure_raw()
    stg_pop, stg_land, _ = build_staging()
    print(f"staging: {len(stg_pop)} population rows, {len(stg_land)} land rows")
    tables = build_modeled(stg_pop, stg_land)
    run_checks(stg_pop, stg_land, tables)
    print("Dataset package built: data/staging and data/modeled are ready "
          "for Power BI and R.")


if __name__ == "__main__":
    sys.exit(main())
