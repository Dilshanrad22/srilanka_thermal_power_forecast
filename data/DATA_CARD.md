# Data card: Sri Lanka daily electricity generation

File: `processed/daily_generation.csv`

## Source
PUCSL Electricity Dispatch Data Dashboard (https://gendata.pucsl.gov.lk),
daily view, "Export CSV". One export per year is kept unchanged in `raw/`.
Exported on 29 December 2026.

## Records
727 daily rows, 1 January 2025 to 28 December 2026, with no missing or duplicate dates.

## Columns (all energy values in GWh per day)
| Column | Description |
| --- | --- |
| date | Calendar day (GMT+5:30) |
| solar | Solar + rooftop solar + estimated solar |
| mini_hydro | Telemetered + estimated mini hydro |
| biomass | Biomass and waste heat |
| wind | Wind |
| major_hydro | Major hydro |
| coal | Coal |
| thermal_oil | Oil (IPP) + Oil (CEB). Prediction target |
| battery | Battery storage (BESS). Negative means net charging |

## Preprocessing
- "Data N/A" read as missing, then related columns summed.
- The rooftop solar column name changed during 2025; the two columns are combined.
- Battery values that do not exist (all of 2025 and part of 2026) are set to 0.

## Known limitations
- Only about two years of data.
- Rooftop solar and some mini hydro values are estimates made by the publisher.
- The publisher may revise past values.
- No explicit open licence was identified. Cite PUCSL and check its terms before reuse.
