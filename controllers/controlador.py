import streamlit as st
import json
from pathlib import Path
from models.cerebro import Cerebro
RUTA_HISTORIAL = Path(__file__).parent.parent / "data" / "historial.json"
def cargar_historial():
    if not RUTA_HISTORIAL.exists() or RUTA_HISTORIAL.stat().st_size == 0:
        return {}
    try:
        with open(RUTA_HISTORIAL, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}

def guardar_historial(chats):
    with open(RUTA_HISTORIAL, "w", encoding="utf-8") as f:
        json.dump(chats, f, ensure_ascii=False, indent=2)

def iniciar():
    if "cerebro" not in st.session_state:
        st.session_state.cerebro = Cerebro()
        
    if "chats" not in st.session_state:
        chats_guardados = cargar_historial()
        if chats_guardados and isinstance(chats_guardados, dict):
            st.session_state.chats = chats_guardados
            st.session_state.chat_actual = list(chats_guardados.keys())[-1]
        else:
            st.session_state.chats = {"Chat 1": []}
            st.session_state.chat_actual = "Chat 1"
            guardar_historial(st.session_state.chats)

def nuevo_chat():
    nombre = f"Chat {len(st.session_state.chats) + 1}"
    st.session_state.chats[nombre] = []
    st.session_state.chat_actual = nombre
    guardar_historial(st.session_state.chats)

def enviar(texto):
    st.session_state.chats[st.session_state.chat_actual].append({"quien": "yo", "texto": texto})
    
    historial_actual = st.session_state.chats[st.session_state.chat_actual]
    respuesta = st.session_state.cerebro.responder(texto, historial_actual)
    
    st.session_state.chats[st.session_state.chat_actual].append({"quien": "bot", "texto": respuesta})
    
    guardar_historial(st.session_state.chats)

def mensajes():
    return st.session_state.chats[st.session_state.chat_actual]