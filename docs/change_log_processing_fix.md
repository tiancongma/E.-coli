# Processing Fix Change Log

## Changed scripts

- `src/Extract_wf_varables.py`

## Canonical script decision

- Kept `src/Extract_wf_varables.py` as the canonical processing script.
- Confirmed the duplicate copy in `CA_Weater_Gaige-selected/Extract_wf_varables.py` was an older version and did not contain newer fixes that needed to be merged back.
- Final script location remains `src/`.

## What was broken

- The script referenced `ozene_file`, which caused an immediate `NameError`.
- Input files were referenced by bare filenames, so the workflow depended on the current working directory.
- The local environment did not yet have `pandas` installed, so the script could not run in `.venv` until dependencies were installed.
- ZIP/date parsing was brittle for real CSV data because it did not normalize ZIP formatting or guard against invalid rows.
- The script assumed the output directory already existed.

## What changed

- Fixed the `ozene_file` typo to use the intended ozone input path.
- Resolved input/output paths relative to the repository so the script can be run from anywhere.
- Added small validation and normalization for required columns, ZIP codes, and dates.
- Dropped rows with missing ZIP/date values before filtering.
- Ensured the output directory is created before saving.
- Kept the existing processing flow: load ozone, load PM10, filter, merge, validate, save, and print a preview/statistics summary.
- Deleted the accidental top-level folder `CA_Weater_Gaige-selected/`, which contained copied raw CSVs and an outdated duplicate script.

## Why the change was necessary

- These fixes remove immediate runtime failures and make the script work reliably against the current files in `data/raw/`.

## Output naming

- The output filename was preserved as `LaJolla_air_quality_2010_2013_2016_2019.csv`.
- The file is now written deterministically under `data/results/` to avoid working-directory-dependent behavior.

## Remaining risks and assumptions

- The workflow still assumes the target ZIP code is `92121` and the target years remain `[2010, 2013, 2016, 2019]`.
- If the raw CSV schema changes, the required columns must still be present: `zip`, `date`, and the pollutant-specific value/wildfire columns.
- Running the script still requires installing the local Python dependencies in `.venv`.
