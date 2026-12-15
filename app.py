import json
from time import perf_counter
from report_generator import generate_report
from excel_processor import mask_excel
from zipfile import BadZipFile
from urllib.request import urlopen

import pandas as pd
import streamlit as st

from csv_processor import mask_csv
from json_processor import mask_json_bytes
from masker import (
    mask_emails,
    mask_phones,
    mask_pan,
    mask_aadhaar,
    mask_credit_cards,
)
from name_masker import mask_names
from pdf_processor import extract_pdf_text


SAMPLE_URL = "https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst"


def show_csv_report(report):
    st.subheader("CSV profile")
    a, b, c = st.columns(3)
    a.metric("Rows", report["total_rows"])
    b.metric("Columns", report["total_columns"])
    c.metric("Total cells", report["total_cells"])
    a.metric("Changed cells", report["masked_cells"])
    b.metric("Cells changed", f'{report["masking_percentage"]:.2f}%')
    c.metric("Masking time", f'{report["masking_ms"]:.2f} ms')
    st.caption("A cell can contain multiple replacements. This percentage measures changed cells.")
    st.subheader("Changed cells by column")
    chart = pd.DataFrame({
        "Column": list(report["column_statistics"]),
        "Changed cells": list(report["column_statistics"].values()),
    })
    st.bar_chart(chart, x="Column", y="Changed cells")
    st.caption("The report includes column headers. Review them before sharing.")
    st.download_button(
        "Download JSON report",
        json.dumps(report, indent=2, ensure_ascii=False).encode("utf-8"),
        "masked_report.json",
        mime="application/json",
    )


def show_summary(counts):
    st.subheader("Masking Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Emails", counts["emails"])
    col2.metric("Phones", counts["phones"])
    col3.metric("PAN", counts["pan"])

    col4, col5, col6 = st.columns(3)

    col4.metric("Aadhaar", counts["aadhaar"])
    col5.metric("Credit Cards", counts["credit_cards"])
    col6.metric("Names", counts["names"])

    st.metric(
        "Total PII Masked",
        sum(counts.values())
    )


st.title("DataShield AI")

st.write(
    "Mask sensitive information in TXT, PDF, CSV, Excel and JSON files."
)

source = st.radio(
    "Document",
    ["Public sample (PEP 8)", "Upload a document"]
)

text = None


# Document upload
if source == "Upload a document":

    uploaded = st.file_uploader(
        "Choose a TXT, PDF, CSV, Excel or JSON file",
        type=["txt", "pdf", "csv", "xlsx", "json"]
    )

    if uploaded:

        if uploaded.name.lower().endswith(".json"):
            names_on = st.checkbox("Also mask recognized name fields", value=True)
            st.caption("Review keys and free-text names before sharing. JSON keys stay unchanged.")
            try:
                data, counts = mask_json_bytes(uploaded.getvalue(), mask_names=names_on)
            except RecursionError:
                st.error("This JSON file is nested too deeply to process.")
                st.stop()
            except ValueError:
                st.error("Upload valid UTF-8 JSON with unique keys and finite numbers.")
                st.stop()

            show_summary(counts)
            st.subheader("Masked JSON preview")
            st.json(data.decode("utf-8"))
            st.download_button("Download masked.json", data, "masked.json", mime="application/json")
            st.stop()

        elif uploaded.name.lower().endswith((".csv", ".xlsx")):
            excel = uploaded.name.lower().endswith(".xlsx")
            names_on = st.checkbox("Also mask name columns", value=True)
            try:
                if excel:
                    st.warning("Data-only export. Formatting, formulas and charts may be lost. Check headers and sheet names for sensitive information.")
                    output, counts = mask_excel(uploaded, mask_names=names_on)
                    data = output.getvalue()
                    sheets = pd.read_excel(output, sheet_name=None, dtype=str, keep_default_na=False)
                    selected = st.selectbox("Preview worksheet", list(sheets))
                    masked_df = sheets[selected]
                    st.caption("Counts include all worksheets.")
                    filename = "masked.xlsx"
                    mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                else:
                    df = pd.read_csv(uploaded, dtype=str, keep_default_na=False)
                    started = perf_counter()
                    masked_df, counts = mask_csv(df, mask_names=names_on)
                    elapsed_ms = (perf_counter() - started) * 1000
                    report = generate_report(df, masked_df, counts)
                    report["masking_ms"] = round(elapsed_ms, 3)
                    data = masked_df.to_csv(index=False).encode("utf-8")
                    filename = "masked.csv"
                    mime = "text/csv"
            except (BadZipFile, ValueError, KeyError, OSError):
                st.error("Check that the file is a UTF-8 CSV or an unencrypted XLSX workbook.")
                st.stop()

            show_summary(counts)
            if not excel:
                show_csv_report(report)
            st.subheader("Masked preview")
            st.dataframe(masked_df, width="stretch", hide_index=True)
            st.download_button("Download " + filename, data, filename, mime=mime)
            st.stop()

        elif uploaded.name.lower().endswith(".pdf"):

            text = extract_pdf_text(uploaded)

            if not text:
                st.warning("No readable text found in this PDF.")
                st.stop()

        # TXT processing
        else:

            text = uploaded.getvalue().decode(
                "utf-8",
                errors="replace"
            )


# Public sample processing
else:

    try:
        with urlopen(SAMPLE_URL, timeout=30) as response:
            text = response.read().decode("utf-8")

    except OSError as error:
        st.error(f"Could not download the sample: {error}")


# TXT and PDF masking
if text is not None:

    masked, cards = mask_credit_cards(text)
    masked, emails = mask_emails(masked)
    masked, pan = mask_pan(masked)
    masked, aadhaar = mask_aadhaar(masked)
    masked, phones = mask_phones(masked)

    if st.checkbox("Also mask names (experimental)"):
        masked, names = mask_names(masked)
        st.metric("Names masked", names)

    st.metric("Emails masked", emails)
    st.metric("Phone numbers masked", phones)
    st.metric("PAN numbers masked", pan)
    st.metric("Aadhaar numbers masked", aadhaar)
    st.metric("Credit cards masked", cards)

    # Text download
    st.download_button(
        "Download masked text",
        masked,
        "masked.txt"
    )

    # Text preview
    st.text_area(
        "Masked document",
        masked,
        height=400
    )