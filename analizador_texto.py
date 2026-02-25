"""
Analizador de Texto con Estructuras Básicas
Usa: Strings, Sets, Dicts, Excepciones, Funciones y Clases (OOP).
Python 3.12+. Sin librerías externas de NLP.
"""

import re
from pathlib import Path


# --- Normalización (Strings) ---

def normalize_text(text: str) -> str:
    """
    Normaliza el texto: minúsculas, sin espacios extra, sin puntuación común.
    """
    if not text or not text.strip():
        return ""
    # Minúsculas
    text = text.lower().strip()
    # Eliminar puntuación: .,;:!?()[]{}"'
    puntuacion = ".,;:!?()[]{}'\""
    for char in puntuacion:
        text = text.replace(char, " ")
    # Eliminar espacios extra y colapsar a un solo espacio
    text = re.sub(r"\s+", " ", text).strip()
    return text


# --- Tokenización (list[str], dict, set) ---

def tokenize(text: str) -> list[str]:
    """
    Divide el texto normalizado en tokens (palabras).
    Retorna lista de strings; los conteos y únicos se calculan aparte.
    """
    if not text or not text.strip():
        return []
    return text.split()


def compute_stats(tokens: list[str]) -> dict:
    """
    Usa dict para conteos y set para únicos.
    Retorna diccionario con: total, unicos, conteos, longitudes, etc.
    """
    if not tokens:
        return {
            "total": 0,
            "unicos": 0,
            "conteos": {},
            "longitud_promedio": 0.0,
            "palabras_mas_largas": [],
            "palabras_mas_cortas": [],
        }
    # Conteos con dict
    conteos: dict[str, int] = {}
    for t in tokens:
        conteos[t] = conteos.get(t, 0) + 1
    # Únicos con set
    unicos: set[str] = set(tokens)
    total = len(tokens)
    longitudes = [len(t) for t in tokens]
    longitud_promedio = sum(longitudes) / len(longitudes) if longitudes else 0.0
    min_len = min(longitudes)
    max_len = max(longitudes)
    palabras_mas_cortas = [t for t in unicos if len(t) == min_len]
    palabras_mas_largas = [t for t in unicos if len(t) == max_len]
    return {
        "total": total,
        "unicos": len(unicos),
        "conteos": conteos,
        "longitud_promedio": round(longitud_promedio, 2),
        "palabras_mas_largas": sorted(palabras_mas_largas),
        "palabras_mas_cortas": sorted(palabras_mas_cortas),
    }


def top_n_tokens(conteos: dict[str, int], n: int = 10) -> list[tuple[str, int]]:
    """Top N tokens más frecuentes (token, count). Desempate por orden alfabético."""
    if not conteos:
        return []
    ordenados = sorted(
        conteos.items(),
        key=lambda x: (-x[1], x[0]),
    )
    return ordenados[:n]


# --- Clase principal (OOP) ---

class TextAnalyzer:
    """
    Encapsula el análisis de un texto: original, normalizado, tokens y métricas.
    Responsabilidad: cargar texto, analizar, generar reporte y responder consultas.
    """

    MARCA_FIN_CONSOLA = "END"

    def __init__(self):
        self._texto_original: str = ""
        self._texto_normalizado: str = ""
        self._tokens: list[str] = []
        self._stats: dict = {}

    @property
    def texto_original(self) -> str:
        return self._texto_original

    @property
    def texto_normalizado(self) -> str:
        return self._texto_normalizado

    @property
    def tokens(self) -> list[str]:
        return self._tokens.copy()

    @property
    def stats(self) -> dict:
        return self._stats.copy()

    def load_from_file(self, ruta: str) -> None:
        """
        Carga texto desde un archivo .txt.
        Lanza excepciones controladas: FileNotFoundError, OSError, ValueError (vacío).
        """
        path = Path(ruta)
        if not path.exists():
            raise FileNotFoundError(f"Archivo no encontrado: {ruta}")
        if not path.is_file():
            raise OSError(f"La ruta no es un archivo válido: {ruta}")
        try:
            contenido = path.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            raise OSError(f"Error de lectura del archivo: {e}") from e
        texto = contenido.strip()
        if not texto:
            raise ValueError("El archivo está vacío o solo contiene espacios.")
        self._texto_original = contenido
        self._aplicar_analisis()

    def load_from_console(self, lineas: list[str]) -> None:
        """
        Carga texto desde una lista de líneas (consola).
        Se espera que la última línea sea la marca de fin (ej. END).
        """
        # Unir líneas y quitar la marca de fin si está
        texto = "\n".join(lineas).strip()
        if self.MARCA_FIN_CONSOLA:
            if texto.endswith(self.MARCA_FIN_CONSOLA):
                texto = texto[: -len(self.MARCA_FIN_CONSOLA)].strip()
            # Por si END está en su propia línea
            if texto.endswith("\n" + self.MARCA_FIN_CONSOLA):
                texto = texto[: -(len(self.MARCA_FIN_CONSOLA) + 1)].strip()
        if not texto:
            raise ValueError("El texto ingresado está vacío.")
        self._texto_original = texto
        self._aplicar_analisis()

    def _aplicar_analisis(self) -> None:
        """Interno: normaliza, tokeniza y calcula estadísticas."""
        self._texto_normalizado = normalize_text(self._texto_original)
        self._tokens = tokenize(self._texto_normalizado)
        self._stats = compute_stats(self._tokens)

    def analyze(self) -> None:
        """
        Ejecuta el análisis (normalización, tokenización, estadísticas).
        Si ya se cargó texto con load_from_file o load_from_console, re-ejecuta.
        """
        if not self._texto_original:
            raise ValueError("No hay texto cargado. Use load_from_file o load_from_console.")
        self._aplicar_analisis()

    def report(self) -> str:
        """
        Genera el reporte con: total tokens, únicos, top 10, longitud promedio,
        palabra más larga y más corta (todas si hay empates).
        """
        s = self._stats
        if s["total"] == 0:
            return "No hay tokens para reportar (texto vacío o solo puntuación)."
        lineas = [
            "========== REPORTE DE ANÁLISIS ==========",
            f"Total de tokens: {s['total']}",
            f"Tokens únicos: {s['unicos']}",
            f"Longitud promedio de palabra: {s['longitud_promedio']}",
            "",
            "Top 10 tokens más frecuentes:",
        ]
        for token, count in top_n_tokens(s["conteos"], 10):
            lineas.append(f"  {token!r}: {count}")
        lineas.extend([
            "",
            f"Palabra(s) más larga(s): {s['palabras_mas_largas']}",
            f"Palabra(s) más corta(s): {s['palabras_mas_cortas']}",
            "==========================================",
        ])
        return "\n".join(lineas)

    def query(self, word: str) -> str:
        """
        Consulta una palabra: frecuencia, porcentaje, y si es "rara" (frecuencia=1)
        o "común" (frecuencia >= 5). Umbral común >= 5 justificado: palabras
        que aparecen 5+ veces suelen ser centrales en el texto.
        """
        if not word or not word.strip():
            return "No se ingresó ninguna palabra."
        palabra = normalize_text(word).strip()
        if not palabra:
            return "Después de normalizar, la entrada está vacía."
        # Una palabra normalizada puede ser varios tokens; aquí consultamos por token
        tokens_de_entrada = tokenize(palabra)
        if len(tokens_de_entrada) != 1:
            # Si el usuario puso varias palabras, usamos la primera
            palabra = tokens_de_entrada[0] if tokens_de_entrada else ""
        if not palabra:
            return "No se pudo obtener un token válido."
        conteos = self._stats.get("conteos", {})
        total = self._stats.get("total", 0)
        freq = conteos.get(palabra, 0)
        if total == 0:
            porcentaje = 0.0
        else:
            porcentaje = round(100 * freq / total, 2)
        msg = f"Frecuencia: {freq} | Porcentaje: {porcentaje}%"
        if freq == 0:
            msg += " | (no aparece en el texto)"
        elif freq == 1:
            msg += " | Clasificación: rara (frecuencia = 1)"
        elif freq >= 5:
            msg += " | Clasificación: común (frecuencia ≥ 5)"
        else:
            msg += " | Clasificación: frecuencia media (entre 2 y 4)"
        return msg


# --- Entrada/Salida y flujo principal ---

def leer_desde_archivo() -> str:
    """Pide ruta al usuario y lee el archivo. Lanza en caso de error."""
    ruta = input("Ingrese la ruta del archivo .txt: ").strip()
    if not ruta:
        raise ValueError("Ruta vacía.")
    return ruta


def leer_desde_consola() -> list[str]:
    """Lee líneas hasta que el usuario escriba END."""
    print(f"Ingrese el texto y finalice con una línea que contenga solo: {TextAnalyzer.MARCA_FIN_CONSOLA}")
    lineas = []
    while True:
        linea = input()
        if linea.strip() == TextAnalyzer.MARCA_FIN_CONSOLA:
            break
        lineas.append(linea)
    return lineas


def main() -> None:
    print("Analizador de Texto")
    print("1) Modo archivo - leer desde .txt")
    print("2) Modo consola - pegar texto (terminar con END)")
    opcion = input("Elija 1 o 2: ").strip()

    analyzer = TextAnalyzer()

    try:
        if opcion == "1":
            ruta = leer_desde_archivo()
            analyzer.load_from_file(ruta)
        elif opcion == "2":
            lineas = leer_desde_consola()
            analyzer.load_from_console(lineas)
        else:
            print("Opción no válida. Debe ser 1 o 2.")
            return
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return
    except OSError as e:
        print(f"Error de ruta/lectura: {e}")
        return
    except ValueError as e:
        print(f"Error: {e}")
        return

    # Mostrar texto normalizado (ejemplo: "Hola, Mundo!! Python 3." -> "hola mundo python 3")
    print("Texto normalizado:", analyzer.texto_normalizado)
    print()

    print(analyzer.report())

    # Consultas interactivas
    print("\n--- Consultas (ingrese una palabra; 'exit' para salir) ---")
    while True:
        palabra = input("Palabra: ").strip()
        if palabra.lower() == "exit":
            print("Hasta luego.")
            break
        print(analyzer.query(palabra))


if __name__ == "__main__":
    main()
