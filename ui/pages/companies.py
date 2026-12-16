import streamlit as st


def render_companies(service):
    st.title("Empresas")
    with st.form("company_registration", clear_on_submit=True):
        name = st.text_input("Razón social")
        tax_identifier = st.text_input("Identificador fiscal")
        submitted = st.form_submit_button("Registrar empresa", type="primary")
        if submitted:
            try:
                service.create_company(name, tax_identifier)
                st.success("Empresa registrada.")
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))

    companies = service.list_companies()
    st.subheader("Directorio")
    if companies:
        st.dataframe(
            [{
                "Razón social": item.name,
                "Identificador fiscal": item.tax_identifier or "—",
                "Registro": item.created_at.strftime("%d/%m/%Y"),
            } for item in companies],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.caption("Sin empresas registradas.")
