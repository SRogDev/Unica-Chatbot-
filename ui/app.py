"""Frontend Streamlit para Chatbot UNICA."""

import os

import requests
import streamlit as st
from requests.exceptions import RequestException

# Configuración de la página
st.set_page_config(
    page_title="Chatbot UNICA",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# API base URL (desde variable de entorno o default)
API_URL = os.getenv("FASTAPI_URL", "http://localhost:8000")

# CSS personalizado — establece color principal (verde oscuro) para botones y estilos de mensajes
st.markdown(
    """
    <style>
    :root {
        --unica-green: #0b5e20; /* verde oscuro UNICA */
        --unica-green-contrast: #ffffff;
    }
    .main {
        padding: 2rem;
    }
    .stChatMessage {
        background-color: #f0f2f6;
        border-radius: 0.5rem;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    /* Botones principales */
    div.stButton > button, .stButton>button {
        background-color: var(--unica-green) !important;
        color: var(--unica-green-contrast) !important;
        border: none !important;
        box-shadow: none !important;
        padding: 0.5rem 0.75rem !important;
        border-radius: 0.5rem !important;
    }
    /* Feedback buttons (más pequeños) */
    .stButton>button[title], .feedback-buttons button {
        background-color: #0f6a27 !important;
        color: var(--unica-green-contrast) !important;
        padding: 0.35rem 0.5rem !important;
        border-radius: 0.35rem !important;
    }
    /* Links de fuentes */
    .source-link {
        display: inline-block;
        background-color: #eaf6ec;
        border-left: 3px solid var(--unica-green);
        padding: 0.5rem;
        margin: 0.25rem 0;
        border-radius: 0.25rem;
    }
    /* Ajustes de contraste para texto dentro de botones */
    div.stButton > button:hover, .stButton>button:hover {
        filter: brightness(0.95) !important;
        transform: translateY(-1px);
    }
    /* Asegurar que inputs y textos tengan buen contraste */
    .stTextInput>div>div>input, textarea {
        border-radius: 0.35rem !important;
        padding: 0.5rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_session_state():
    """Inicializa el estado de sesión."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "query_history" not in st.session_state:
        st.session_state.query_history = {}


def health_check() -> bool:
    """Verifica que FastAPI esté disponible."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200
    except RequestException:
        return False


def send_query(pregunta: str) -> dict:
    """
    Envía una pregunta al backend FastAPI.

    Args:
        pregunta: Pregunta del usuario

    Returns:
        Respuesta del backend
    """
    try:
        response = requests.post(f"{API_URL}/api/chat", json={"pregunta": pregunta}, timeout=30)
        response.raise_for_status()
        return response.json()
    except RequestException:
        return {
            "respuesta": (
                "No pude comunicarme con el backend en este momento. "
                "Revisa que FastAPI esté corriendo y vuelve a intentarlo."
            ),
            "fuentes": [],
            "id_consulta": None,
        }


def submit_feedback(id_consulta: int, feedback: str) -> bool:
    """
    Envía feedback al backend.

    Args:
        id_consulta: ID de la consulta
        feedback: Tipo de feedback (positivo, negativo, neutral)

    Returns:
        True si fue exitoso
    """
    try:
        response = requests.post(
            f"{API_URL}/api/chat/feedback", json={"id_consulta": id_consulta, "feedback": feedback}, timeout=5
        )
        return response.status_code == 200
    except RequestException:
        return False


def render_sidebar():
    """Renderiza la barra lateral."""
    with st.sidebar:
        st.title("🎓 UNICA Chatbot")
        st.markdown("---")

        # Botón Nueva Conversación
        if st.button("🔄 Nueva Conversación", use_container_width=True):
            st.session_state.messages = []
            st.session_state.query_history = {}
            st.rerun()

        st.markdown("---")

        # Tema
        st.radio("Tema", ("Light", "Dark"), horizontal=True)

        st.markdown("---")
        st.markdown(
            """
        ### Acerca de
        Chatbot RAG de la Universidad UNICA.
        
        **v0.1.0**
        
        [Documentación](https://docs.example.com)
        """
        )


def render_chat_messages():
    """Renderiza el historial de mensajes."""
    for i, message in enumerate(st.session_state.messages):
        with st.chat_message(message["role"], avatar="🤖" if message["role"] == "assistant" else "👤"):
            st.markdown(message["content"])

            # Si es un mensaje del asistente, mostrar fuentes y feedback
            if message["role"] == "assistant" and message.get("id_consulta"):
                message_key = f"msg_{i}"

                # Mostrar fuentes
                if message.get("fuentes"):
                    st.markdown("**📚 Fuentes:**")
                    for fuente in message["fuentes"]:
                        st.markdown(f"- [{fuente}]({fuente})")

                # Botones de feedback
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("👍", key=f"{message_key}_pos"):
                        if submit_feedback(message["id_consulta"], "positivo"):
                            st.success("Feedback registrado", icon="✓")

                with col2:
                    if st.button("👎", key=f"{message_key}_neg"):
                        if submit_feedback(message["id_consulta"], "negativo"):
                            st.success("Feedback registrado", icon="✓")

                with col3:
                    if st.button("😐", key=f"{message_key}_neutral"):
                        if submit_feedback(message["id_consulta"], "neutral"):
                            st.success("Feedback registrado", icon="✓")


def main():
    """Función principal de la app."""
    init_session_state()

    # Header
    st.title("🤖 Asistente Virtual UNICA")
    st.markdown("Haz preguntas sobre la Universidad UNICA y obtén respuestas basadas en nuestro contenido.")

    # Validar conexión con API
    if not health_check():
        st.error("⚠️ El servidor no está disponible.")
        st.info("Asegúrate de que FastAPI esté corriendo en http://localhost:8000.")
        st.code("uvicorn main:app --reload", language="bash")
        st.warning(
            "La interfaz puede abrirse, pero las consultas no funcionarán hasta que el backend esté activo."
        )

    render_sidebar()

    # Area principal
    st.markdown("---")

    # Renderizar mensajes
    render_chat_messages()

    # Input del usuario
    st.markdown("---")
    col1, col2 = st.columns([0.9, 0.1])

    with col1:
        pregunta = st.text_input("Escribe tu pregunta aquí...", key="user_input", placeholder="¿Cuáles son los programas de la UNICA?")

    with col2:
        enviar = st.button("📤 Enviar", use_container_width=True)

    # Procesar pregunta
    if enviar and pregunta:
        # Agregar pregunta al historial
        st.session_state.messages.append({"role": "user", "content": pregunta})

        # Mostrar indicador de carga
        with st.spinner("🔄 Procesando tu pregunta..."):
            response = send_query(pregunta)

        respuesta_texto = response.get("respuesta", "No pude generar una respuesta.")
        if not response.get("id_consulta"):
            respuesta_texto = (
                respuesta_texto
                + "\n\nSi el problema persiste, puede que no haya embeddings cargados o que Ollama no esté listo."
            )

        # Agregar respuesta
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": respuesta_texto,
                "fuentes": response.get("fuentes", []),
                "id_consulta": response.get("id_consulta"),
            }
        )

        st.rerun()


if __name__ == "__main__":
    main()
