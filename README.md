# COVID-19 vaccination coverage and GDP per capita

Did countries with similar vaccination coverage in December 2021 also reach it at the same time? This exploratory study compares the timing of coverage across countries and relates it to GDP per capita.

[Read the report in Greek](./Stavros_Ketseas_analysis.pdf) · [Inspect the reconstructed metric](./compare.py) · [Portfolio](https://stavrosketseas.com/#works)

## Reproduce the calculation on three fictional countries

Use Python 3.10+ from the root of the repository. No third-party packages or internet connection are required.

```sh
python compare.py sample_vaccines.csv sample_gdp.csv
python -m unittest -v
```

Expected result:

```csv
iso2,gdp_per_capita_2020,normalized_score
AA,9100.0,0.0
BB,3200.0,0.432143
CC,26700.0,1.0
```

Each sample country has a population of 100. Follow one row in the [vaccination file](./sample_vaccines.csv), join it to the [income file](./sample_gdp.csv) using the two-letter identifier, then compare the three normalized results. Changing the set of countries changes the min–max scale.

## How to read the report

| Printed page | Analysis |
| ---: | --- |
| 4–6 | Data sources, population denominators and country-level aggregation |
| 7–10 | Geographic comparisons and exploratory plots |
| 11–12 | Definition of the weighted metric, join and nonlinear fit |
| 13–16 | Scatterplots, concentration of doses, population and interpretation |

For each country, take the fraction of people fully vaccinated on **02, 03, 04, 05, 07, 09, 12** (month numbers, first day of each month in 2021). Multiply these fractions by **5, 4, 3, 2, 1, 1, 1** respectively. Take the natural log of the sum, then scale across countries to [0, 1]. Earlier coverage has more influence than late coverage. The analysis describes an association and cannot establish causation.

## Historical inputs

- [Vaccination table used in the paper](https://raw.githubusercontent.com/RamiKrispin/coronavirus/master/csv/covid19_vaccine.csv) · the original R analysis uses the coronavirus dataset and keeps national rows where `country_region` matches `combined_key`.
- [World Bank indicator NY.GDP.PCAP.KD](https://data.worldbank.org/indicator/NY.GDP.PCAP.KD) · GDP per capita at constant prices for 2020. The sample follows the original `iso2c,date,value` column names.

The [Greek PDF](./Stavros_Ketseas_analysis.pdf) contains the original R code and figures. The source snapshots and standalone R project were not committed. The companion script reconstructs the score and table join. It deliberately flags missing interior dates instead of shifting their weights, pads missing leading values with zero, and follows the report’s exclusion of Burundi. It cannot regenerate the complete historical dataset or fitted curve from the PDF alone.

## Ελληνικά

Η εργασία συγκρίνει την πορεία του εμβολιασμού μέσα στο 2021 με το κατά κεφαλήν ΑΕΠ του 2020. Ο δείκτης δίνει μεγαλύτερη βαρύτητα στους πρώτους μήνες. Τα τρία παραδείγματα είναι τεχνητά και σας επιτρέπουν να ελέγξετε τον υπολογισμό βήμα προς βήμα.
