# Clasificador de Iris (Tkinter + red neuronal Keras)

Aplicacion de escritorio local, escrita en Python con interfaz Tkinter, que
integra el modelo de red neuronal (`.h5`) entrenado en la Actividad 1 para
clasificar flores del dataset **Iris** en `setosa`, `versicolor` o
`virginica`, a partir de sus 4 medidas morfologicas.

## Estructura del proyecto

```
iris_app/
├── app/
│   ├── __init__.py     # Hace que 'app' sea un modulo Python
│   ├── model.py         # Logica: carga el .h5, valida entradas y predice
│   └── ui.py             # Interfaz grafica con Tkinter
├── models/
│   └── modelo_iris.h5    # Modelo entrenado en la Actividad 1
├── main.py                # Punto de entrada de la aplicacion
├── requirements.txt       # Lista de dependencias
└── README.md               # Documentacion del proyecto
```

## Arquitectura y buenas practicas

- **Alta cohesion**: `model.py` solo se ocupa de logica de negocio (cargar
  el modelo, validar datos, predecir); `ui.py` solo se ocupa de la
  interfaz grafica. `main.py` es el unico que conecta ambos.
- **Bajo acoplamiento**: `ui.py` nunca usa TensorFlow directamente; solo
  llama a `IrisClassifier.predecir_desde_texto(...)`. Se podria cambiar
  Tkinter por otra libreria de UI sin tocar `model.py`.
- **Manejo de errores propio del dominio**: `InvalidInputError` y
  `ModelLoadError` evitan que la UI dependa de excepciones internas de
  TensorFlow; se muestran como mensajes claros al usuario.
- **Baja dependencia**: solo 2 librerias externas (`tensorflow`, `numpy`).
  `tkinter` es parte de la libreria estandar de Python.
- **Orden de las 4 features del modelo** (estandar del dataset Iris de
  scikit-learn, sin normalizar):
  `[largo_sepalo, ancho_sepalo, largo_petalo, ancho_petalo]`.

## Requisitos previos

- Python 3.10 o superior.
- `pip` instalado.
- Tkinter disponible en el interprete (en Windows/macOS viene de fabrica;
  en Linux puede requerir `sudo apt install python3-tk`).

## Instalacion

```bash
python -m venv .venv
source .venv/bin/activate      # Linux / macOS
.venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

## Ejecucion

Desde la carpeta raiz del proyecto (`iris_app/`):

```bash
python main.py
```

Complete las 4 medidas en centimetros (ej. `5.1`, `3.5`, `1.4`, `0.2`) y
presione **Clasificar** para ver la especie predicha y la probabilidad de
cada clase.

## Licencia / uso

Proyecto academico realizado como actividad de formacion (SENA).
