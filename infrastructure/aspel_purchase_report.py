"""Conservative reader for Aspel detailed-purchases printouts."""
from __future__ import annotations
from dataclasses import asdict, dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation
import re
from typing import Any
import pandas as pd

@dataclass
class PurchaseLine:
    quantity: Decimal | None = None
    line_type: str | None = None
    product_code: str | None = None
    discount: Decimal | None = None
    tax: Decimal | None = None
    unit_cost: Decimal | None = None
    source_row: int | None = None

@dataclass
class PurchaseDocument:
    document_type: str | None = None
    document_number: str | None = None
    supplier_code: str | None = None
    supplier_name: str | None = None
    issue_date: str | None = None
    receipt_date: str | None = None
    currency: str | None = None
    exchange_rate: Decimal | None = None
    supplier_reference: str | None = None
    indirect_costs: Decimal | None = None
    report_total: Decimal | None = None
    notes: list[str] = field(default_factory=list)
    lines: list[PurchaseLine] = field(default_factory=list)
    source_rows: list[int] = field(default_factory=list)

def _text(value: Any) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip()

def _decimal(value: Any) -> Decimal | None:
    raw = _text(value).replace("$", "").replace(",", "").strip()
    if not raw:
        return None
    try:
        return Decimal(raw)
    except InvalidOperation:
        return None

def _date(value: Any) -> str | None:
    raw = _text(value)
    if not raw:
        return None
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return raw

def _find_label(row: list[str], label: str) -> int | None:
    target = label.casefold()
    for index, value in enumerate(row):
        if value.casefold().startswith(target):
            return index
    return None

def _next_value(row: list[str], index: int | None) -> str:
    if index is None:
        return ""
    for value in row[index + 1:]:
        if value:
            return value
    return ""

def _row_values(row: pd.Series) -> list[str]:
    return [_text(value) for value in row.tolist()]

def looks_like_purchase_report(frame: pd.DataFrame) -> bool:
    sample = " ".join(_text(value).casefold() for value in frame.head(100).to_numpy().ravel())
    return "documento:" in sample and "cantidad" in sample and "proveedor:" in sample

def parse_purchase_report(frame: pd.DataFrame) -> dict[str, Any]:
    documents: list[PurchaseDocument] = []
    current: PurchaseDocument | None = None
    table_columns: dict[str, int] | None = None
    warnings: list[str] = []
    company_name = ""
    report_period: dict[str, str | None] = {"start": None, "end": None}
    declared_count: int | None = None

    for zero_index, series in frame.iterrows():
        row_number = int(zero_index) + 1
        row = _row_values(series)
        joined = " ".join(value for value in row if value)
        if not joined:
            continue
        if "MAICO DE MEXICO" in joined.upper():
            company_name = "MAICO DE MEXICO"
        if _find_label(row, "Fecha inicial de elaboración") is not None:
            report_period["start"] = _date(_next_value(row, _find_label(row, "Fecha inicial de elaboración")))
        if _find_label(row, "Fecha final de elaboración") is not None:
            report_period["end"] = _date(_next_value(row, _find_label(row, "Fecha final de elaboración")))
        if _find_label(row, "Total de registros impresos") is not None:
            declared_count = int(_decimal(_next_value(row, _find_label(row, "Total de registros impresos"))) or 0)

        doc_idx = _find_label(row, "Documento:")
        if doc_idx is not None:
            if current is not None:
                documents.append(current)
            current = PurchaseDocument()
            current.document_type = _next_value(row, doc_idx)
            type_idx = row.index(current.document_type) if current.document_type in row else doc_idx
            current.document_number = next((v for v in row[type_idx + 1:] if re.fullmatch(r"[A-Z0-9-]{5,}", v)), None)
            current.source_rows.append(row_number)
            table_columns = None

        if current is None:
            continue

        for label, attribute in (
            ("Proveedor:", "supplier_code"), ("Nombre:", "supplier_name"),
            ("F. de elab.", "issue_date"), ("F. de recep.", "receipt_date"),
            ("Moneda:", "currency"), ("Tipo de cambio:", "exchange_rate"),
            ("Ref.Prov:", "supplier_reference"), ("Indirectos:", "indirect_costs"),
        ):
            idx = _find_label(row, label)
            if idx is not None:
                value = _next_value(row, idx)
                if attribute in {"issue_date", "receipt_date"}:
                    value = _date(value)
                elif attribute in {"exchange_rate", "indirect_costs"}:
                    value = _decimal(value)
                setattr(current, attribute, value or None)
                current.source_rows.append(row_number)

        labels = {name: _find_label(row, name) for name in
                  ("Cantidad", "Línea", "Producto", "Desc.", "Impuesto", "Costo unitario")}
        if labels["Cantidad"] is not None and labels["Producto"] is not None:
            table_columns = labels
            continue

        total_idx = _find_label(row, "Total:")
        if total_idx is not None:
            current.report_total = _decimal(_next_value(row, total_idx))
            current.source_rows.append(row_number)
            continue

        if table_columns and table_columns["Cantidad"] is not None:
            # Printed reports use merged cells; values may not align with headers.
            values = [value for value in row if value]
            quantity_index = next((i for i, value in enumerate(values) if _decimal(value) is not None), None)
            if quantity_index is not None and len(values) - quantity_index >= 2:
                quantity = _decimal(values[quantity_index])
                tail = values[quantity_index + 1:]
                line_type = None
                if tail and re.fullmatch(r"[A-Za-zÁÉÍÓÚÑáéíóúñ_-]{2,8}", tail[0]):
                    line_type = tail.pop(0)
                product_code = tail.pop(0) if tail else None
                numeric_tail = [_decimal(value) for value in tail]
                numeric_tail = [value for value in numeric_tail if value is not None]
                unit_cost = numeric_tail[-1] if numeric_tail else None
                discount = numeric_tail[-3] if len(numeric_tail) >= 3 else None
                tax = numeric_tail[-2] if len(numeric_tail) >= 2 else None
                current.lines.append(PurchaseLine(
                    quantity=quantity, line_type=line_type, product_code=product_code,
                    discount=discount, tax=tax, unit_cost=unit_cost, source_row=row_number,
                ))
                current.source_rows.append(row_number)
                continue

        if any(term in joined.upper() for term in ("MERCANCIA", "SE RECIBE", "FALTANTE", "COSTO")):
            current.notes.append(joined)

    if current is not None:
        documents.append(current)

    line_count = sum(len(document.lines) for document in documents)
    if declared_count is not None and declared_count != len(documents):
        warnings.append(f"El reporte declara {declared_count} documentos; el lector identificó {len(documents)}.")
    if not documents:
        warnings.append("No se identificaron documentos de compra en el archivo.")
    for document in documents:
        code = document.document_number or "(sin código)"
        if not document.lines:
            warnings.append(f"El documento {code} no contiene partidas identificables.")
        if document.report_total is None:
            warnings.append(f"El documento {code} no muestra total identificable.")
        elif document.lines and all(line.quantity is not None and line.unit_cost is not None for line in document.lines):
            calculated = sum((line.quantity * line.unit_cost for line in document.lines), Decimal("0"))
            if abs(calculated - document.report_total) > Decimal("0.05"):
                warnings.append(f"El documento {code} presenta una diferencia entre partidas ({calculated}) y total impreso ({document.report_total}).")

    return {
        "report": {"company": company_name or None, "period_start": report_period["start"],
                   "period_end": report_period["end"], "declared_documents": declared_count},
        "documents": [asdict(document) for document in documents],
        "summary": {"documents_found": len(documents), "lines_found": line_count,
                    "documents_with_lines": sum(bool(d.lines) for d in documents)},
        "warnings": warnings,
    }
