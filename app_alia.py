import os
# Ejecuta el comando y devuelve el código de retorno.
# Silenciamos la salida para mantener limpio el log de CML
os.system("pip install -r requirements.txt > /dev/null 2>&1")

import streamlit as st
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from datetime import datetime

# Configuración de la página (Debe ser el primer comando de Streamlit)
st.set_page_config(page_title="ALIA 7B - Cloudera AI", layout="wide")

# --- CABECERA E IMAGEN ---
try:
    # Ajusta use_container_width=True para que se adapte al ancho de la pantalla
    st.image("headerAEAD.png", use_container_width=True)
except Exception:
    st.warning("⚠️ No se encontró la imagen 'headerAEAD.png'. Asegúrate de que está en la misma carpeta que este script.")

# --- CARGA DEL MODELO (CACHEADO) ---
@st.cache_resource
def load_model():
    model_id = "BSC-LT/salamandra-7b-instruct"
    st.write(f"⏳ Cargando modelo {model_id} en memoria... (esto toma un momento)")
    
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        device_map="auto",
        torch_dtype=torch.bfloat16
    )
    return tokenizer, model

tokenizer, model = load_model()

# --- INTERFAZ SIDEBAR ---
st.title("🤖 ALIA 7B Instruct - Multi-idioma")
st.markdown("Prototipo avanzado sobre **Cloudera Machine Learning (CML)**")

with st.sidebar:
    st.header("Configuración")
    mode = st.radio("Selecciona el modo:", ["Responder Preguntas", "Traducir"])
    
    idiomas = ["Español", "Catalán", "Valenciano", "Euskera", "Gallego", "Bable"]
    
    src_lang = st.selectbox("Idioma de entrada (Origen):", idiomas)
    target_lang = st.selectbox("Idioma de salida (Destino):", idiomas)
    
    max_tokens = st.slider("Longitud máxima de respuesta:", 50, 1000, 256)

# --- LÓGICA DE PROMPT (ChatML) ---
def generate_alia_response(user_input, mode, src, target):
    date_string = datetime.today().strftime('%Y-%m-%d')
    
    # 1. Definimos el rol del sistema según el modo
    if mode == "Traducir":
        system_content = f"Eres un traductor experto. Traduce el texto del {src} al {target}. Devuelve solo la traducción, sin explicaciones adicionales."
        texto_final = user_input # En traducción pura no solemos necesitar la inyección oculta
    else:
        # PROMPT MEJORADO para Asistente
        system_content = (
            f"Eres un asistente virtual experto. El usuario te hará una pregunta o comentario en {src}. "
            f"Debes entender su intención y responder de forma clara, concisa y EXCLUSIVAMENTE en {target}. "
            f"No respondas en {src} bajo ninguna circunstancia, usa solo {target}."
        )
        
        # INYECCIÓN OCULTA: Pegamos una instrucción al final del texto del usuario
        if src != target:
            texto_final = f"{user_input}\n\n(Instrucción interna obligatoria: Escribe tu respuesta estrictamente en {target})."
        else:
            texto_final = user_input

    messages = [
        {"role": "system", "content": system_content},
        {"role": "user", "content": texto_final}
    ]

    # 2. Aplicamos el template específico del modelo
    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
        date_string=date_string
    )

    inputs = tokenizer.encode(prompt, add_special_tokens=False, return_tensors="pt").to(model.device)
    
    # 3. Generación
    with st.spinner("Generando respuesta..."):
        outputs = model.generate(
            input_ids=inputs,
            max_new_tokens=max_tokens,
            do_sample=True,
            temperature=0.7,
            top_p=0.9
        )
    
    decoded = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    # 4. Limpiamos la salida para mostrar solo lo que generó el asistente
    return decoded.split("assistant\n")[-1].strip()

# --- CUERPO PRINCIPAL ---
user_text = st.text_area("Escribe tu texto aquí:", placeholder="Ej: Hazme un resumen del Quijote...")

if st.button("🚀 Ejecutar"):
    if user_text.strip() == "":
        st.warning("Por favor, introduce algún texto.")
    else:
        # Confirmación visual instantánea antes de procesar el modelo
        st.info(f"🌐 **Configuración activa:** Se ha establecido el origen del lenguaje en `{src_lang}` y la respuesta en `{target_lang}`. Modo: `{mode}`")
        
        # Llamada a la función
        resultado = generate_alia_response(user_text, mode, src_lang, target_lang)
        
        # Mostramos el resultado
        st.subheader("Resultado:")
        st.success(resultado)

# Pie de página informativo para Cloudera
st.info("Nota: Esta aplicación corre localmente en un motor de CML utilizando la memoria del contenedor, si esta no es suficiente hará swap a disco y se ralentizara bastante, ten paciencia o coge mas RAM ;-)")