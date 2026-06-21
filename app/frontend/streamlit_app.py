"""Frontend Streamlit. Consume la API de FastAPI por HTTP (sin lógica del motor).

Ejecutar con: streamlit run app/frontend/streamlit_app.py
"""

import os

import plotly.express as px
import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Motor de Búsqueda Semántico", layout="wide")

# Estilo sobrio. Los títulos heredan el color de texto del tema para garantizar
# contraste con el fondo; los grises se usan solo en texto secundario.
st.markdown(
    """
    <style>
      .block-container { max-width: 1080px; padding-top: 2.5rem; }
      h1, h2, h3, h4 {
        color: var(--text-color); font-weight: 600; letter-spacing: -0.01em;
      }
      .stTabs [data-baseweb="tab-list"] { gap: 1.5rem; }
      .stTabs [data-baseweb="tab"] { font-weight: 500; }
      .stButton > button {
        background: #1f2937; color: #ffffff; border: none;
        border-radius: 6px; font-weight: 500;
      }
      .stButton > button:hover { background: #374151; color: #ffffff; }
      .lead { opacity: 0.65; font-size: 0.95rem; margin-bottom: 1.5rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Motor de Búsqueda Semántico")
st.markdown(
    '<p class="lead">Búsqueda de documentos por significado y análisis de similitud.</p>',
    unsafe_allow_html=True,
)


# Helpers para llamar a la API
def api_get(path: str):
    return requests.get(f"{API_URL}{path}", timeout=60)


def api_post(path: str, payload: dict):
    return requests.post(f"{API_URL}{path}", json=payload, timeout=120)


# Barra lateral: parámetros de búsqueda
with st.sidebar:
    st.subheader("Parámetros")

    api_ok = False
    docs_count = 0
    try:
        api_get("/").json()
        docs_count = api_get("/index/count").json().get("count", 0)
        api_ok = True
    except Exception:
        api_ok = False

    if api_ok:
        st.caption(f"{docs_count} documentos disponibles")
    else:
        st.caption("Servicio no disponible")

    st.divider()
    match_count = st.slider("Resultados a devolver", 1, 15, 5)
    threshold = st.slider("Umbral mínimo de similitud", 0.0, 1.0, 0.0, 0.05)


tab_buscar, tab_indexar, tab_analisis = st.tabs(
    ["Buscar", "Indexar", "Análisis de similitud"]
)


# Pestaña 1 — Buscar
with tab_buscar:
    st.subheader("Búsqueda por significado")
    st.caption("Introduce una consulta en lenguaje natural. Los resultados se "
               "ordenan por proximidad de significado, no por palabras exactas.")

    query = st.text_input("Consulta", placeholder="ej: cómo comparar vectores",
                          label_visibility="collapsed")

    if st.button("Buscar", type="primary") and query:
        if not api_ok:
            st.warning("El servicio no está disponible en este momento.")
        else:
            with st.spinner("Buscando..."):
                resp = api_post("/search", {
                    "query": query,
                    "match_count": match_count,
                    "similarity_threshold": threshold,
                })
            if resp.status_code != 200:
                st.error("No se pudo completar la búsqueda.")
            else:
                data = resp.json()
                results = data["results"]
                if not results:
                    st.info("No se encontraron resultados sobre el umbral indicado.")
                else:
                    st.caption(f"{len(results)} resultados")
                    for row in results:
                        sim = row["similarity"]
                        with st.container(border=True):
                            cols = st.columns([5, 1])
                            cols[0].markdown(f"**{row['content']}**")
                            cols[0].caption(f"Categoría: {row.get('category') or '—'}")
                            cols[1].metric("Similitud", f"{sim:.3f}")
                            st.progress(max(0.0, min(1.0, float(sim))))

                    with st.expander("Métricas de la búsqueda"):
                        st.json(data["stats"])


# Pestaña 2 — Indexar
with tab_indexar:
    st.subheader("Indexar documentos")
    st.caption("Procesa el conjunto de documentos de ejemplo y lo prepara para "
               "la búsqueda. Esta acción reemplaza los documentos existentes.")

    if st.button("Indexar conjunto de ejemplo"):
        if not api_ok:
            st.warning("El servicio no está disponible en este momento.")
        else:
            with st.spinner("Procesando documentos..."):
                resp = api_post("/index/sample", {})
            if resp.status_code != 200:
                st.error("No se pudo completar la indexación.")
            else:
                st.success(resp.json()["message"])
                st.caption("Ya puedes realizar búsquedas en la pestaña Buscar.")


# Pestaña 3 — Análisis de similitud
with tab_analisis:
    st.subheader("Análisis de similitud entre textos")

    st.markdown("##### Comparar dos textos")
    c1, c2 = st.columns(2)
    text_a = c1.text_area("Texto A", "El álgebra lineal estudia los espacios vectoriales.")
    text_b = c2.text_area("Texto B", "Las matrices representan transformaciones lineales.")

    if st.button("Comparar"):
        resp = api_post("/metrics/compare", {"text_a": text_a, "text_b": text_b})
        if resp.status_code != 200:
            st.error("No se pudo realizar la comparación.")
        else:
            d = resp.json()
            m1, m2, m3 = st.columns(3)
            m1.metric("Similitud coseno", f"{d['cosine_similarity']:.4f}")
            m2.metric("Distancia euclidiana", f"{d['euclidean_distance']:.4f}")
            m3.metric("Producto punto", f"{d['dot_product']:.4f}")
            st.caption("Coseno: 1 = idénticos, 0 = sin relación. "
                       "Euclidiana: 0 = idénticos, mayor = más lejanos.")

    st.divider()

    st.markdown("##### Matriz de similitud")
    default_texts = (
        "El gato es un animal doméstico\n"
        "Los perros son mascotas leales\n"
        "Python es un lenguaje de programación\n"
        "Java se usa para desarrollar software\n"
        "Las ballenas viven en el océano"
    )
    multi = st.text_area("Textos a comparar (uno por línea)", default_texts, height=140)

    if st.button("Generar matriz"):
        texts = [t.strip() for t in multi.splitlines() if t.strip()]
        if len(texts) < 2:
            st.warning("Introduce al menos dos textos.")
        else:
            resp = api_post("/metrics/matrix", {"texts": texts})
            if resp.status_code != 200:
                st.error("No se pudo generar la matriz.")
            else:
                d = resp.json()
                fig = px.imshow(
                    d["matrix"], x=d["labels"], y=d["labels"],
                    text_auto=".2f", color_continuous_scale="Greys",
                    aspect="auto",
                )
                fig.update_layout(
                    height=500,
                    margin=dict(l=10, r=10, t=20, b=10),
                    coloraxis_showscale=False,
                    font=dict(color="#374151"),
                )
                st.plotly_chart(fig, use_container_width=True)
                st.caption("Cada celda es la similitud coseno entre dos textos. "
                           "La diagonal vale 1.0.")
