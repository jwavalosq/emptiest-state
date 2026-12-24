# Which Is the Emptiest State in America?

I asked one simple question. Which is the emptiest state in America?

Then I found the trap. Empty can mean four different things, and the winner changes with the definition. So I ran it as a contest, four rounds, three different winners, all with real Census data.

**Story site:** https://jwavalosq.github.io/emptiest-state/

![Where America actually lives, every county by density](charts/13_map_county_density_national.png)

*Every county equivalent by people per square mile, log scale. Pale is empty, navy is packed. Alaska and Hawaii are insets, Alaska scaled down. More maps below and on the story site.*

## The verdict in 30 seconds

- **Round 1, raw density:** Alaska wins. 1.30 people per square mile of land. Wyoming is second at 6.05.
- **Round 2, lived density:** Wyoming wins. 12.9 people per square mile where its people actually live. Alaska falls to fourth at 69.8, because 39.1 percent of Alaskans live in Anchorage Municipality.
- **Round 3, concentration:** Nevada wins. Just 13.1 percent of its land holds 90.7 percent of its people, in only 3 counties. Wyoming collapses to rank 46 here, because its people are spread out, not concentrated.
- **Round 4, empty land:** Alaska wins in a landslide. 85.9 percent of its land, about 490,869 square miles, sits in county equivalents under 1 person per square mile. Nevada is second at 24.8 percent.

If I must hand one state the trophy, I hand it to Alaska. It wins two of four rounds. But the emptiest daily life is Wyoming, and the emptiest map with a big city attached is Nevada. The question was never really which state is emptiest. The question was what empty means.

For scale, the other extreme is New Jersey at about 1,292 people per square mile, roughly 997 times denser than Alaska. The District of Columbia, about 11,489 per square mile, appears only as a labeled contrast. It is not a state, so it is never ranked.

## The contest on maps

One map per round, all 50 states, winner labeled. Density maps use a log scale, stated on each legend, because Alaska at 1.30 and New Jersey at about 1,292 cannot share a plain scale honestly. Alaska and Hawaii are insets on national maps, Alaska scaled down, and each map says so.

![Round 1 map, raw density](charts/09_map_round1_raw_density.png)

![Round 2 map, lived density](charts/10_map_round2_lived_density.png)

![Round 3 map, concentration](charts/11_map_round3_concentration.png)

![Round 4 map, empty land share](charts/12_map_round4_empty_land.png)

Close-ups tell the drama: [Alaska counties](charts/14_map_alaska_counties.png) with Yukon-Koyukuk outlined, [Nevada counties](charts/15_map_nevada_counties.png) with the three teal counties holding 90.7 percent of its people, [Wyoming counties](charts/16_map_wyoming_counties.png) with no big city spike, and the [three winners map](charts/17_map_three_winners.png).

## How each round works

1. **Raw density.** State population divided by land area. Water excluded.
2. **Lived density.** Population-weighted county density. Pick a random resident, look at their county density, average over all residents.
3. **Concentration.** Sort counties from densest to emptiest, add whole counties until they hold 90 percent of the people, then report what share of the state's land that took. Smaller share means more land left over for almost nobody.
4. **Empty land.** Share of state land in counties under 1 person per square mile. That threshold is my stated line for truly empty land.

## Data

- U.S. Census Bureau, Vintage 2024 county population estimates, July 1, 2024 (`POPESTIMATE2024`). These are estimates, not a headcount.
- U.S. Census Bureau, 2024 Gazetteer county and state files, land area in square miles.
- Scope: the 50 states, 3,144 county equivalents. Puerto Rico is excluded because the county estimates file does not cover it and it is not a state.
- Full sources, URLs, and access date in [PROVENANCE.md](PROVENANCE.md). Build detail in [BUILD_REPORT.md](BUILD_REPORT.md).

## What is in this repo

- `notebooks/` six notebooks, one chapter each including the maps chapter, executed end to end with zero errors.
- `scripts/build_project.py` rebuilds processed data, results tables, and all 8 charts from the raw files. `scripts/build_maps.py` rebuilds the 9 maps and 7 candidate silhouettes, downloading the Census boundary files into `data/raw/geo/` on first run.
- `scripts/verify_headlines.py` checks every headline number against the processed data.
- `scripts/run_all.sh` runs the full rebuild and verification.
- `data/raw/` the three Census source files, exactly as downloaded.
- `data/processed/` county table and state metrics table.
- `results/` one ranking table per round, the candidate scoreboard, and county tables for Alaska, Nevada, and Wyoming.
- `charts/` and `docs/charts/` the 8 charts and 9 maps. `docs/maps/` holds the candidate silhouettes. `docs/index.html` is the story site.
- `script-es.md` and `script-en.md` narration scripts for a video version, Spanish and English, using only the verified numbers from this build. `thumbnail-concept.md` describes the thumbnail idea.

## Run it yourself

```bash
pip install -r requirements.txt
bash scripts/run_all.sh
```

## Honest limits

- County equivalents are big buckets, especially in Alaska, where Yukon-Koyukuk Census Area alone covers 145,769 square miles. Lived density is honest at county level, not street level. Finer geography would move the numbers.
- Round 3 adds whole counties, so the winning share can hold slightly more than 90 percent of people. Nevada holds 90.7 percent. The method is stated so anyone can redo it.
- Population figures are July 1, 2024 estimates from Vintage 2024. A newer vintage will shift small numbers. The round winners have wide margins, except that Alaska and Nevada are close in Round 3 land share, 20.8 percent against 13.1 percent, which is still a clear gap.
- Land area excludes water. Including water would flatter states with big lakes and coastlines, so I did not.
- Maps: Alaska is scaled down in national insets, density colors are log scale, and boundaries are generalized Census cartographic files made for display. Each map states its scale and source on the image.
