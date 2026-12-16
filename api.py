from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, JsonValue, StrictBool

from file_api import router as file_router
from json_processor import mask_json

app = FastAPI(title="DataShield AI", version="1.0.0")
app.include_router(file_router)


class Options(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mask_names: StrictBool = False


class TextRequest(Options):
    text: str = Field(min_length=1, max_length=100_000)


class JsonRequest(Options):
    data: dict[str, JsonValue] | list[JsonValue]


class MaskResult(BaseModel):
    masked: JsonValue
    counts: dict[str, int]


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    # Default validation details can contain the submitted personal data.
    return JSONResponse(status_code=422, content={"detail": "Invalid input. See /docs."})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/mask/text")
def mask_text(payload: TextRequest) -> MaskResult:
    """Mask text with optional experimental person detection."""
    masked, counts = mask_json(payload.text)
    if payload.mask_names:
        from name_masker import mask_names
        masked, counts["names"] = mask_names(masked)
    return MaskResult(masked=masked, counts=counts)


@app.post("/mask/json")
def mask_document(payload: JsonRequest) -> MaskResult:
    """Mask nested values. Keys stay unchanged. Name masking uses field names."""
    masked, counts = mask_json(payload.data, mask_names=payload.mask_names)
    return MaskResult(masked=masked, counts=counts)
