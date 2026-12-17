# Reproduction inputs

- `sources.csv` pins the 13 Form EIA-861 annual archive URLs and their SHA-256 digests.
- `epa_benchmarks.csv` records the published Electric Power Annual comparisons. The audit identifies the tables and rounding conventions.
- `us-states.geojson` stores the 50-state map boundaries. It decodes shared arcs and the coordinate transform in the state layer of [Vega Datasets `us-10m.json`](https://github.com/vega/vega-datasets/blob/main/data/us-10m.json), Git blob `ff7a7e679c46f2d1eb85cc92521b990f1a7a5c7a`. The conversion maps each state's FIPS code to its postal abbreviation, filters to the 50 states, and rounds longitude and latitude to five decimal places. [ISC notice](us-states-LICENSE.txt)
