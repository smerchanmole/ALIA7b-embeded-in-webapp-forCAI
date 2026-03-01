![Cabecera ALIA](headerAEAD.png)

# 🦁 ALIA 7B Instruct: Asistente Multilingüe Autonómico en Cloudera

![Cloudera AI](https://img.shields.io/badge/Cloudera-CML-orange?style=for-the-badge&logo=cloudera)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit)
![PyTorch](https://img.shields.io/badge/Framework-PyTorch-EE4C2C?style=for-the-badge&logo=pytorch)
![ALIA](https://img.shields.io/badge/Model-ALIA_7B-blue?style=for-the-badge)

Esta aplicación implementa un asistente virtual y traductor experto basado en el modelo **ALIA 7B Instruct**, optimizado para lenguas cooficiales de España (Español, Catalán, Valenciano, Euskera, Gallego y Bable). Todo el entorno se ejecuta de forma segura y privada dentro de la plataforma **Cloudera Machine Learning (CML)**.

---

## 🧠 Sobre el Modelo ALIA
El proyecto utiliza los pesos de **Salamandra / ALIA 7B Instruct**, un modelo de lenguaje de última generación entrenado específicamente para el multilingüismo ibérico. 
* **Desarrollo**: Creado por el **Barcelona Supercomputing Center (BSC-CNS)**.
* **Iniciativa**: Forma parte del proyecto ALIA impulsado por el Gobierno de España.
* **Capacidades**: Traducción *zero-shot* de alta precisión, seguimiento de instrucciones complejas y contexto cultural adaptado.

---

## 📂 Estructura del Proyecto

El repositorio sigue una arquitectura modular optimizada para CML:

* 📄 **`app_alia.py`**: El corazón de la aplicación. Contiene la interfaz de Streamlit, la lógica del Prompt Engineering (incluyendo inyección de contexto para forzar el idioma) y la llamada al motor de inferencia en la GPU.
* 📄 **`launcher.py`**: Script de inicialización o *entry point*. Le indica al motor de Cloudera cómo levantar Streamlit en el puerto correcto (`$CDSW_APP_PORT`) de forma transparente.
* 🖼️ **`headerAEAD.png`**: Recurso gráfico para la cabecera de la interfaz de usuario.
* 📦 **`requirements.txt`**: Listado de dependencias exactas (`streamlit`, `torch`, `transformers`, `accelerate`) para garantizar la reproducibilidad del entorno.

---

## ⚙️ Requisitos de Hardware (Resource Profile)

Para cargar un modelo LLM de 7 billones de parámetros en bfloat16, el hardware no es negociable. **Es crítico asignar la memoria RAM correcta para evitar que el sistema operativo mate el proceso (OOMKill) antes de que llegue a la GPU.**

Recomendación mínima para el despliegue en CML:
* **GPU**: Mínimo 1x NVIDIA A10 (24GB VRAM) o equivalente.
* **RAM (Memoria)**: **16 GB o 24 GB** *(Obligatorio para el pico de carga inicial).*
* **vCPU**: 4 Cores.

---

## 🚀 Guía de Despliegue en CML (Application)

Sigue estos pasos para levantar la interfaz web interactiva en Cloudera:

1. **Crear la Aplicación**:
   * En tu proyecto de CML, ve a la sección **Applications** en el menú izquierdo.
   * Haz clic en **New Application**.
2. **Configuración Básica**:
   * **Name**: `ALIA 7B - Multi-idioma`
   * **Subdomain**: `alia-app` (o el que prefieras).
   * **Script**: Selecciona `launcher.py` (¡Importante! No selecciones `app_alia.py` aquí).
3. **Selección de Entorno**:
   * **Resource Profile**: Selecciona el perfil que cumpla con los requisitos (ej. 4 vCPU, 16GB Mem, 1 GPU).
4. **Variables de Entorno (El Truco del Rendimiento)**:
   * Añade la variable `HF_HOME` con el valor `/home/cdsw/.cache/huggingface`. Esto asegura que los 14GB del modelo se guarden en el almacenamiento persistente y la app arranque en segundos tras la primera ejecución.
5. **Lanzar**:
   * Haz clic en **Create Application**. CML instalará los requerimientos automáticamente (silenciados en el código para no saturar los logs) y expondrá la URL web.

---

## 💡 Uso Avanzado (Prompt Engineering)

La aplicación incluye técnicas de **Atención Inyectada**. Si se selecciona un idioma destino diferente al de entrada, el código adjunta dinámicamente una instrucción estricta e invisible al final del *prompt* del usuario (`user_input`). Esto fuerza a la red neuronal a respetar el idioma de salida (por ejemplo, al pedir "Resume el Quijote" pero exigiendo la salida en Catalán), anulando el sesgo del idioma original.

---
*Implementado con ❤️ sobre Cloudera AI por smerchan.*