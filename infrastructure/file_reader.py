from io import BytesIO
from pathlib import Path

import pandas as pd


def read_tabular_file(content: bytes, filename: str) -> pd.DataFrame:
    extension = Path(filename).suffix.lower()
    if extension == ".csv":
        last_error = None
        for encoding in ("utf-8-sig", "cp1252", "latin-1"):
            try:
                return pd.read_csv(BytesIO(content), encoding=encoding, sep=None, engine="python")
            except UnicodeDecodeError as exc:
                last_error = exc
        raise ValueError("No fue posible leer la codificación del archivo.") from last_error
    if extension == ".xlsx":
        return pd.read_excel(BytesIO(content), engine="openpyxl")
    raise ValueError("Formato de archivo no admitido.")
