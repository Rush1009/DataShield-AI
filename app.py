from urllib.request import urlopen

import streamlit as st

from masker import mask_emails

SAMPLE_URL = "https://raw.githubusercontent.com/python/peps/main/peps/pep-0008.rst"

st.title("DataShield AI")
st.write("Find and mask email addresses in documents.")

source = st.radio("Document", ["Public sample (PEP 8)", "Upload a text file"])

text = None
if source == "Upload a text file":
    uploaded = st.file_uploader("Choose a .txt file", type="txt")
    if uploaded:
        text = uploaded.getvalue().decode("utf-8", errors="replace")
else:
    try:
        with urlopen(SAMPLE_URL, timeout=30) as response:
            text = response.read().decode("utf-8")
    except OSError as error:
        st.error(f"Could not download the sample: {error}")

if text is not None:
    masked, count = mask_emails(text)
    st.metric("Emails masked", count)
    st.download_button("Download masked text", masked, "masked.txt")
    st.text_area("Masked document", masked, height=400)