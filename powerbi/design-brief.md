# Design brief: five pages, one per round plus verdict

Data: the five modeled CSVs in `../data/modeled/`. Relationships are in
`../data-dictionary.md`. Expected values below come from `../checks.md`.
KPI cards show one decimal. Measure tests must match three decimals.

## Page 1: Round 1, raw density. Alaska wins
- KPI cards: Winner Alaska 1.3 people per sq mi. Second Wyoming 6.1. Densest New Jersey 1,291.8. Counties in data 3,144.
- Bar chart: 10 emptiest states by raw density, ascending, Alaska highlighted cyan.
- Image: charts/09_map_round1_raw_density.png with caption stating log scale and Alaska inset scaled down.
- Slicer: candidate states only toggle (is_candidate).
- Exact test values: Alaska 1.296, Wyoming 6.052, New Jersey 1,291.762.

## Page 2: Round 2, lived density. Wyoming wins
- KPI cards: Winner Wyoming 12.9. Second Montana 30.7. Alaska falls to rank 4 at 69.8. Anchorage share of Alaska 39.1 percent.
- Bar chart: 10 emptiest states by lived density. Callout text: Alaska drops because 39.128 percent of Alaskans live in Anchorage Municipality.
- Image: charts/10_map_round2_lived_density.png, plus charts/16_map_wyoming_counties.png small.
- Exact test values: Wyoming 12.932, Montana 30.714, Alaska 69.804, Nevada 244.662.

## Page 3: Round 3, concentration. Nevada wins
- KPI cards: Winner Nevada 13.1 percent of land. People in those counties 90.7 percent. Counties needed 3. Wyoming rank 46 at 72.4 percent.
- Bar chart: 10 most concentrated states, ascending land share.
- Image: charts/15_map_nevada_counties.png, three teal counties against pale empty land. Caption names Carson City, Clark, and Washoe.
- Exact test values: Nevada 13.064, support count 3, support value 90.722. Utah 19.163. Alaska 20.815.

## Page 4: Round 4, empty land. Alaska wins
- KPI cards: Winner Alaska 85.9 percent empty land. Empty sq mi 490,869. Empty counties in Alaska 17. States with any empty land 12 of 50.
- Bar chart: the 12 states with empty land, descending share. Gray note for the 38 states at zero.
- Image: charts/14_map_alaska_counties.png with Yukon-Koyukuk caption: 5,099 people, 0.035 per sq mi.
- Exact test values: Alaska 85.930, Nevada 24.829, Montana 18.574. Counties under 1 per sq mi nationally: 70.

## Page 5: Verdict, three honest answers
- KPI cards: Rounds won by Alaska 2 of 4. Winners Alaska, Wyoming, Nevada, Alaska. Candidates 7. County equivalents 3,144.
- Table: winner per round with metric value and unit, from fact_state_rounds filtered is_winner = true.
- Image: charts/17_map_three_winners.png.
- Closing text, exact meaning, your words may match: "The question was never which state is emptiest. It was what empty means."
- Caveats box: estimates not headcount, county geography coarse, land only water excluded, Alaska inset display only.

## Measures to build, with expected results

- County Count = COUNTROWS(fact_county_population). Expected 3,144.
- Round Metric = AVERAGE(fact_state_rounds[metric_value]) used only with round and state filters. Test Alaska round 1 = 1.296.
- Winner Name per round from fact_state_rounds where is_winner is true. Expected Alaska, Wyoming, Nevada, Alaska.
- Empty County Count = COUNTROWS(FILTER(fact_county_population, fact_county_population[is_empty_under_1_per_sq_mi] = TRUE())). Expected 70.
- Largest County Share from dim_state[largest_county_pop_share_pct]. Test Alaska 39.128, Nevada 73.417.

Never average metric_value across rounds. Units differ by round. Every
visual filters to exactly one round_number.
