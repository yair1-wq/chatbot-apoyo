from pathlib import Path
import streamlit as st
RUTA = Path(__file__).parent.parent / "assets" / "estilos.css"
def estilos():
    css = RUTA.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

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