"""Squelette tableau de bord (rôle 4 : à enrichir)."""
import os

import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://api:8000")

st.title("Tableau de bord des ventes")
store = st.number_input("Magasin", min_value=1, value=1)
try:
    data = requests.get(f"{API_URL}/predict", params={"store_id": store}, timeout=5).json()
    st.line_chart(data["forecast_7d"])
except requests.RequestException as e:
    st.error(f"API injoignable : {e}")
