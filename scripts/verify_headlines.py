"""Assert every headline number quoted in the README, story site, and scripts."""
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = pd.read_csv(os.path.join(ROOT, "data", "processed", "state_metrics_2024.csv"))
c = pd.read_csv(os.path.join(ROOT, "data", "processed", "counties_2024.csv"))
s = m[m["in_contest_50_states"]]
checks = []

def check(name, condition):
    checks.append((name, bool(condition)))
    print(("PASS" if condition else "FAIL"), name)

def row(state):
    return s[s["state"] == state].iloc[0]

def close(a, b, tol=0.01):
    return abs(a - b) <= tol

check("50 states in contest", len(s) == 50)
check("3144 county equivalents", len(c) == 3144)
check("Round 1 winner Alaska 1.296", s.nsmallest(1, "raw_density").iloc[0]["state"] == "Alaska"
      and close(row("Alaska")["raw_density"], 1.296, 0.001))
check("Wyoming raw 6.052 second", close(row("Wyoming")["raw_density"], 6.052, 0.001)
      and row("Wyoming")["rank_raw"] == 2)
check("New Jersey densest 1291.762", s.nlargest(1, "raw_density").iloc[0]["state"] == "New Jersey"
      and close(row("New Jersey")["raw_density"], 1291.762, 0.01))
dc = m[m["state"] == "District of Columbia"].iloc[0]
check("DC contrast 11488.565 unranked", close(dc["raw_density"], 11488.565, 0.01)
      and pd.isna(dc["rank_raw"]) and not dc["in_contest_50_states"])
check("Round 2 winner Wyoming 12.932", s.nsmallest(1, "lived_density_weighted").iloc[0]["state"] == "Wyoming"
      and close(row("Wyoming")["lived_density_weighted"], 12.932, 0.001))
check("Montana lived 30.714 second", close(row("Montana")["lived_density_weighted"], 30.714, 0.001)
      and row("Montana")["rank_lived"] == 2)
check("Alaska lived 69.804 rank 4", close(row("Alaska")["lived_density_weighted"], 69.804, 0.001)
      and row("Alaska")["rank_lived"] == 4)
check("Nevada lived 244.662", close(row("Nevada")["lived_density_weighted"], 244.662, 0.001))
check("Anchorage share 39.128", close(row("Alaska")["largest_county_pop_share_pct"], 39.128, 0.001))
check("Clark share 73.417", close(row("Nevada")["largest_county_pop_share_pct"], 73.417, 0.001))
check("Round 3 winner Nevada 13.064 in 3 counties",
      s.nsmallest(1, "land_share_for_90pct_pct").iloc[0]["state"] == "Nevada"
      and close(row("Nevada")["land_share_for_90pct_pct"], 13.064, 0.001)
      and row("Nevada")["counties_for_90pct"] == 3
      and close(row("Nevada")["pop_share_in_those_counties_pct"], 90.722, 0.001))
check("Utah concentration 19.163 second", close(row("Utah")["land_share_for_90pct_pct"], 19.163, 0.001)
      and row("Utah")["rank_concentration"] == 2)
check("Alaska concentration 20.815 third", close(row("Alaska")["land_share_for_90pct_pct"], 20.815, 0.001)
      and row("Alaska")["rank_concentration"] == 3)
check("Wyoming concentration 72.374 rank 46", close(row("Wyoming")["land_share_for_90pct_pct"], 72.374, 0.001)
      and row("Wyoming")["rank_concentration"] == 46)
check("Round 4 winner Alaska 85.930", s.nlargest(1, "empty_land_share_pct").iloc[0]["state"] == "Alaska"
      and close(row("Alaska")["empty_land_share_pct"], 85.930, 0.001)
      and close(row("Alaska")["empty_land_sq_mi"], 490869.337, 0.01)
      and row("Alaska")["empty_counties"] == 17)
check("Nevada empty 24.829 second", close(row("Nevada")["empty_land_share_pct"], 24.829, 0.001)
      and row("Nevada")["rank_empty"] == 2)
check("Montana empty 18.574 third", close(row("Montana")["empty_land_share_pct"], 18.574, 0.001)
      and row("Montana")["rank_empty"] == 3)
check("Only 12 states have empty land", int((s["empty_land_share_pct"] > 0).sum()) == 12)
check("70 counties under 1 per sq mi", int((c["density_per_sq_mi"] < 1).sum()) == 70)
yk = c.nsmallest(1, "density_per_sq_mi").iloc[0]
check("Emptiest county Yukon-Koyukuk 0.035", yk["county"] == "Yukon-Koyukuk Census Area"
      and close(yk["density_per_sq_mi"], 0.035, 0.001) and yk["population_2024"] == 5099)
tx_ca_mt = s[s["state"].isin(["Texas", "California", "Montana"])]["land_sq_mi"].sum()
check("Alaska land beats TX+CA+MT", row("Alaska")["land_sq_mi"] > tx_ca_mt
      and close(row("Alaska")["land_sq_mi"], 571241.633, 0.01))
check("Nevada raw rank 9", row("Nevada")["rank_raw"] == 9)

failed = [n for n, ok in checks if not ok]
print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed")
if failed:
    raise SystemExit(f"FAILED: {failed}")
