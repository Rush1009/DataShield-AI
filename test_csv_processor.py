import pandas as pd

from csv_processor import mask_csv


def test_masks_csv_emails():
    df = pd.DataFrame({
        "Name": ["John Smith", "Alice Johnson"],
        "Email": ["john@example.com", "alice@example.com"]
    })

    masked_df, counts = mask_csv(df)

    assert masked_df["Email"].tolist() == ["<EMAIL>", "<EMAIL>"]
    assert counts["emails"] == 2


def test_preserves_csv_structure():
    df = pd.DataFrame({
        "ID": ["001", "002"],
        "Department": ["Engineering", "Finance"]
    })

    masked_df, counts = mask_csv(df)

    assert masked_df.shape == df.shape
    assert masked_df.columns.tolist() == df.columns.tolist()
    assert masked_df.equals(df)

def test_masks_csv_names():
    df = pd.DataFrame({
        "Name": ["John Smith", "Alice Johnson"],
        "Department": ["Engineering", "Finance"]
    })

    masked_df, counts = mask_csv(df, mask_names=True)

    assert masked_df["Name"].tolist() == ["<NAME>", "<NAME>"]
    assert counts["names"] == 2
    assert masked_df["Department"].equals(df["Department"])


def test_preserves_empty_names():
    df = pd.DataFrame({
        "Name": ["John Smith", "", "Alice Johnson"]
    })

    masked_df, counts = mask_csv(df, mask_names=True)

    assert masked_df["Name"].tolist() == ["<NAME>", "", "<NAME>"]
    assert counts["names"] == 2