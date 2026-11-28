# SWYNEX — Data Cleaning & Preparation (Task 1)

## Project objective
Clean a public Titanic passenger dataset and prepare it for analysis.

## Dataset
- Name: Titanic passenger dataset
- Source: https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv
- Original size: 891 rows × 12 columns
- The raw file is downloaded by the script; it is not modified.
- Dataset source repository: https://github.com/datasciencedojo/datasets

## How to run (Google Colab — easiest)
1. Open https://colab.research.google.com/
2. Choose **New notebook**.
3. Upload `src/clean_data.py` from this project, or paste its code into a cell.
4. Run: `!pip -q install pandas`
5. Run: `!python clean_data.py` (if uploaded to the Colab root; otherwise use the correct path).
6. Download `outputs/titanic_cleaned.csv` and `outputs/data_quality_report.txt`.
   The script downloads the original public CSV automatically.

## Cleaning process
1. Load and inspect the public CSV.
2. Standardize column names (lowercase, underscores).
3. Trim whitespace and standardize text fields (`sex`, `embarked`).
4. Check exact duplicate rows and duplicate passenger IDs; remove duplicates if found.
5. Convert numeric fields to numeric types and validate binary/category values.
6. Handle missing values:
   - `age`: fill with median age.
   - `embarked`: fill with most frequent value (mode).
   - `cabin`: create `has_cabin` indicator, then remove the very sparse original cabin field.
   - `fare`: fill with median if any values are missing.
7. Keep plausible fare/age outliers; flag them rather than deleting legitimate passengers.
8. Export the cleaned CSV and a text quality report.

## Important notes
- The pipeline is reproducible and preserves passenger records unless they are verified duplicates.
- Missing `age` is imputed with the overall median. For a production project, a group-wise median could be evaluated.
- `has_cabin` preserves whether a cabin was recorded before dropping the sparse `cabin` column.
- Outliers are flagged using the IQR rule; they are not automatically deleted because extreme fares may be genuine.

## Deliverables
- `src/clean_data.py` — reusable cleaning script.
- `outputs/titanic_cleaned.csv` — generated after running the script.
- `outputs/data_quality_report.txt` — generated audit report.
- `README.md` — project explanation and run instructions.

## Tools
Python, pandas.

## Author
Vicky Dhankhar
