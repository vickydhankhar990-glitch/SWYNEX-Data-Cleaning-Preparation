"""
SWYNEX Task 1: Data Cleaning & Preparation
Downloads the public Titanic dataset, cleans it, and writes outputs.
"""
from pathlib import Path
from urllib.request import urlopen
import pandas as pd

URL = "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
DATA_DIR.mkdir(exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)

raw_path = DATA_DIR / "titanic_raw.csv"
if not raw_path.exists():
    print("Downloading public Titanic dataset...")
    with urlopen(URL, timeout=60) as response:
        raw_path.write_bytes(response.read())

df = pd.read_csv(raw_path)
original_rows, original_cols = df.shape
missing_before = df.isna().sum()
exact_duplicates = int(df.duplicated().sum())

# Standardize column names and text values.
df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
for col in ["name", "sex", "ticket", "cabin", "embarked"]:
    if col in df.columns:
        df[col] = df[col].astype("string").str.strip()

# Convert expected numeric columns safely.
numeric_cols = ["passengerid", "survived", "pclass", "age", "sibsp", "parch", "fare"]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Normalize categorical text.
df["sex"] = df["sex"].str.lower()
df["embarked"] = df["embarked"].str.upper()

# Remove verified duplicate records / duplicate IDs (keep first occurrence).
df = df.drop_duplicates()
duplicate_ids = int(df["passengerid"].duplicated().sum())
df = df.drop_duplicates(subset=["passengerid"], keep="first")

# Preserve cabin availability, then remove the highly sparse raw cabin field.
df["has_cabin"] = df["cabin"].notna().astype("int8")
df = df.drop(columns=["cabin"])

# Fill missing numeric/categorical values with robust, transparent rules.
age_median = float(df["age"].median())
fare_median = float(df["fare"].median())
embarked_mode = str(df["embarked"].mode(dropna=True).iloc[0])

age_missing = int(df["age"].isna().sum())
fare_missing = int(df["fare"].isna().sum())
embarked_missing = int(df["embarked"].isna().sum())

df["age"] = df["age"].fillna(age_median)
df["fare"] = df["fare"].fillna(fare_median)
df["embarked"] = df["embarked"].fillna(embarked_mode)

# Validate allowed values; unexpected values become missing then are imputed.
df.loc[~df["sex"].isin(["male", "female"]), "sex"] = pd.NA
sex_mode = str(df["sex"].mode(dropna=True).iloc[0])
df["sex"] = df["sex"].fillna(sex_mode)
df.loc[~df["survived"].isin([0, 1]), "survived"] = pd.NA
df["survived"] = df["survived"].fillna(int(df["survived"].mode().iloc[0])).astype("int8")
df["pclass"] = df["pclass"].astype("Int64")
df["sibsp"] = df["sibsp"].fillna(0).astype("int64")
df["parch"] = df["parch"].fillna(0).astype("int64")

# Useful analysis feature.
df["family_size"] = df["sibsp"] + df["parch"] + 1

# Flag, but do not delete, statistical outliers.
outlier_counts = {}
for col in ["age", "fare"]:
    q1, q3 = df[col].quantile([0.25, 0.75])
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    flag = f"{col}_outlier"
    df[flag] = ((df[col] < lower) | (df[col] > upper)).astype("int8")
    outlier_counts[col] = int(df[flag].sum())

# Final validation.
missing_after = df.isna().sum()
remaining_duplicates = int(df.duplicated().sum())
clean_path = OUT_DIR / "titanic_cleaned.csv"
df.to_csv(clean_path, index=False)

report = [
    "SWYNEX TASK 1 — DATA QUALITY REPORT",
    "=" * 42,
    f"Source: {URL}",
    f"Original shape: {original_rows} rows × {original_cols} columns",
    f"Cleaned shape: {df.shape[0]} rows × {df.shape[1]} columns",
    f"Exact duplicate rows detected before cleaning: {exact_duplicates}",
    f"Duplicate passenger IDs detected after exact-row removal: {duplicate_ids}",
    "",
    "Missing values before cleaning:",
]
report += [f"  {k}: {int(v)}" for k, v in missing_before.items()]
report += [
    "",
    "Missing values handled:",
    f"  age: {age_missing} filled with median ({age_median:.2f})",
    f"  fare: {fare_missing} filled with median ({fare_median:.2f})",
    f"  embarked: {embarked_missing} filled with mode ({embarked_mode})",
    "  cabin: converted to has_cabin indicator and original column dropped",
    "",
    "Outlier flags (IQR method; records retained):",
]
report += [f"  {k}: {v}" for k, v in outlier_counts.items()]
report += [
    "",
    f"Remaining missing cells: {int(missing_after.sum())}",
    f"Remaining exact duplicate rows: {remaining_duplicates}",
    f"Cleaned file: {clean_path.relative_to(ROOT)}",
]
(OUT_DIR / "data_quality_report.txt").write_text("\n".join(report), encoding="utf-8")
print("\n".join(report))
