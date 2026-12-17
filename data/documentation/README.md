# Data layout

- `raw/` is a local cache for the thirteen byte-for-byte annual release archives listed in [the source manifest](../../config/sources.csv).
- `intermediate/` contains locally generated respondent records, including utility, source row and available balancing authority identifiers.
- `processed/state_year.csv` contains the 50-state scaffold, with blanks for unobserved values.
- `data_dictionary.csv` documents every exported panel field and unit.
