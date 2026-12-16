import streamlit as st

from application.import_service import ImportService


def render_imports(active_company_id):
    st.title("Importación")
    if not active_company_id:
        st.warning("Registra una empresa para continuar.")
        return

    source_system = st.selectbox(
        "Sistema de origen",
        ["Aspel Contabilidad Integral", "Aspel Sistema Administrativo Empresarial", "Otro"],
    )
    uploaded_file = st.file_uploader("Archivo", type=["csv", "xlsx", "xls"])
    if not uploaded_file:
        return

    service = ImportService()
    try:
        preview = service.preview(uploaded_file)
    except Exception as exc:
        st.error(f"No fue posible leer el archivo: {exc}")
        return

    st.subheader("Vista previa")
    st.caption(f"{len(preview):,} registros · {len(preview.columns):,} columnas")
    st.dataframe(preview.head(30), use_container_width=True, hide_index=True)

    st.subheader("Asignación de campos")
    targets = [
        "", "periodo", "fecha", "cuenta", "descripcion", "cargo", "abono",
        "balance", "codigo_cliente", "cliente", "documento", "concepto",
        "referencia", "centro_costo",
    ]
    mapping = {}
    columns = st.columns(2)
    for index, column_name in enumerate(preview.columns):
        with columns[index % 2]:
            mapping[column_name] = st.selectbox(
                f"{column_name}",
                targets,
                key=f"map_{uploaded_file.name}_{index}",
            )

    if st.button("Procesar importación", type="primary"):
        try:
            batch_id, count = service.store(
                active_company_id, uploaded_file, source_system, mapping
            )
            st.success(f"Importación {batch_id} procesada: {count:,} registros.")
        except Exception as exc:
            st.error(f"No fue posible procesar la importación: {exc}")
