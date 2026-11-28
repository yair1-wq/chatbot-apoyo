import json
from pathlib import Path
import streamlit as st

RUTA_CSS = Path(__file__).parent.parent / "assets" / "estilos.css"
if RUTA_CSS.exists():
    css = RUTA_CSS.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

RUTA_DESC = Path(__file__).parent.parent / "data" / "desconocidos.json"
RUTA_CONOC = Path(__file__).parent.parent / "data" / "conocimiento_bot.json"
st.set_page_config(page_title="Panel")
st.title("Panel de Administración")
col_acc1, col_acc2 = st.columns(2)
with col_acc1:
    if st.button("Recargar cerebro", use_container_width=True):
        if "cerebro" in st.session_state:
            st.session_state.cerebro.cargar_conocimiento()
            st.success("Cerebro actualizado.")
        else:
            st.warning("Ve al chat primero.")

with col_acc2:
    if st.button("Borrar", use_container_width=True):
        with open(RUTA_DESC, "w", encoding="utf-8") as f:
            json.dump([], f)
        st.success("Lista de pendientes limpiada.")
        st.rerun()

st.markdown("---")
st.markdown("### Frases pendientes de validación")

if not RUTA_DESC.exists():
    st.info("No hay frases pendientes.")
else:
    with open(RUTA_DESC, "r", encoding="utf-8") as f:
        desconocidos = json.load(f)

    if not desconocidos:
        st.success("Todo al día. No hay frases pendientes.")
    else:
        with open(RUTA_CONOC, "r", encoding="utf-8") as f:
            conocimiento = json.load(f)

        for i, registro in enumerate(desconocidos):
            if not isinstance(registro, dict):
                continue

            frase = registro.get("frase_original", "")
            palabras = ", ".join(registro.get("palabras_clave", []))
            respuesta_prop = registro.get("respuesta_propuesta", "")
            
            with st.container(border=True):
                st.markdown(f"**Frase original:** “{frase}”")
                st.markdown(f"**Palabras clave detectadas:** {palabras}")
                
                col1, col2 = st.columns(2)
                with col1:
                    palabra_clave = st.text_input(
                        "Palabra clave a enseñar:", 
                        value=palabras.split(",")[0].strip() if palabras else frase,
                        key=f"palabra_{i}"
                    )
                with col2:
                    respuesta_bot = st.text_input(
                        "Respuesta propuesta por el bot:", 
                        value=respuesta_prop if respuesta_prop else "Cuéntame más sobre eso.",
                        key=f"resp_{i}"
                    )
                
                col_btn1, col_btn2 = st.columns([1, 1])
                
                with col_btn1:
                    if st.button("Validar", key=f"btn_{i}", use_container_width=True):
                        if palabra_clave.strip() == "" or respuesta_bot.strip() == "":
                            st.error("Debes llenar ambos campos.")
                        else:
                            nuevo_bloque = {
                                "frases": [palabra_clave.lower()],
                                "respuestas": [respuesta_bot]
                            }
                            conocimiento["temas"].append(nuevo_bloque)
                            
                            with open(RUTA_CONOC, "w", encoding="utf-8") as f:
                                json.dump(conocimiento, f, ensure_ascii=False, indent=2)
                            nuevos_pendientes = [d for d in desconocidos if d.get("frase_original") != frase]
                            
                            with open(RUTA_DESC, "w", encoding="utf-8") as f:
                                json.dump(nuevos_pendientes, f, ensure_ascii=False, indent=2)
                            if "cerebro" in st.session_state:
                                st.session_state.cerebro.cargar_conocimiento()
                            
                            st.rerun()
                
                with col_btn2:
                    if st.button("Rechazar", key=f"btn_rechazar_{i}", use_container_width=True):
                        nuevos_pendientes = [d for d in desconocidos if d.get("frase_original") != frase]
                        with open(RUTA_DESC, "w", encoding="utf-8") as f:
                            json.dump(nuevos_pendientes, f, ensure_ascii=False, indent=2)
                        
                        st.rerun()