from io import BytesIO
from pathlib import Path
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZipFile

import pandas as pd
from fastapi import APIRouter, Form, HTTPException, UploadFile
from fastapi.responses import Response
from pypdf.errors import PyPdfError

from csv_processor import mask_csv
from excel_processor import mask_excel
from json_processor import mask_json, mask_json_bytes
from pdf_processor import extract_pdf_text

router = APIRouter()
MAX_BYTES = 5 * 1024 * 1024
MEDIA = {
    ".txt": "text/plain",
    ".csv": "text/csv",
    ".json": "application/json",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


def process(raw, suffix, names):
    if not raw or (suffix in (".txt", ".csv", ".json") and b"\x00" in raw):
        raise ValueError
    if suffix == ".json":
        return mask_json_bytes(raw, mask_names=names)
    if suffix == ".csv":
        frame = pd.read_csv(BytesIO(raw), dtype=str, keep_default_na=False, encoding="utf-8-sig")
        result, counts = mask_csv(frame, mask_names=names)
        return result.to_csv(index=False).encode(), counts
    if suffix == ".xlsx":
        with ZipFile(BytesIO(raw)) as archive:
            if sum(entry.file_size for entry in archive.infolist()) > 25 * 1024 * 1024:
                raise HTTPException(413, "Expanded workbook exceeds 25 MiB.")
            if any(entry.flag_bits & 1 for entry in archive.infolist()):
                raise ValueError
        book, counts = mask_excel(BytesIO(raw), mask_names=names)
        return book.getvalue(), counts

    if suffix == ".pdf":
        if not raw.startswith(b"%PDF-"):
            raise ValueError
        text = extract_pdf_text(BytesIO(raw))
    else:
        text = raw.decode("utf-8-sig")
    if not text.strip():
        raise ValueError
    masked, counts = mask_json(text)
    if names:
        from name_masker import mask_names
        masked, counts["names"] = mask_names(masked)
    return masked.encode(), counts


@router.post("/mask/file", response_class=Response, responses={
    200: {"description": "Masked attachment", "content": {
        mime: {"schema": {"type": "string", "format": "binary"}} for mime in MEDIA.values()
    }},
    413: {"description": "File too large"},
    415: {"description": "Unsupported extension"},
    422: {"description": "Unreadable file or invalid form"},
})
def mask_file(file: UploadFile, mask_names: bool = Form(False)):
    """Upload TXT, PDF, CSV, XLSX or JSON up to 5 MiB. PDFs return extracted TXT.

    Excel exports contain data only. Review headers, sheet names and JSON keys.
    """
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in MEDIA and suffix != ".pdf":
        raise HTTPException(415, "Choose TXT, PDF, CSV, XLSX or JSON.")
    raw = file.file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, "Upload exceeds 5 MiB.")
    try:
        data, counts = process(raw, suffix, mask_names)
    except (ValueError, RecursionError, BadZipFile, PyPdfError, OSError, KeyError,
            ParseError, EOFError, IndexError) as exc:
        raise HTTPException(422, "Invalid file or no readable content.") from exc

    output = ".txt" if suffix == ".pdf" else suffix
    return Response(data, media_type=MEDIA[output], headers={
        "Content-Disposition": f'attachment; filename="masked{output}"',
        "X-Masked-Count": str(sum(counts.values())),
        "Cache-Control": "no-store",
    })
