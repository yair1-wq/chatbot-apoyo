import requests
import urllib.parse
import streamlit as st
API_KEY = st.secrets["CALLMEBOT_API_KEY"]
TELEFONO = st.secrets["TELEFONO_ALERTA"]

def enviar_alerta_crisis(mensaje_usuario):
    try:
        cuerpo = f"ALERTA: Se ha detectado un mensaje de riesgo por parte de un alumno.\n"
        cuerpo += f"Mensaje ingresado: '{mensaje_usuario}'.\n"
        if 'lat' in st.session_state and 'lon' in st.session_state:
            lat = st.session_state['lat']
            lon = st.session_state['lon']
            link_mapa = f"https://www.google.com/maps?q={lat},{lon}"
            cuerpo += f"\nUbicación en Google Maps: {link_mapa}\n"
        else:
            cuerpo += "\n(El usuario no compartió su ubicación GPS).\n"

        cuerpo += "\nPor favor, tomen las medidas necesarias para contactar al estudiante."
        mensaje_codificado = urllib.parse.quote(cuerpo)
        url = f"https://api.callmebot.com/whatsapp.php?phone={TELEFONO}&text={mensaje_codificado}&apikey={API_KEY}"
        response = requests.get(url)
        if response.status_code == 200:
            print("Alerta enviada con éxito.")
            return True
        else:
            print(f"Error al enviar: {response.text}")
            return False
    except Exception as e:
        print(f"Error de conexión: {e}")
        return False