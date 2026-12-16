import csv
import hashlib
import io
from pathlib import Path

import pandas as pd

ENCODINGS = ("utf-8-sig", "utf-8", "cp1252", "latin-1")
DELIMITERS = (",", ";", "\t", "|")

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def decode_csv(data: bytes):
    last_error = None
    for encoding in ENCODINGS:
        try:
            return data.decode(encoding), encoding
        except UnicodeDecodeError as exc:
            last_error = exc
    raise ValueError(f"No fue posible interpretar la codificación del archivo: {last_error}")

def detect_delimiter(text: str) -> str:
    sample = text[:12000]
    try:
        return csv.Sniffer().sniff(sample, delimiters="".join(DELIMITERS)).delimiter
    except csv.Error:
        counts = {delimiter: sample.count(delimiter) for delimiter in DELIMITERS}
        return max(counts, key=counts.get)

def inspect_csv(data: bytes):
    text, encoding = decode_csv(data)
    delimiter = detect_delimiter(text)
    frame = pd.read_csv(
        io.StringIO(text),
        sep=delimiter,
        dtype=str,
        keep_default_na=False,
        na_filter=False,
        on_bad_lines="warn",
    )
    frame.columns = [str(column).strip() for column in frame.columns]
    return {
        "dataframe": frame,
        "encoding": encoding,
        "delimiter": delimiter,
        "sha256": sha256_bytes(data),
        "rows": len(frame),
        "columns": list(frame.columns),
    }

def dataframe_to_records(frame):
    return frame.fillna("").astype(str).to_dict(orient="records")
