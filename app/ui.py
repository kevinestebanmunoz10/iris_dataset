"""
ui.py — Interfaz grafica con Tkinter.

Responsabilidad unica (alta cohesion): construir la ventana, capturar
los datos ingresados por el usuario y mostrar el resultado. Toda la
logica de validacion y prediccion vive en model.py; esta clase solo la
invoca a traves de IrisClassifier.predecir_desde_texto(), lo que
mantiene bajo acoplamiento entre la UI y la logica de negocio.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from app.model import IrisClassifier, InvalidInputError, ModelLoadError, PredictionResult

TITULO_APP = "Clasificador de Iris"
COLOR_FONDO = "#f4f6f5"
COLOR_ACENTO = "#2e7d32"


class MainWindow(tk.Tk):
    """Ventana principal de la aplicacion de clasificacion de Iris."""

    def __init__(self, clasificador: IrisClassifier):
        super().__init__()
        self._clasificador = clasificador

        self.title(TITULO_APP)
        self.geometry("420x480")
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO)

        self._var_largo_sepalo = tk.StringVar()
        self._var_ancho_sepalo = tk.StringVar()
        self._var_largo_petalo = tk.StringVar()
        self._var_ancho_petalo = tk.StringVar()

        self._construir_widgets()

    # ------------------------------------------------------------------
    # Construccion de la interfaz
    # ------------------------------------------------------------------
    def _construir_widgets(self) -> None:
        contenedor = tk.Frame(self, bg=COLOR_FONDO, padx=24, pady=20)
        contenedor.pack(fill="both", expand=True)

        tk.Label(
            contenedor,
            text="Clasificador de especies Iris",
            font=("Segoe UI", 15, "bold"),
            bg=COLOR_FONDO,
            fg="#1b1b1b",
        ).pack(pady=(0, 4))

        tk.Label(
            contenedor,
            text="Ingrese las medidas de la flor (en centimetros)",
            font=("Segoe UI", 9),
            bg=COLOR_FONDO,
            fg="#555555",
        ).pack(pady=(0, 16))

        formulario = tk.Frame(contenedor, bg=COLOR_FONDO)
        formulario.pack(fill="x")

        self._agregar_campo(formulario, "Largo del sepalo:", self._var_largo_sepalo, 0)
        self._agregar_campo(formulario, "Ancho del sepalo:", self._var_ancho_sepalo, 1)
        self._agregar_campo(formulario, "Largo del petalo:", self._var_largo_petalo, 2)
        self._agregar_campo(formulario, "Ancho del petalo:", self._var_ancho_petalo, 3)

        formulario.columnconfigure(1, weight=1)

        tk.Button(
            contenedor,
            text="Clasificar",
            font=("Segoe UI", 11, "bold"),
            bg=COLOR_ACENTO,
            fg="white",
            activebackground="#256428",
            activeforeground="white",
            relief="flat",
            padx=12,
            pady=8,
            command=self._on_clasificar,
        ).pack(pady=(20, 10), fill="x")

        tk.Button(
            contenedor,
            text="Limpiar",
            font=("Segoe UI", 9),
            bg="#e0e0e0",
            relief="flat",
            command=self._limpiar_formulario,
        ).pack(fill="x")

        ttk.Separator(contenedor, orient="horizontal").pack(fill="x", pady=16)

        self._label_resultado = tk.Label(
            contenedor,
            text="Resultado: -",
            font=("Segoe UI", 13, "bold"),
            bg=COLOR_FONDO,
            fg=COLOR_ACENTO,
        )
        self._label_resultado.pack(pady=(0, 6))

        self._label_probabilidades = tk.Label(
            contenedor,
            text="",
            font=("Consolas", 9),
            bg=COLOR_FONDO,
            fg="#333333",
            justify="left",
        )
        self._label_probabilidades.pack()

    def _agregar_campo(
        self, padre: tk.Frame, etiqueta: str, variable: tk.StringVar, fila: int
    ) -> None:
        tk.Label(
            padre, text=etiqueta, bg=COLOR_FONDO, font=("Segoe UI", 10), anchor="w"
        ).grid(row=fila, column=0, sticky="w", pady=6)

        tk.Entry(
            padre, textvariable=variable, font=("Segoe UI", 10), relief="solid", bd=1
        ).grid(row=fila, column=1, sticky="ew", padx=(10, 0), pady=6, ipady=3)

    # ------------------------------------------------------------------
    # Manejo de eventos
    # ------------------------------------------------------------------
    def _on_clasificar(self) -> None:
        try:
            resultado = self._clasificador.predecir_desde_texto(
                largo_sepalo_txt=self._var_largo_sepalo.get(),
                ancho_sepalo_txt=self._var_ancho_sepalo.get(),
                largo_petalo_txt=self._var_largo_petalo.get(),
                ancho_petalo_txt=self._var_ancho_petalo.get(),
            )
        except InvalidInputError as error:
            messagebox.showwarning("Dato invalido", str(error))
            return
        except ModelLoadError as error:
            messagebox.showerror("Error del modelo", str(error))
            return

        self._mostrar_resultado(resultado)

    def _mostrar_resultado(self, resultado: PredictionResult) -> None:
        self._label_resultado.config(
            text=f"Especie: {resultado.especie.capitalize()} "
            f"({resultado.confianza * 100:.1f}%)"
        )

        lineas = [
            f"  {especie:<12}{prob * 100:5.1f}%"
            for especie, prob in resultado.probabilidades.items()
        ]
        self._label_probabilidades.config(text="\n".join(lineas))

    def _limpiar_formulario(self) -> None:
        for variable in (
            self._var_largo_sepalo,
            self._var_ancho_sepalo,
            self._var_largo_petalo,
            self._var_ancho_petalo,
        ):
            variable.set("")
        self._label_resultado.config(text="Resultado: -")
        self._label_probabilidades.config(text="")
