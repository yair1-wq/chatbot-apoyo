import json
import random
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

RUTA = Path(__file__).parent.parent / "data" / "conocimiento_bot.json"
MINIMO = 0.40
class Cerebro:
    def __init__(self):
        with open(RUTA, encoding="utf-8") as archivo:
            datos = json.load(archivo)
        self.temas = datos["temas"]
        self.otras = datos["otras"]
        self.frases = []
        self.dueños = []
        for numero, tema in enumerate(self.temas):
            for frase in tema["frases"]:
                self.frases.append(frase)
                self.dueños.append(numero)
        self.vector = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(2, 4), strip_accents="unicode"
        )
        self.matriz = self.vector.fit_transform(self.frases)

    def buscar(self, texto):
        nuevo = self.vector.transform([texto])
        parecidos = cosine_similarity(nuevo, self.matriz)[0]
        mejor = parecidos.argmax()
        return self.dueños[mejor], parecidos[mejor]

    def responder(self, texto):
        tema, puntos = self.buscar(texto)
        if puntos < MINIMO:
            return random.choice(self.otras)
        return random.choice(self.temas[tema]["respuestas"])