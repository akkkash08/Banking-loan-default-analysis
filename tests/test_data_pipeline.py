import csv
import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data_pipeline import clean_data, evaluate_model


def test_cleaned_data_shape_and_columns():
    df = clean_data()
    assert df.shape == (2500, 15)
    assert df["default_status"].isin([0, 1]).all()
    assert not df.isna().any().any()


def test_no_duplicate_customer_or_row():
    df = clean_data()
    assert not df["customer_id"].duplicated().any()
    assert not df.duplicated().any()


def test_invalid_credit_scores_are_treated_as_missing(tmp_path):
    source = PROJECT_ROOT / "banking_loan_default_analysis_data.csv"
    with source.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    rows[0]["credit_score"] = "100"

    test_path = tmp_path / "raw.csv"
    pd.DataFrame(rows).to_csv(test_path, index=False)

    df = clean_data(test_path)
    assert df.loc[0, "credit_score"] >= 300


def test_holdout_evaluation_has_positive_auc():
    metrics = evaluate_model(clean_data())
    assert metrics["test_rows"] == 625
    assert 0.5 < metrics["roc_auc"] < 1.0
