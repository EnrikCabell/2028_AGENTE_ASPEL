import streamlit as st


def render_structure(active_company_id):
    st.title("Estructura de datos")
    if not active_company_id:
        st.info("Selecciona una empresa para consultar su estructura.")
        return

    st.subheader("Campos normalizados")
    st.dataframe(
        [
            {"Campo": "periodo", "Descripción": "Periodo contable"},
            {"Campo": "fecha", "Descripción": "Fecha de registro"},
            {"Campo": "cuenta", "Descripción": "Código de cuenta"},
            {"Campo": "descripcion", "Descripción": "Descripción de cuenta"},
            {"Campo": "cargo", "Descripción": "Importe de cargo"},
            {"Campo": "abono", "Descripción": "Importe de abono"},
            {"Campo": "balance", "Descripción": "Balance"},
            {"Campo": "cliente", "Descripción": "Cliente relacionado"},
            {"Campo": "documento", "Descripción": "Documento de origen"},
            {"Campo": "concepto", "Descripción": "Concepto de la transacción"},
            {"Campo": "centro_costo", "Descripción": "Centro de costo"},
        ],
        use_container_width=True,
        hide_index=True,
    )
