import re

from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider


config = {
    "nlp_engine_name": "spacy",
    "models": [
        {"lang_code": "en", "model_name": "en_core_web_sm"}
    ],
}

analyzer = AnalyzerEngine(
    nlp_engine=NlpEngineProvider(
        nlp_configuration=config
    ).create_engine()
)


def mask_names(text):
    """Mask structured author names and AI-detected names."""

    author_pattern = (
        r"(?m)^(Author:[ \t]+)([^<\r\n]+?)(?=[ \t]+<<EMAIL>>)"
    )

    text, author_count = re.subn(
        author_pattern,
        r"\1<NAME>",
        text
    )

    results = analyzer.analyze(
        text=text,
        language="en",
        entities=["PERSON"]
    )

    for result in sorted(
        results,
        key=lambda r: r.start,
        reverse=True
    ):
        text = (
            text[:result.start]
            + "<NAME>"
            + text[result.end:]
        )

    return text, author_count + len(results)