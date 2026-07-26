"""
main.py — Punto de entrada de la aplicacion.

Unico responsable de "cablear" las piezas entre si: crea el
IrisClassifier, lo carga, y arranca la ventana principal.
"""

import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from app.model import IrisClassifier, ModelLoadError
from app.ui import MainWindow

RUTA_MODELO = Path(__file__).parent / "models" / "modelo_iris.h5"


def main() -> None:
    clasificador = IrisClassifier(RUTA_MODELO)

    try:
        clasificador.cargar()
    except ModelLoadError as error:
        raiz_temporal = tk.Tk()
        raiz_temporal.withdraw()
        messagebox.showerror("Error al iniciar", str(error))
        raiz_temporal.destroy()
        sys.exit(1)

    app = MainWindow(clasificador)
    app.mainloop()


if __name__ == "__main__":
    main()
