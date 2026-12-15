from masker import (
    mask_emails,
    mask_phones,
    mask_pan,
    mask_aadhaar,
    mask_credit_cards,
)


def mask_csv(df, mask_names=False):
    masked_df = df.copy()

    counts = {
        "emails": 0,
        "phones": 0,
        "pan": 0,
        "aadhaar": 0,
        "credit_cards": 0,
        "names": 0,
    }

    maskers = [
        ("credit_cards", mask_credit_cards),
        ("emails", mask_emails),
        ("pan", mask_pan),
        ("aadhaar", mask_aadhaar),
        ("phones", mask_phones),
    ]

    def mask_cell(value):
        if not isinstance(value, str):
            return value

        for category, masker in maskers:
            value, count = masker(value)
            counts[category] += count

        return value

    name_columns = {
        "name",
        "customer name",
        "customer_name",
        "full name",
        "full_name",
        "first name",
        "last name",
        "employee name",
    }

    for column in masked_df.columns:
        normalized = str(column).strip().lower()

        if mask_names and normalized in name_columns:
            valid_names = (
                masked_df[column].notna()
                & masked_df[column].astype(str).str.strip().ne("")
            )

            counts["names"] += int(valid_names.sum())
            masked_df.loc[valid_names, column] = "<NAME>"

        else:
            masked_df[column] = masked_df[column].map(mask_cell)

    return masked_df, counts