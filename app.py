import json

import streamlit as st

from core.csv_importer import dataframe_to_records, inspect_csv
from core.database import (
    add_company,
    get_connection,
    initialize_database,
    list_companies,
)

st.set_page_config(page_title="2028 AGENTE ASPEL", page_icon="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 64 64%22%3E%3Crect width=%2264%22 height=%2264%22 rx=%2212%22 fill=%22%23ffffff%22/%3E%3Ctext x=%2232%22 y=%2243%22 text-anchor=%22middle%22 font-family=%22Arial,sans-serif%22 font-size=%2228%22 font-weight=%22800%22 letter-spacing=%22-3%22 fill=%22%232476B8%22%3ESC%3C/text%3E%3C/svg%3E", layout="wide")
initialize_database()

st.markdown(
    """
    <div style="display:flex;align-items:center;gap:14px;margin-bottom:4px;">
      <div style="width:58px;height:58px;border:2px solid #2476B8;border-radius:14px;
                  display:flex;align-items:center;justify-content:center;
                  color:#2476B8;font-size:25px;font-weight:800;letter-spacing:-2px;">
        SC
      </div>
      <div>
        <div style="font-size:30px;font-weight:700;line-height:1.15;color:inherit;">
          2028 AGENTE ASPEL
        </div>
        <div style="font-size:16px;color:#2476B8;font-weight:600;">
          Base para análisis de sistemas
        </div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Empresas")
    with st.form("company_form", clear_on_submit=True):
        company_code = st.text_input("Código interno")
        company_name = st.text_input("Nombre de la empresa")
        company_tax_id = st.text_input("RFC")
        submitted = st.form_submit_button("Registrar empresa")
        if submitted:
            if not company_code.strip() or not company_name.strip():
                st.error("Captura el código y el nombre de la empresa.")
            else:
                try:
                    add_company(company_code, company_name, company_tax_id)
                    st.success("Empresa registrada.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"No se pudo registrar: {exc}")

companies = list_companies()
if companies:
    st.subheader("Empresas registradas")
    st.dataframe(
        [{"Código": row["code"], "Empresa": row["name"], "RFC": row["tax_id"] or ""} for row in companies],
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("Registra las empresas del grupo desde la barra lateral para iniciar.")

st.divider()
st.subheader("Importación de reportes")
st.write(
    "Carga los reportes generados desde Aspel Contabilidad Integral y Aspel Sistema Administrativo Empresarial. "
    "El sistema conserva los datos originales para organizarlos en una estructura propia y facilitar su análisis."
)

if not companies:
    st.warning("Primero registra al menos una empresa.")
else:
    company_options = {f'{row["code"]} — {row["name"]}': row["id"] for row in companies}
    selected_company_label = st.selectbox("Empresa del archivo", list(company_options))
    source_system = st.selectbox("Sistema de origen", ["Aspel Contabilidad Integral", "Aspel Sistema Administrativo Empresarial", "Otro sistema"])
    uploaded = st.file_uploader("Archivo de datos exportado", type=["csv", "txt"])
    if uploaded is not None:
        try:
            inspected = inspect_csv(uploaded.getvalue())
            frame = inspected["dataframe"]
            st.success(
                f'Archivo leído: {inspected["rows"]} filas · '
                f'{len(inspected["columns"])} columnas · '
                f'codificación {inspected["encoding"]} · '
                f'separador {repr(inspected["delimiter"])}'
            )
            st.write("Vista previa")
            st.dataframe(frame.head(30), use_container_width=True)
            st.caption("Columnas detectadas: " + ", ".join(inspected["columns"]))
            if st.button("Guardar importación para revisión", type="primary"):
                company_id = company_options[selected_company_label]
                with get_connection() as connection:
                    cursor = connection.execute(
                        """INSERT INTO import_batches
                        (company_id, source_system, source_filename, source_sha256,
                         detected_encoding, detected_delimiter, row_count, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, 'REVIEW')""",
                        (
                            company_id,
                            source_system,
                            uploaded.name,
                            inspected["sha256"],
                            inspected["encoding"],
                            inspected["delimiter"],
                            inspected["rows"],
                        ),
                    )
                    batch_id = cursor.lastrowid
                    records = dataframe_to_records(frame)
                    connection.executemany(
                        "INSERT INTO source_rows (batch_id, row_number, raw_json) VALUES (?, ?, ?)",
                        [
                            (batch_id, index, json.dumps(record, ensure_ascii=False))
                            for index, record in enumerate(records, start=1)
                        ],
                    )
                st.success(f"Importación {batch_id} guardada. Los datos originales quedaron preservados para su interpretación.")
        except Exception as exc:
            st.error(f"No se pudo leer el archivo: {exc}")

st.divider()
st.subheader("Etapas del desarrollo")
st.markdown(
    "- [x] Repositorio y estructura inicial\n"
    "- [x] Modelo inicial de empresas e importaciones\n"
    "- [x] Lectura flexible de archivos exportados\n"
    "- [ ] Mapeo configurable de columnas\n"
    "- [ ] Catálogo maestro y homologación\n"
    "- [ ] Balanza normalizada por empresa y periodo\n"
    "- [ ] Conciliación intercompañía\n"
    "- [ ] Eliminaciones y estados consolidados"
)
