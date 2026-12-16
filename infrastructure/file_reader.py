import csv
from io import BytesIO, StringIO
from pathlib import Path

import pandas as pd
from striprtf.striprtf import rtf_to_text


def _decode_text(content: bytes) -> str:
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError("No fue posible interpretar la codificación del archivo.")


def _read_delimited_text(text: str) -> pd.DataFrame:
    cleaned = text.replace("\\x00", "").strip()
    if not cleaned:
        raise ValueError("El archivo no contiene información.")

    try:
        frame = pd.read_csv(
            StringIO(cleaned),
            sep=None,
            engine="python",
            dtype=str,
            keep_default_na=False,
        )
        if len(frame.columns) > 1:
            return frame
    except (pd.errors.ParserError, csv.Error, ValueError):
        pass

    lines = [line.rstrip() for line in cleaned.splitlines() if line.strip()]
    return pd.DataFrame({"contenido": lines})


def read_tabular_file(content: bytes, filename: str) -> pd.DataFrame:
    extension = Path(filename).suffix.lower()

    if extension == ".xlsx":
        return pd.read_excel(BytesIO(content), engine="openpyxl", dtype=str)

    if extension in {".txt", ".qrp"}:
        return _read_delimited_text(_decode_text(content))

    if extension == ".rtf":
        source = _decode_text(content)
        plain_text = rtf_to_text(source)
        return _read_delimited_text(plain_text)

    raise ValueError("Formato de archivo no admitido.")
