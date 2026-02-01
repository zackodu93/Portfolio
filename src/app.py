import os
import time
from typing import Generator, Optional, List, Dict, Any

import streamlit as st
from dotenv import load_dotenv

from agent import portfolio_agent
from agents import Runner

# Chargement des variables d'environnement
load_dotenv()

# ====================================================================
# CONFIGURATION GÉNÉRALE
# ====================================================================
st.set_page_config(
    page_title="Zackarie - Assistant IA",
    layout="wide"
)

AVATAR_USER = "👤"
AVATAR_BOT_PATH = "assets/Ma_photo.jpg"

QUESTIONS_BEFORE_CONTACT = 4

ICON_MAIL = "https://cdn-icons-png.flaticon.com/512/732/732200.png"
ICON_LINKEDIN = "https://cdn-icons-png.flaticon.com/512/3536/3536505.png"

# ====================================================================
# FONCTIONS UTILES
# ====================================================================
def query_agent(prompt: str) -> str:
    """Exécute une requête via l'agent RAG et retourne la réponse finale."""
    result = Runner.run_sync(starting_agent=portfolio_agent, input=prompt)
    return result.final_output

def incremental_display(text: str) -> Generator[str, None, None]:
    """Simule l'affichage progressif mot par mot."""
    for mot in text.split():
        yield mot + " "
        time.sleep(0.02)

def render_cv_button() -> str:
    """Renvoie le HTML pour télécharger le CV."""
    cv_file = "assets/CV Zackarie Nouchet - Stagiaire DATA Analyst.pdf"
    style_btn = (
        "display:inline-flex;align-items:center;justify-content:center;"
        "background-color:#eee8d1ff;color:#141413;border:1px solid #E8E6DC;"
        "border-radius:8px;padding:0.6rem 1.2rem;text-decoration:none;"
        "font-weight:600;margin-top:10px;"
    )
    icon_doc = "https://cdn-icons-png.flaticon.com/512/337/337946.png"
    return f"""
    <br>
    <a href="{cv_file}" download="CV Zackarie Nouchet - Stagiaire DATA Analyst.pdf" style="{style_btn}">
        <img src="{icon_doc}" style="width:20px;height:20px;margin-right:10px;">
        Télécharger mon CV
    </a>
    """

# ====================================================================
# APPLICATION
# ====================================================================
def main():
    st.title("Échangez avec Zackarie !")
    st.write("Posez-moi vos questions sur mon parcours, mes projets ou mes compétences.")

    # --- Initialisation de l'historique ---
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {
                "role": "assistant",
                "content": "Bonjour ! Je connais tout le parcours de Zackarie. "
                           "Souhaitez-vous en savoir plus sur ses compétences, ses expériences ou ses projets ?"
            }
        ]

    # --- Affichage des messages existants ---
    for msg in st.session_state.chat_history:
        avatar = AVATAR_BOT_PATH if msg["role"] == "assistant" and os.path.exists(AVATAR_BOT_PATH) else "🤖"
        avatar = AVATAR_USER if msg["role"] == "user" else avatar

        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"], unsafe_allow_html=True if msg["role"] == "assistant" else False)

    # --- Gestion des suggestions et de la zone de contact ---
    user_msgs = [m for m in st.session_state.chat_history if m["role"] == "user"]
    show_contact_zone = len(user_msgs) >= QUESTIONS_BEFORE_CONTACT

    # Suggestions initiales
    prompt_to_process: Optional[str] = None
    if len(st.session_state.chat_history) == 1 and not show_contact_zone:
        st.caption("Suggestions de questions :")
        col1, col2, col3 = st.columns(3)
        if col1.button("Parcours académique"):
            prompt_to_process = "Quel est ton parcours académique ?"
        if col2.button("Expériences professionnelles"):
            prompt_to_process = "Détaille tes expériences professionnelles techniques (Stage)."
        if col3.button("Compétences techniques"):
            prompt_to_process = "Quelles sont tes compétences techniques ?"

    # Zone de contact après seuil
    if show_contact_zone:
        st.divider()
        st.subheader("Passons au réel")
        st.info("L'IA c'est bien, l'humain c'est mieux. Retrouvez-moi sur mes canaux professionnels.")
        c1, c2 = st.columns(2)
        btn_style = (
            "display:flex;align-items:center;justify-content:center;"
            "background-color:#eee8d1ff;color:#141413;border:1px solid #E8E6DC;"
            "border-radius:8px;padding:0.6rem;text-decoration:none;font-weight:600;width:100%;"
        )
        img_style = "width:20px;height:20px;margin-right:10px;"

        with c1:
            st.markdown(
                f'<a href="mailto:zackarie.nouchet@etu.univ-poitiers.fr" target="_blank" style="{btn_style}">'
                f'<img src="{ICON_MAIL}" style="{img_style}"> Email</a>',
                unsafe_allow_html=True
            )
        with c2:
            st.markdown(
                f'<a href="https://www.linkedin.com/in/zackarie-nouchet-50a069308/" target="_blank" style="{btn_style}">'
                f'<img src="{ICON_LINKEDIN}" style="{img_style}"> LinkedIn</a>',
                unsafe_allow_html=True
            )

    # --- Saisie utilisateur ---
    if not show_contact_zone:
        user_input = st.chat_input("Posez vos questions ici...", key="chat_input")
        if user_input:
            prompt_to_process = user_input

    # --- Traitement et réponse ---
    if prompt_to_process:
        st.session_state.chat_history.append({"role": "user", "content": prompt_to_process})
        with st.chat_message("user", avatar=AVATAR_USER):
            st.markdown(prompt_to_process)

        avatar_assistant = AVATAR_BOT_PATH if os.path.exists(AVATAR_BOT_PATH) else "🤖"
        with st.chat_message("assistant", avatar=avatar_assistant):
            placeholder = st.empty()
            response_text = ""
            button_html = ""

            with st.spinner("L'agent réfléchit..."):
                try:
                    response_text = query_agent(prompt_to_process)
                    if any(k in prompt_to_process.lower() for k in ["cv", "curriculum", "resume", "télécharger"]):
                        button_html = render_cv_button()
                except Exception as e:
                    response_text = f"Une erreur est survenue : {e}"

            temp_display = ""
            for chunk in incremental_display(response_text):
                temp_display += chunk
                placeholder.markdown(temp_display + "▌")

            full_output = response_text + button_html
            placeholder.markdown(full_output, unsafe_allow_html=True)

            st.session_state.chat_history.append({"role": "assistant", "content": full_output})

        time.sleep(0.2)
        st.rerun()

if __name__ == "__main__":
    main()
