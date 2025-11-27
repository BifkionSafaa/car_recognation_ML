import streamlit as st
from app.database import DatabaseManager
import re

def validate_email(email):
    return re.match(r'^[^@]+@[^@]+\.[^@]+$', email) is not None

def show_register():
    st.title("Créer un compte")

    full_name = st.text_input("Nom complet", key="register_full_name")
    email = st.text_input("Email", key="register_email")
    password = st.text_input("Mot de passe", type="password", key="register_password")
    confirm = st.text_input("Confirmer mot de passe", type="password", key="register_confirm")

    if st.button("S'inscrire"):

        if not full_name.strip():
            st.error("Le nom est obligatoire.")
            return

        if not validate_email(email):
            st.error("Email invalide.")
            return

        if password != confirm:
            st.error("Les mots de passe ne correspondent pas.")
            return

        db = DatabaseManager()

        if db.email_exists(email):
            st.error("❌ Email déjà utilisé !")
            return

        user = db.create_user(full_name, email, password)

        if user is None:
            st.error("❌ Erreur serveur : impossible de créer le compte.")
            return

        st.success("✔ Compte créé avec succès ! Vous pouvez vous connecter.")
