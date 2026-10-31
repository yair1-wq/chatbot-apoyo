import streamlit as st
from models.cerebro import Cerebro

def iniciar():
    if "mensajes" not in st.session_state:
        st.session_state.mensajes = []

    if "cerebro" not in st.session_state:
        st.session_state.cerebro = Cerebro()

def enviar(texto):
    st.session_state.mensajes.append({"quien": "yo", "texto": texto})
    respuesta = st.session_state.cerebro.responder(texto)
    st.session_state.mensajes.append({"quien": "bot", "texto": respuesta})

def mensajes():
    return st.session_state.mensajes