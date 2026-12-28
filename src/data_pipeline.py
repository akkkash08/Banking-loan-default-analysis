"""Clean the loan dataset and evaluate a baseline default model."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA = PROJECT_ROOT / "banking_loan_default_analysis_data.csv"
PROCESSED_DATA = PROJECT_ROOT / "loan_cleaned.csv"
REPORT_PATH = PROJECT_ROOT / "model_report.json"

REQUIRED_COLUMNS = {
    "customer_id",
    "age",
    "employment_type",
    "annual_income",
    "loan_amount",
    "loan_tenure",
    "credit_score",
    "existing_loans",
    "debt_to_income_ratio",
    "missed_payments",
    "loan_purpose",
    "default_status",
}


def clean_data(raw_path: Path = RAW_DATA) -> pd.DataFrame:
    """Load raw data and apply the project's documented transformations."""
    df = pd.read_csv(raw_path)
    missing_columns = REQUIRED_COLUMNS.difference(df.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()

    df["employment_type"] = df["employment_type"].fillna("Unknown")
    df["annual_income"] = df["annual_income"].fillna(
        df.groupby("employment_type", dropna=False)["annual_income"].transform("median")
    )
    df["credit_score"] = df["credit_score"].mask(df["credit_score"] < 300)
    df["credit_score"] = df["credit_score"].fillna(df["credit_score"].median())
    df["debt_to_income_ratio"] = df["debt_to_income_ratio"].fillna(
        df["debt_to_income_ratio"].median()
    )

    if df["customer_id"].duplicated().any():
        raise ValueError("customer_id contains duplicate values")
    if df.duplicated().any():
        raise ValueError("Data contains duplicate rows")

    df["loan_to_income_ratio"] = df["loan_amount"] / df["annual_income"].replace(0, np.nan)
    df["credit_score_band"] = pd.cut(
        df["credit_score"],
        bins=[300, 680, 730, 770, 790, 900],
        labels=["Poor", "Average", "Good", "Very Good", "Excellent"],
    )
    df["age_group"] = pd.cut(
        df["age"],
        bins=[20, 30, 40, 50, 60, 70],
        labels=["21-30", "31-40", "41-50", "51-60", "61-70"],
    )

    if df["default_status"].dtype == object:
        df["default_status"] = df["default_status"].str.strip().str.lower().map(
            {"yes": 1, "no": 0}
        )
    if df["default_status"].isna().any():
        raise ValueError("default_status contains values other than Yes/No")

    if df.isna().any().any():
        remaining = df.columns[df.isna().any()].tolist()
        raise ValueError(f"Unexpected missing values remain: {remaining}")

    return df


def evaluate_model(df: pd.DataFrame) -> dict:
    """Fit a baseline model on a stratified holdout and return metrics."""
    target = "default_status"
    features = [
        "age",
        "employment_type",
        "annual_income",
        "loan_amount",
        "loan_tenure",
        "credit_score",
        "existing_loans",
        "debt_to_income_ratio",
        "missed_payments",
        "loan_purpose",
        "loan_to_income_ratio",
        "credit_score_band",
        "age_group",
    ]

    train_x, test_x, train_y, test_y = train_test_split(
        df[features],
        df[target],
        test_size=0.25,
        random_state=42,
        stratify=df[target],
    )

    categorical = [
        "employment_type",
        "loan_purpose",
        "credit_score_band",
        "age_group",
    ]
    numerical = [column for column in features if column not in categorical]

    preprocessor = ColumnTransformer(
        [
            ("numeric", StandardScaler(), numerical),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical),
        ]
    )
    model = Pipeline(
        [
            ("preprocessor", preprocessor),
            (
                "classifier",
                LogisticRegression(max_iter=1000, class_weight="balanced"),
            ),
        ]
    )
    model.fit(train_x, train_y)

    probabilities = model.predict_proba(test_x)[:, 1]
    predictions = model.predict(test_x)
    report = classification_report(test_y, predictions, output_dict=True)

    return {
        "test_rows": len(test_x),
        "roc_auc": float(roc_auc_score(test_y, probabilities)),
        "classification_report": report,
    }


def main() -> None:
    cleaned = clean_data()
    cleaned.to_csv(PROCESSED_DATA, index=False)

    metrics = evaluate_model(cleaned)
    REPORT_PATH.write_text(json.dumps(metrics, indent=2) + "\n")

    print(f"Wrote {PROCESSED_DATA.relative_to(PROJECT_ROOT)}")
    print(f"Wrote {REPORT_PATH.relative_to(PROJECT_ROOT)}")
    print(f"ROC AUC: {metrics['roc_auc']:.3f}")


if __name__ == "__main__":
    main()
