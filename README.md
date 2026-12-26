Power on Germany's wholesale market cost €237 per megawatt hour in November 2026, three times what it cost in April and the most since December 2022. This dataset tracks the price that generators are paid and suppliers pay in 15 European countries, by day, month and year, since 2015.

## What stands out

- **November 2026 was the dearest month since 2022 in every market here.** Prices ran from €212 in southern Norway and €213 in France to €263 in Hungary. On 3 December, power in Germany averaged €558 for the day.
- **August 2022 is still the peak.** Germany averaged €465 that month, France €492 and northern Italy €548.
- **2019 was the closest these markets came to one price.** The yearly average was between €38 and €51 everywhere we have a full year of data. By 2025 it ran from €60 in southern Sweden and €61 in France to €116 in northern Italy.
- **On some days power is worth less than nothing.** On Sunday 2 July 2023 the average for the whole day was minus €89 in the Netherlands and minus €54 in Germany.

## Stories from this data

- [Why is Europe's electricity so expensive again?](https://datahub.io/blog/europe-power-prices): In November 2026 power cost more than in any month since 2022.

## Data

- `data/monthly.csv`: average price each month, by country, for finished months.
- `data/yearly.csv`: average of the daily prices in each year, with the number of days behind it. The current year is a year to date.
- `data/daily.csv`: average price each day.

Prices are in euros per megawatt hour. A megawatt hour is about what a European household uses in three or four months, and €100 per megawatt hour is 10 cents per kilowatt hour.

Each row is a bidding zone, an area where power has one price. Most are whole countries. Denmark is split in two, and Italy, Norway and Sweden are covered only by the zone nearest Germany: northern Italy, southern Norway (NO2) and southern Sweden (SE4). Germany and Luxembourg share a zone, which included Austria until the end of September 2018 and has its own rows (DE-AT-LU).

## Caveats

- This is the day-ahead auction price, not what households pay. Bills add grid charges, taxes and the supplier's costs, and many customers are on fixed prices.
- Several countries start on 5 January 2015, so January 2015 is missing from their monthly figures. Poland starts in November 2019, because SMARD has only scattered days before that. SMARD has no price for 19 December 2026 for Germany, Hungary and the Netherlands.
- The lowest price in the file, minus €134 in Belgium on 8 June 2019, came from a fault that cut Europe's markets off from each other for a day.
- Spain, Finland, Britain and several other countries are not in the source.

## Source and licence

Bundesnetzagentur | SMARD.de, the electricity market platform of Germany's energy regulator, which takes the prices from the European grid operators' association ENTSO-E. SMARD licenses its market data under [Creative Commons Attribution 4.0](https://www.smard.de/en/datennutzung) and asks for the credit "Bundesnetzagentur | SMARD.de". It also says it is reviewing the licensing of wholesale prices, so check that page before relying on the terms. Yearly averages are calculated by DataHub.

## Upkeep

Updated weekly, every Monday, by a GitHub Actions job that runs `python3 scripts/build.py` and a data check before it commits. The figures quoted above are from 23 December 2026.
