# Which Is the Emptiest State in America?

I asked one simple question. Which is the emptiest state in America?

Then I found the trap. Empty can mean four different things, and the winner changes with the definition. So I ran it as a contest, four rounds, three different winners, all with real Census data.

**Story site:** https://jwavalosq.github.io/emptiest-state/

## The verdict in 30 seconds

- **Round 1, raw density:** Alaska wins. 1.30 people per square mile of land. Wyoming is second at 6.05.
- **Round 2, lived density:** Wyoming wins. 12.9 people per square mile where its people actually live. Alaska falls to fourth at 69.8, because 39.1 percent of Alaskans live in Anchorage Municipality.
- **Round 3, concentration:** Nevada wins. Just 13.1 percent of its land holds 90.7 percent of its people, in only 3 counties. Wyoming collapses to rank 46 here, because its people are spread out, not concentrated.
- **Round 4, empty land:** Alaska wins in a landslide. 85.9 percent of its land, about 490,869 square miles, sits in county equivalents under 1 person per square mile. Nevada is second at 24.8 percent.

If I must hand one state the trophy, I hand it to Alaska. It wins two of four rounds. But the emptiest daily life is Wyoming, and the emptiest map with a big city attached is Nevada. The question was never really which state is emptiest. The question was what empty means.

For scale, the other extreme is New Jersey at about 1,292 people per square mile, roughly 997 times denser than Alaska. The District of Columbia, about 11,489 per square mile, appears only as a labeled contrast. It is not a state, so it is never ranked.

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

- `notebooks/` five notebooks, one chapter each, executed end to end with zero errors.
- `scripts/build_project.py` rebuilds processed data, results tables, and all 8 charts from the raw files.
- `scripts/verify_headlines.py` checks every headline number against the processed data.
- `scripts/run_all.sh` runs the full rebuild and verification.
- `data/raw/` the three Census source files, exactly as downloaded.
- `data/processed/` county table and state metrics table.
- `results/` one ranking table per round, the candidate scoreboard, and county tables for Alaska, Nevada, and Wyoming.
- `charts/` and `docs/charts/` the 8 charts. `docs/index.html` is the story site.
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
