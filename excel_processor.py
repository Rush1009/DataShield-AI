from io import BytesIO

import pandas as pd

from csv_processor import mask_csv


def mask_excel(file, mask_names=False):
    sheets = pd.read_excel(
        file,
        sheet_name=None,
        dtype=str,
        keep_default_na=False,
        engine="openpyxl"
    )

    total_counts = {
        "emails": 0,
        "phones": 0,
        "pan": 0,
        "aadhaar": 0,
        "credit_cards": 0,
        "names": 0,
    }

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:

        for sheet_name, df in sheets.items():

            masked_df, counts = mask_csv(
                df,
                mask_names=mask_names
            )

            for category, count in counts.items():
                total_counts[category] += count

            masked_df.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False
            )

    output.seek(0)

    return output, total_counts