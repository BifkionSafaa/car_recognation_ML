import streamlit as st
from app.database import DatabaseManager

def show_login():
    st.title("Connexion")

    email = st.text_input("Email")
    password = st.text_input("Mot de passe", type="password")

    if st.button("Se connecter"):
        db = DatabaseManager()
        user = db.authenticate_user(email, password)

        if user is None:
            st.error("❌ Email ou mot de passe incorrect")
            return

        st.session_state.user_connected = True
        st.session_state.current_user = user

        st.success("Connexion réussie !")
        st.rerun()
