# Checks: the true numbers

Every tool that touches this project must reproduce these numbers exactly:
Python story site, Power BI dashboard, R Markdown report. If a tool shows a
different number, the tool is wrong. Fix the measure or the filter. Never
edit this file to match a wrong result.

Source: Census Vintage 2024 county population estimates, July 1, 2024, and
2024 Gazetteer land area. Full detail in PROVENANCE.md. Values below are
read from the verified build and asserted by pipeline/build_dataset.py
(17 checks) and scripts/verify_headlines.py (24 checks).

## Scope checks

- County equivalents: 3,144
- States in contest: 50. District of Columbia is a labeled contrast only,
  never ranked, raw density 11,488.565 people per sq mi.
- Puerto Rico excluded: not a state, not in the county estimates file.
- Counties under 1 person per sq mi: 70
- States with any empty land: 12 of 50

## Round winners

- Round 1, raw density: **Alaska**, 1.296 people per sq mi. Wyoming second, 6.052.
- Round 2, lived density: **Wyoming**, 12.932 people per sq mi. Montana second, 30.714. Alaska fourth, 69.804. Nevada 244.662.
- Round 3, concentration: **Nevada**, 13.064 percent of land holds 90.722 percent of people, in 3 counties (Carson City, Clark, Washoe). Utah second, 19.163. Alaska third, 20.815. Wyoming 72.374, rank 46.
- Round 4, empty land: **Alaska**, 85.930 percent of land, 490,869 sq mi, 17 of 30 county equivalents. Nevada second, 24.829. Montana third, 18.574.

## Contrast and county checks

- Densest state: New Jersey, 1,291.762 people per sq mi, about 997 times Alaska.
- Emptiest county equivalent: Yukon-Koyukuk Census Area, Alaska, 5,099 people, 145,769 sq mi, 0.035 people per sq mi.
- Anchorage Municipality holds 39.128 percent of Alaska population.
- Clark County holds 73.417 percent of Nevada population.
- Alaska land 571,242 sq mi, more than Texas plus California plus Montana combined, 562,668 sq mi.
- Nevada raw density rank: 9 of 50.

## Rounding rule for display

KPI cards may show one decimal (1.3, 12.9, 13.1 percent, 85.9 percent).
Tables and measure tests must match the three-decimal values above.
