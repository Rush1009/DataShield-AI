import pandas as pd

from report_generator import generate_report


def test_generates_masking_report():
    df = pd.DataFrame({
        "ID": ["001", "002"],
        "Email": ["john@example.com", "alice@example.com"]
    })

    masked_df = pd.DataFrame({
        "ID": ["001", "002"],
        "Email": ["<EMAIL>", "<EMAIL>"]
    })

    counts = {"emails": 2}

    report = generate_report(df, masked_df, counts)

    assert report["total_rows"] == 2
    assert report["total_columns"] == 2
    assert report["total_cells"] == 4
    assert report["total_pii"] == 2
    assert report["masked_cells"] == 2
    assert report["masking_percentage"] == 50.0


def test_empty_dataset():
    df = pd.DataFrame()

    report = generate_report(df, df, {})

    assert report["total_rows"] == 0
    assert report["masking_percentage"] == 0.0