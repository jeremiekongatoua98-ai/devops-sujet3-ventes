"""Interface Streamlit du tableau de bord des ventes."""
import os

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")

st.set_page_config(page_title="Ventes | Prévision", page_icon="📈", layout="wide")
st.title("📈 Tableau de bord des ventes")
st.caption("Prévision des ventes des sept prochains jours — données simulées à des fins pédagogiques.")

with st.sidebar:
    st.header("Paramètres")
    store = st.selectbox("Magasin", [1, 2, 3], format_func=lambda value: f"Magasin {value}")
    price = st.slider("Prix unitaire", min_value=8.0, max_value=14.0, value=10.0, step=0.1)
    promo = st.checkbox("Promotion active")
    refresh = st.button("Actualiser la prévision", type="primary")

try:
    response = requests.get(
        f"{API_URL}/predict",
        params={"store_id": store, "price": price, "promo": int(promo)},
        timeout=8,
    )
    response.raise_for_status()
    result = response.json()
    forecast = result["forecast_7d"]
    frame = pd.DataFrame({"Date": pd.to_datetime(result["dates"]), "Unités prévues": forecast})

    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("Total prévu (7 jours)", f'{result["total_7d"]:,.1f} unités')
    metric2.metric("Moyenne quotidienne", f"{sum(forecast) / len(forecast):,.1f} unités")
    metric3.metric("Magasin sélectionné", f'Magasin {result["store_id"]}')

    st.subheader("Prévision quotidienne")
    st.line_chart(frame, x="Date", y="Unités prévues", use_container_width=True)
    st.subheader("Détail des prévisions")
    st.dataframe(frame, hide_index=True, use_container_width=True)
    st.caption(f"Prix : {price:.2f} | Promotion : {'oui' if promo else 'non'} | API : {API_URL}")
except requests.RequestException as exc:
    st.error(f"Impossible de joindre l'API ({API_URL}). Vérifiez que le service API est démarré.")
    st.code(str(exc))
except (KeyError, ValueError) as exc:
    st.error(f"La réponse de l'API est invalide : {exc}")
