import streamlit as st
from views.interfazdechat import estilos, titulo, historial, entrada
from controllers.controlador import iniciar, enviar, mensajes

st.set_page_config(page_title="Chatbot")

estilos()
titulo("Chatbot")
iniciar()
texto = entrada()

if texto:
    enviar(texto)

historial(mensajes())