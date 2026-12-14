from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider

config = {
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}],
}
analyzer = AnalyzerEngine(
    nlp_engine=NlpEngineProvider(nlp_configuration=config).create_engine()
)


def mask_names(text):
    """Return the masked text and the number of names replaced."""
    results = analyzer.analyze(text=text, language="en", entities=["PERSON"])
    # Replace from the end so earlier positions stay correct
    for r in sorted(results, key=lambda r: r.start, reverse=True):
        text = text[: r.start] + "<NAME>" + text[r.end :]
    return text, len(results)