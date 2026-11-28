from pathlib import Path
import streamlit as st
from controllers.controlador import nuevo_chat
RUTA = Path(__file__).parent.parent / "assets" / "estilos.css"
def estilos():
    css = RUTA.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

def sidebar():
    with st.sidebar:
        st.markdown("### Tus Conversaciones")
        if st.button("Nuevo Chat", key="btn_nuevo_chat", use_container_width=True):
            nuevo_chat()
            st.rerun()
            
        st.markdown("---")
        for nombre in list(st.session_state.chats.keys()):
            if st.button(nombre, key=f"btn_{nombre}", use_container_width=True):
                st.session_state.chat_actual = nombre
                st.rerun()

def titulo(texto):
    st.markdown(f'<div class="titulo">{texto}</div>', unsafe_allow_html=True)
    
def burbuja(quien, texto):
    texto = texto.replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")
    st.markdown(
        f'<div class="fila {quien}"><div class="burbuja {quien}">{texto}</div></div>',
        unsafe_allow_html=True,
    )

def historial(mensajes):
    for mensaje in mensajes:
        burbuja(mensaje["quien"], mensaje["texto"])

def entrada():
    return st.chat_input("Escribe un mensaje...")