import json
import random
from pathlib import Path
import spacy
from sklearn.metrics.pairwise import cosine_similarity
from models.seguridad import enviar_alerta_crisis

nlp = spacy.load("es_core_news_sm")
RUTA = Path(__file__).parent.parent / "data" / "conocimiento_bot.json"
RUTA_DESC = Path(__file__).parent.parent / "data" / "desconocidos.json"
MINIMO = 0.75 

PALABRAS_CRISIS = [
    "suicid", "mat", "morir", "autolesion", "cort", "daño", 
    "desaparec", "quitarme", "acabar", "sangre", "muerte"
]

RESPUESTAS_CRISIS = [
    "Por favor, no estás solo/a. Lo que sientes es muy importante, pero no tienes que enfrentarlo sin ayuda. Tu vida es valiosa y hay personas dispuestas a escucharte. ¿Quieres contarme qué te tiene así?",
    "Siento mucho que estés pasando por este dolor tan grande. A veces la mente nos engaña y nos hace creer que no hay salida, pero siempre hay una luz. Aquí estoy para escucharte sin juzgar. ¿Qué está pasando?",
    "Gracias por confiarme esto. Quiero que sepas que no estás solo/a en este momento. Es normal sentirse abrumado, pero por favor, no tomes decisiones impulsivas. ¿Hay alguien con quien puedas hablar ahora mismo?",
    "Me preocupa mucho lo que me dices. Mereces estar bien y sentirte en paz. A veces necesitamos una mano para salir de la oscuridad. Por favor, busca ayuda profesional, no tienes que cargar con esto solo/a. ¿Quieres contarme más?",
    "Te escucho y te creo. El dolor que sientes es real, pero no es para siempre. No tienes que enfrentar esto solo/a. Tu vida tiene valor, incluso si ahora no lo veas. ¿Qué te ha llevado a sentirte así hoy?"
]

class Cerebro:
    def __init__(self):
        self.cargar_conocimiento()
        self.ultima_respuesta = ""
        self.reparar_desconocidos()

    def cargar_conocimiento(self):
        with open(RUTA, encoding="utf-8") as archivo:
            datos = json.load(archivo)

        self.temas = datos["temas"]
        self.otras = datos["otras"]
        self.vectores_frases = []
        self.etiquetas = []
        self.frases = [] 
        
        for numero, tema in enumerate(self.temas):
            for frase in tema["frases"]:
                self.etiquetas.append(numero)
                self.vectores_frases.append(nlp(frase).vector)
                self.frases.append(frase.lower()) 

    def reparar_desconocidos(self):
        if not RUTA_DESC.exists():
            return
        with open(RUTA_DESC, "r", encoding="utf-8") as f:
            desconocidos = json.load(f)
        limpios = [d for d in desconocidos if isinstance(d, dict)]
        if len(limpios) != len(desconocidos):
            with open(RUTA_DESC, "w", encoding="utf-8") as f:
                json.dump(limpios, f, ensure_ascii=False, indent=2)

    def buscar(self, texto):
        vector_usuario = nlp(texto).vector.reshape(1, -1)
        parecidos = cosine_similarity(vector_usuario, self.vectores_frases)[0]
        mejor = parecidos.argmax()
        return self.etiquetas[mejor], parecidos[mejor]

    def obtener_respuesta_aleatoria(self, respuestas):
        opciones = [r for r in respuestas if r != self.ultima_respuesta]
        if not opciones:
            opciones = respuestas
        respuesta_elegida = random.choice(opciones)
        self.ultima_respuesta = respuesta_elegida
        return respuesta_elegida

    def aprender_definicion(self, texto):
        palabras_clave_def = ["es un", "es una", "son los", "son las", "se define", "significa", "consiste en"]
        if not any(p in texto.lower() for p in palabras_clave_def):
            return False

        doc = nlp(texto)
        sujeto = ""
        for token in doc:
            if token.dep_ in ["nsubj", "nsubjpass"]:
                sujeto = token.text.lower()
                break
        
        if not sujeto:
            return False

        with open(RUTA, "r", encoding="utf-8") as f:
            datos = json.load(f)

        nuevo_tema = {
            "frases": [sujeto],
            "respuestas": [f"Según lo que me contaste: {texto}"]
        }
        datos["temas"].append(nuevo_tema)

        with open(RUTA, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
        
        return True

    def generar_respuesta_afirmativa(self, texto):
        doc = nlp(texto)
        sujeto = ""
        adjetivo = ""
        
        for token in doc:
            if token.dep_ in ["nsubj", "nsubjpass"]:
                sujeto = token.text
            if token.pos_ == "ADJ":
                adjetivo = token.text

        es_pregunta = texto.strip().endswith("?") or any(p in texto.lower() for p in ["que", "como", "sabes", "conoces", "por que", "quien", "donde"])

        if es_pregunta:
            plantillas = [
                "No estoy seguro de saber eso. ¿Podrías explicármelo tú?",
                "Interesante pregunta. No tengo esa información, ¿me la cuentas?",
                "No lo sé con certeza. ¿Qué es lo que crees tú?",
                "Hmm, no estoy seguro. ¿Me das una pista o me lo explicas?"
            ]
        else:
            plantillas = [
                f"Coincido totalmente contigo. {sujeto.capitalize() if sujeto else 'Eso'} es algo de lo que se puede hablar mucho.",
                f"¡Tienes toda la razón! Es cierto que {sujeto if sujeto else 'eso'} es {adjetivo if adjetivo else 'muy interesante'}. ¿Qué es lo que más te gusta?",
                f"Estoy de acuerdo. A veces {sujeto if sujeto else 'las cosas'} son {adjetivo if adjetivo else 'así'}. ¿Por qué lo crees?",
                f"¡Exacto! Yo también pienso que {sujeto if sujeto else 'eso'} es {adjetivo if adjetivo else 'genial'}."
            ]
        
        return random.choice(plantillas)

    def guardar_desconocido(self, texto):
        if not RUTA_DESC.exists():
            with open(RUTA_DESC, "w", encoding="utf-8") as f:
                json.dump([], f)
        
        with open(RUTA_DESC, "r", encoding="utf-8") as f:
            desconocidos = json.load(f)
        
        frases_existentes = [d.get("frase_original", "").lower() for d in desconocidos if isinstance(d, dict)]
        
        if texto.lower() not in frases_existentes:
            doc = nlp(texto)
            palabras_clave = [token.text.lower() for token in doc if token.pos_ in ["NOUN", "PROPN", "ADJ", "VERB"] and len(token.text) > 3]
            
            if not palabras_clave:
                palabras_clave = [p.lower() for p in texto.split() if len(p) > 3]
            
            respuesta_propuesta = self.generar_respuesta_afirmativa(texto)

            registro = {
                "frase_original": texto,
                "palabras_clave": palabras_clave,
                "contexto": texto,
                "respuesta_propuesta": respuesta_propuesta
            }
            desconocidos.append(registro)
            
            with open(RUTA_DESC, "w", encoding="utf-8") as f:
                json.dump(desconocidos, f, ensure_ascii=False, indent=2)

    def responder(self, texto, historial):
        texto_lower = texto.lower()
        
        for palabra in PALABRAS_CRISIS:
            if palabra in texto_lower:
                enviar_alerta_crisis(texto)
                return random.choice(RESPUESTAS_CRISIS)
        
        if any(p in texto_lower for p in ["es un", "es una", "son los", "son las", "significa", "consiste en"]):

            palabras = texto.split()
            tema_aprendido = " ".join(palabras[:3]).lower() 
            
            with open(RUTA, "r", encoding="utf-8") as f:
                datos = json.load(f)
            
                "frases": [tema_aprendido],
                "respuestas": [f"Según lo que me contaste: {texto}"]
            }
            datos["temas"].append(nuevo_tema)
            
            with open(RUTA, "w", encoding="utf-8") as f:
                json.dump(datos, f, ensure_ascii=False, indent=2)
            
            return "¡Gracias por la explicación! La he guardado en mi memoria. ¿Hay algo más de lo que quieras hablar?"

        palabras_texto = texto_lower.split()
        for i, frase_json in enumerate(self.frases):
            if any(palabra in frase_json.split() for palabra in palabras_texto if len(palabra) > 3):
                tema = self.etiquetas[i]
                return self.obtener_respuesta_aleatoria(self.temas[tema]["respuestas"])

        contexto_reciente = ""
        if len(historial) >= 2:
            mensajes_usuario = [m["texto"] for m in historial if m["quien"] == "yo"]
            if len(mensajes_usuario) >= 2:
                contexto_reciente = " ".join(mensajes_usuario[-2:])

        if contexto_reciente:
            texto_con_contexto = f"{contexto_reciente} {texto}"
            tema, puntos = self.buscar(texto_con_contexto)
        else:
            tema, puntos = self.buscar(texto)

        if puntos < MINIMO:
            self.guardar_desconocido(texto)
            return self.obtener_respuesta_aleatoria(self.otras)
            
        return self.obtener_respuesta_aleatoria(self.temas[tema]["respuestas"])