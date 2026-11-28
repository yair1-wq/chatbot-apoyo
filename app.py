import streamlit as st
from views.interfazdechat import estilos, titulo, historial, entrada, sidebar
from controllers.controlador import iniciar, enviar, mensajes
from streamlit_geolocation import streamlit_geolocation
st.set_page_config(page_title="Espacio de Apoyo", layout="centered")
estilos()
iniciar()
sidebar()
titulo("Espacio de Apoyo")
col_ubi, _ = st.columns([1, 3])
with col_ubi:
    st.markdown("**Compartir ubicación:**")
    location = streamlit_geolocation()
    if location and location.get('latitude'):
        st.session_state['lat'] = location['latitude']
        st.session_state['lon'] = location['longitude']
        st.success("Ubicación guardada")

texto = entrada()
if texto:
    enviar(texto)

historial(mensajes())