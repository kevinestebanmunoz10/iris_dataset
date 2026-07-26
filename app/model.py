"""
model.py — Capa de logica de negocio.

Responsabilidad unica (alta cohesion): cargar el modelo de red neuronal
entrenado en la Actividad 1 (formato Keras .h5), validar las medidas
ingresadas por el usuario y traducir la salida del modelo a un resultado
de dominio (especie + confianza).

Este modulo no importa Tkinter ni sabe nada de la interfaz grafica
(bajo acoplamiento): podria reutilizarse desde una CLI, una API web o
pruebas automatizadas sin modificar una sola linea.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# Excepciones propias del dominio
# ---------------------------------------------------------------------------
# Definirlas aqui evita que la UI dependa de excepciones internas de
# TensorFlow o de conversiones numericas; solo necesita conocer estas dos.


class ModelLoadError(Exception):
    """Se lanza cuando el modelo entrenado no pudo cargarse desde disco."""


class InvalidInputError(Exception):
    """Se lanza cuando una medida ingresada por el usuario no es valida."""


# ---------------------------------------------------------------------------
# Resultado de una prediccion
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PredictionResult:
    """Resultado inmutable de una prediccion de clasificacion de Iris."""

    especie: str
    confianza: float
    probabilidades: dict[str, float]


# ---------------------------------------------------------------------------
# Validacion de entradas
# ---------------------------------------------------------------------------

MIN_VALOR_CM = 0.0
MAX_VALOR_CM = 30.0


def validar_medida(valor_texto: str, nombre_campo: str) -> float:
    """
    Convierte y valida una medida ingresada como texto.

    Args:
        valor_texto: texto ingresado por el usuario en el campo.
        nombre_campo: nombre descriptivo del campo (para el mensaje de error).

    Returns:
        El valor convertido a float.

    Raises:
        InvalidInputError: si el texto esta vacio, no es numerico, o esta
            fuera del rango biologicamente razonable para el dataset Iris.
    """
    texto_limpio = (valor_texto or "").strip().replace(",", ".")

    if not texto_limpio:
        raise InvalidInputError(f"El campo '{nombre_campo}' no puede estar vacio.")

    try:
        valor = float(texto_limpio)
    except ValueError as exc:
        raise InvalidInputError(
            f"El campo '{nombre_campo}' debe ser un numero valido (ej: 5.1)."
        ) from exc

    if not (MIN_VALOR_CM <= valor <= MAX_VALOR_CM):
        raise InvalidInputError(
            f"El campo '{nombre_campo}' debe estar entre "
            f"{MIN_VALOR_CM} y {MAX_VALOR_CM} cm."
        )

    return valor


# ---------------------------------------------------------------------------
# Clase principal: envoltorio del modelo entrenado
# ---------------------------------------------------------------------------


class IrisClassifier:
    """
    Envuelve el modelo Keras (.h5) entrenado en la Actividad 1 para
    clasificar flores Iris a partir de sus 4 medidas morfologicas.

    El modelo espera las 4 features en este orden exacto (estandar del
    dataset Iris de scikit-learn):
        [largo_sepalo, ancho_sepalo, largo_petalo, ancho_petalo]
    """

    NOMBRES_CLASES: tuple[str, str, str] = ("setosa", "versicolor", "virginica")

    def __init__(self, ruta_modelo: str | Path):
        self._ruta_modelo = Path(ruta_modelo)
        self._modelo = None  # carga perezosa (lazy loading)

    def cargar(self) -> None:
        """Carga el modelo entrenado desde disco."""
        if not self._ruta_modelo.exists():
            raise ModelLoadError(
                f"No se encontro el archivo del modelo en: {self._ruta_modelo}"
            )

        try:
            # Import diferido: evita pagar el costo de importar TensorFlow
            # si esta clase llega a usarse en un contexto donde no se
            # necesita (ej. pruebas de validar_medida()).
            import tensorflow as tf

            self._modelo = tf.keras.models.load_model(str(self._ruta_modelo))
        except Exception as exc:  # noqa: BLE001 - se traduce a excepcion propia
            raise ModelLoadError(f"No fue posible cargar el modelo: {exc}") from exc

    @property
    def esta_cargado(self) -> bool:
        return self._modelo is not None

    def predecir(
        self,
        largo_sepalo: float,
        ancho_sepalo: float,
        largo_petalo: float,
        ancho_petalo: float,
    ) -> PredictionResult:
        """Predice la especie de Iris a partir de las 4 medidas (en cm)."""
        if not self.esta_cargado:
            raise ModelLoadError(
                "El modelo no ha sido cargado. Llame a cargar() antes de predecir()."
            )

        entrada = np.array(
            [[largo_sepalo, ancho_sepalo, largo_petalo, ancho_petalo]],
            dtype=np.float32,
        )

        probabilidades = self._modelo.predict(entrada, verbose=0)[0]
        indice_predicho = int(np.argmax(probabilidades))

        return PredictionResult(
            especie=self.NOMBRES_CLASES[indice_predicho],
            confianza=float(probabilidades[indice_predicho]),
            probabilidades={
                nombre: float(prob)
                for nombre, prob in zip(self.NOMBRES_CLASES, probabilidades)
            },
        )

    def predecir_desde_texto(
        self,
        largo_sepalo_txt: str,
        ancho_sepalo_txt: str,
        largo_petalo_txt: str,
        ancho_petalo_txt: str,
    ) -> PredictionResult:
        """
        Valida las 4 entradas de texto del formulario y, si son correctas,
        realiza la prediccion. Punto de entrada unico que usa la UI.
        """
        largo_sepalo = validar_medida(largo_sepalo_txt, "Largo del sepalo")
        ancho_sepalo = validar_medida(ancho_sepalo_txt, "Ancho del sepalo")
        largo_petalo = validar_medida(largo_petalo_txt, "Largo del petalo")
        ancho_petalo = validar_medida(ancho_petalo_txt, "Ancho del petalo")

        return self.predecir(largo_sepalo, ancho_sepalo, largo_petalo, ancho_petalo)
