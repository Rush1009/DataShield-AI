def generate_report(original_df, masked_df, counts):
    total_rows, total_columns = original_df.shape

    total_cells = total_rows * total_columns
    total_pii = sum(counts.values())

    changed = (
        original_df.fillna("").astype(str)
        != masked_df.fillna("").astype(str)
    )

    masked_cells = int(changed.sum().sum())

    masking_percentage = (
        round((masked_cells / total_cells) * 100, 2)
        if total_cells > 0
        else 0.0
    )

    column_stats = {
        column: int(changed[column].sum())
        for column in original_df.columns
    }

    report = {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "total_cells": total_cells,
        "total_pii": total_pii,
        "masked_cells": masked_cells,
        "masking_percentage": masking_percentage,
        "pii_breakdown": counts,
        "column_statistics": column_stats,
    }

    return report