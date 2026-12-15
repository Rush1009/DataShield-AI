from urllib.request import urlopen  
from masker import mask_credit_cards

import streamlit as st

from masker import mask_emails, mask_phones, mask_pan, mask_aadhaar
from name_masker import mask_names
from pdf_processor import extract_pdf_text


SAMPLE_URL = "https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst"

st.title("DataShield AI")
st.write("Find and mask emails, phone numbers, PAN, Aadhaar, and names.")
source = st.radio(
    "Document",
    ["Public sample (PEP 8)", "Upload a document"]
)

text = None

if source == "Upload a document":
    uploaded = st.file_uploader(
        "Choose a TXT or PDF file",
        type=["txt", "pdf"]
    )

    if uploaded:
        if uploaded.name.lower().endswith(".pdf"):
            text = extract_pdf_text(uploaded)

            if not text:
                st.warning("No readable text found in this PDF.")
                st.stop()
        else:
            text = uploaded.getvalue().decode(
                "utf-8", errors="replace"
            )
else:
    try:
        with urlopen(SAMPLE_URL, timeout=30) as response:
            text = response.read().decode("utf-8")
    except OSError as error:
        st.error(f"Could not download the sample: {error}")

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
    st.download_button("Download masked text", masked, "masked.txt")
    st.text_area("Masked document", masked, height=400)

st.write(
    "Find and mask emails, phone numbers, PAN, Aadhaar, "
    "credit cards, and names."
)