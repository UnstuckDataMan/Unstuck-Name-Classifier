import argparse
import pandas as pd
from pathlib import Path
from rapidfuzz import process
from classifier import classify_first_name

def _pick_column(df: pd.DataFrame, name_hint: str | None) -> str:
    if name_hint and name_hint in df.columns:
        return name_hint
    candidates = ["first_name","firstname","first","given","name","first name"]
    best = process.extractOne(
        query=name_hint or "first_name",
        choices=df.columns,
        score_cutoff=70
    )
    if best:
        return best[0]
    for c in candidates:
        for col in df.columns:
            if c.lower().replace(" ", "") == str(col).lower().replace(" ", ""):
                return col
    return df.columns[0]

def run(input_path: str, output_path: str | None, column: str | None, new_col: str):
    ext = Path(input_path).suffix.lower()
    if ext in {".xls",".xlsx"}:
        df = pd.read_excel(input_path)
    else:
        df = pd.read_csv(input_path)

    df["_row_order"] = range(len(df))

    target = _pick_column(df, column)
    df[new_col] = [classify_first_name(v) for v in df[target]]

    ov_path = Path("overrides.csv")
    if ov_path.exists():
        o = pd.read_csv(ov_path)
        if {"name", new_col}.issubset(o.columns):
            key = df[target].astype(str).str.split().str[0] \                    .str.replace(r"[^A-Za-z\-]", "", regex=True) \                    .str.lower()
            df["_ov_key"] = key

            o2 = o.copy()
            o2["_ov_key"] = o2["name"].astype(str).str.lower()
            ov_map = dict(zip(o2["_ov_key"], o2[new_col]))
            df["_ov_val"] = df["_ov_key"].map(ov_map)
            df[new_col] = df["_ov_val"].fillna(df[new_col])

            df.drop(columns=["_ov_key", "_ov_val"], inplace=True)

    df.sort_values("_row_order", kind="stable", inplace=True)
    df.drop(columns=["_row_order"], inplace=True)

    if not output_path:
        output_path = str(Path(input_path).with_name(Path(input_path).stem + "_classified" + ext))
    if output_path.lower().endswith((".xls",".xlsx")):
        df.to_excel(output_path, index=False)
    else:
        df.to_csv(output_path, index=False)

    print(f"✅ Wrote: {output_path}\nAdded column: {new_col} (values: m/f/unknown)")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Classify first names by gender (m/f/unknown).")
    p.add_argument("input", help="Path to CSV or Excel file")
    p.add_argument("-o", "--output", help="Output path (CSV or Excel). Defaults to *_classified")
    p.add_argument("-c", "--column", help="Name of the column that contains first names")
    p.add_argument("--new-col", default="gender_mf", help="Name of the output column (default: gender_mf)")
    args = p.parse_args()
    run(args.input, args.output, args.column, args.new_col)
