import pandas as pd
import streamlit as st

from application.import_service import ImportService


def _render_purchase_report(service, uploaded_file, company_id):
    parsed = service.preview_aspel_purchase_report(uploaded_file)
    if parsed is None:
        return False
    st.subheader("Información reconocida")
    report, summary = parsed["report"], parsed["summary"]
    metrics = st.columns(4)
    metrics[0].metric("Documentos", f"{summary['documents_found']:,}")
    metrics[1].metric("Partidas", f"{summary['lines_found']:,}")
    metrics[2].metric("Periodo inicial", report.get("period_start") or "—")
    metrics[3].metric("Periodo final", report.get("period_end") or "—")
    st.caption(f"Empresa identificada: {report.get('company') or 'No identificada'}")
    document_rows = [{
        "Documento": d.get("document_number"), "Fecha": d.get("issue_date"),
        "Proveedor": d.get("supplier_name"), "Referencia": d.get("supplier_reference"),
        "Moneda": d.get("currency"), "Tipo de cambio": str(d.get("exchange_rate") or ""),
        "Partidas": len(d.get("lines", [])), "Total": str(d.get("report_total") or ""),
    } for d in parsed["documents"]]
    st.dataframe(pd.DataFrame(document_rows), use_container_width=True, hide_index=True)
    with st.expander("Revisar partidas reconocidas", expanded=False):
        for document in parsed["documents"]:
            st.markdown(f"**{document.get('document_number') or 'Documento sin código'}**")
            rows = [{
                "Cantidad": str(line.get("quantity") or ""), "Línea": line.get("line_type") or "",
                "Producto": line.get("product_code") or "", "Descuento": str(line.get("discount") or ""),
                "Impuesto": str(line.get("tax") or ""), "Costo unitario": str(line.get("unit_cost") or ""),
            } for line in document.get("lines", [])]
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            if document.get("notes"):
                st.caption("Notas: " + " | ".join(document["notes"]))
    if parsed["warnings"]:
        st.warning("Se detectaron diferencias que requieren revisión antes del análisis contable.")
        for warning in parsed["warnings"]:
            st.write(f"• {warning}")
    else:
        st.success("Documentos y partidas reconocidos; sin diferencias en los controles básicos.")
    if st.button("Guardar información estructurada", type="primary"):
        try:
            batch_id, count = service.store_aspel_purchase_report(company_id, uploaded_file, parsed)
            st.success(f"Importación {batch_id} guardada: {count:,} documentos.")
        except Exception as exc:
            st.error(f"No fue posible guardar la información: {exc}")
    return True


def render_imports(active_company_id):
    st.title("Importación")
    if not active_company_id:
        st.warning("Registra una empresa para continuar.")
        return
    uploaded_file = st.file_uploader("Archivo de origen", type=["txt", "qrp", "xlsx", "rtf"])
    if not uploaded_file:
        return
    service = ImportService()
    try:
        if uploaded_file.name.lower().endswith(".xlsx") and _render_purchase_report(service, uploaded_file, active_company_id):
            return
        preview = service.preview(uploaded_file)
    except Exception as exc:
        st.error(f"No fue posible leer el archivo: {exc}")
        return
    st.subheader("Vista previa")
    st.caption(f"{len(preview):,} registros · {len(preview.columns):,} columnas")
    st.dataframe(preview.head(30), use_container_width=True, hide_index=True)
    st.subheader("Asignación de campos")
    targets = ["", "periodo", "fecha", "cuenta", "descripcion", "cargo", "abono",
               "balance", "codigo_cliente", "cliente", "documento", "concepto",
               "referencia", "centro_costo"]
    mapping = {}
    columns = st.columns(2)
    for index, column_name in enumerate(preview.columns):
        with columns[index % 2]:
            mapping[column_name] = st.selectbox(
                str(column_name), targets, key=f"map_{uploaded_file.name}_{index}"
            )
    if st.button("Procesar importación", type="primary"):
        try:
            batch_id, count = service.store(active_company_id, uploaded_file, "Origen sin clasificar", mapping)
            st.success(f"Importación {batch_id} procesada: {count:,} registros.")
        except Exception as exc:
            st.error(f"No fue posible procesar la importación: {exc}")
