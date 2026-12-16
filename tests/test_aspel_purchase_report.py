import pandas as pd

from infrastructure.aspel_purchase_report import parse_purchase_report, looks_like_purchase_report


def test_recognizes_and_normalizes_shifted_purchase_report():
    rows = [
        [None, "Empresa de prueba"],
        [None, "Fecha inicial de elaboración:", None, None, None, "01/01/2025"],
        [None, "Fecha final de elaboración:", None, None, None, "31/12/2025"],
        [None, "Documento:", None, None, "Compra - Directa", None, "C0000000001", None, None, "F. de elab. :", "15/01/2025", None, "Moneda:", "Dólares"],
        [None, "Proveedor:", None, None, "25", None, None, None, None, "F. de recep. :", "16/01/2025", None, "Tipo de cambio:", None, "17.500000"],
        [None, "Nombre:", None, None, "Proveedor de prueba", None, None, None, None, None, None, None, "Ref.Prov:", "FAC-001"],
        [None, "Cantidad", None, None, "Línea", "Producto", None, None, None, "Desc.", "Impuesto", None, None, None, "Costo unitario"],
        [None, None, None, "2", "EQA", "8509200", None, None, None, "0.00", "0.00", None, None, None, "100.00", "$"],
        [None, None, None, None, None, None, None, None, None, None, "Total:", None, "200.00"],
        [None, "Total de registros impresos:", None, None, None, "1"],
    ]
    frame = pd.DataFrame(rows)
    assert looks_like_purchase_report(frame)
    result = parse_purchase_report(frame)
    assert result["summary"]["documents_found"] == 1
    assert result["summary"]["lines_found"] == 1
    document = result["documents"][0]
    assert document["document_number"] == "C0000000001"
    assert document["issue_date"] == "2025-01-15"
    assert document["supplier_name"] == "Proveedor de prueba"
    assert document["lines"][0]["product_code"] == "8509200"
