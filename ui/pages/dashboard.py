import streamlit as st

from infrastructure.database import session_scope
from infrastructure.models import ImportBatchModel


def render_dashboard(companies, active_company_id):
    st.title("Resumen")
    with session_scope() as session:
        query = session.query(ImportBatchModel)
        if active_company_id:
            query = query.filter(ImportBatchModel.company_id == active_company_id)
        batches = query.order_by(ImportBatchModel.imported_at.desc()).limit(8).all()

    first, second, third = st.columns(3)
    first.metric("Empresas", len(companies))
    second.metric("Importaciones", len(batches))
    third.metric("Última actividad", batches[0].imported_at.strftime("%d/%m/%Y") if batches else "—")

    st.subheader("Actividad reciente")
    if batches:
        st.dataframe(
            [{
                "Archivo": item.filename,
                "Sistema": item.source_system,
                "Estado": item.status,
                "Fecha": item.imported_at.strftime("%d/%m/%Y %H:%M"),
            } for item in batches],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Sin importaciones registradas.")
