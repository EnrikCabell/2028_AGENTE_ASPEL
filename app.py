import streamlit as st

from application.company_service import CompanyService
from infrastructure.database import initialize_database, session_scope
from infrastructure.repositories import CompanyRepository
from ui.pages.companies import render_companies
from ui.pages.dashboard import render_dashboard
from ui.pages.imports import render_imports
from ui.pages.structure import render_structure

st.set_page_config(
    page_title="2028 Agente",
    page_icon="SC",
    layout="wide",
    initial_sidebar_state="collapsed",
)

initialize_database()

st.markdown(
    """
    <style>
      [data-testid="stSidebar"] {display: none;}
      [data-testid="stHeader"] {background: rgba(245,247,250,.92);}
      .block-container {padding-top: 1.5rem; max-width: 1500px;}
      .brand {font-size: 1.55rem; font-weight: 750; letter-spacing: -.04em; color: #17345F;}
      .brand span {color: #2874C8;}
      .subbrand {font-size: .78rem; color: #66758B; margin-top: -.25rem;}
      div[data-testid="stTabs"] button {font-weight: 600; padding-top: .8rem; padding-bottom: .8rem;}
      div[data-testid="stMetric"] {background: white; border: 1px solid #E5EAF1; padding: 1rem; border-radius: 10px;}
      div[data-testid="stForm"] {background: white; padding: 1.2rem; border: 1px solid #E5EAF1; border-radius: 10px;}
      .section-note {color: #68778C; font-size: .9rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

with st.container():
    st.markdown('<div class="brand"><span>SC</span> 2028 AGENTE</div>', unsafe_allow_html=True)
    st.markdown('<div class="subbrand">Gestión y análisis empresarial</div>', unsafe_allow_html=True)

st.divider()

with session_scope() as session:
    company_service = CompanyService(CompanyRepository(session))
    companies = company_service.list_companies()

if "active_company_id" not in st.session_state:
    st.session_state.active_company_id = companies[0].id if companies else None

company_options = {company.name: company.id for company in companies}
top_left, top_right = st.columns([3, 2], vertical_alignment="center")
with top_left:
    if company_options:
        selected_name = next(
            (name for name, company_id in company_options.items()
             if company_id == st.session_state.active_company_id),
            next(iter(company_options)),
        )
        chosen_name = st.selectbox(
            "Empresa activa",
            list(company_options.keys()),
            index=list(company_options.keys()).index(selected_name),
            label_visibility="collapsed",
        )
        st.session_state.active_company_id = company_options[chosen_name]
    else:
        st.caption("Sin empresa registrada")
with top_right:
    st.caption("Entorno de trabajo")

pages = st.tabs(["Resumen", "Empresas", "Importación", "Estructura"])

with pages[0]:
    render_dashboard(companies, st.session_state.active_company_id)

with pages[1]:
    with session_scope() as session:
        render_companies(CompanyService(CompanyRepository(session)))

with pages[2]:
    render_imports(st.session_state.active_company_id)

with pages[3]:
    render_structure(st.session_state.active_company_id)
