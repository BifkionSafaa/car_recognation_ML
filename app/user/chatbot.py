"""
Chatbot page améliorée (UI moderne style ChatGPT/v0)
"""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chatbot.chatbot_core import CarRecognitionChatbot
from app.database import DatabaseManager
from app.config_manager import config_manager
from app.core.state_manager import StateManager



def show_chatbot():
    # VÉRIFIER SI LE CHAT EST ACTIVÉ
    chat_config = config_manager.get_chat_config()
    
    if not chat_config['enabled']:
        # Afficher un message que le chat est désactivé
        st.error("🚫 **Le chatbot est temporairement désactivé**")
        st.info("L'administrateur a désactivé le chatbot. Contactez le support pour plus d'informations.")
        
        # Afficher quand même l'interface mais désactivée
        st.markdown("""
        <style>
        .chat-header {
            background: linear-gradient(135deg, #1e1e2e 0%, #2d2d44 100%);
            color: white;
            padding: 20px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border-bottom: 1px solid rgba(255,255,255,0.1);
        }
        .chat-header h1 {
            margin: 0;
            font-size: 28px;
            font-weight: 600;
        }
        </style>
        <div class='chat-header'>
            <h1>🤖 Smart Car Chatbot</h1>
            <p style='margin: 8px 0 0 0; opacity: 0.9; font-size: 14px;'>Votre assistant IA pour les informations automobiles</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Zone de message désactivée
        st.markdown("""
        <style>
        .messages-area {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: white;
            opacity: 0.7;
        }
        .input-area {
            background: white;
            padding: 20px;
            border-top: 1px solid #e0e0e0;
            box-shadow: 0 -2px 10px rgba(0,0,0,0.05);
            opacity: 0.5;
            pointer-events: none;
        }
        </style>
        <div class='messages-area'>
            <div style='text-align: center; padding: 60px 20px; color: #999;'>
                <p style='font-size: 16px; margin-bottom: 10px;'>🤖 Chatbot désactivé</p>
                <p style='font-size: 14px;'>Cette fonctionnalité est temporairement indisponible</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Zone d'input désactivée
        st.markdown("<div class='input-area'>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 4, 1])
        with col1:
            st.file_uploader(
                "📸",
                type=["jpg", "jpeg", "png"],
                label_visibility="collapsed",
                disabled=True,
                help="Chatbot désactivé"
            )
        
        with col2:
            st.text_input(
                "Type your message...",
                key="chat_input_disabled",
                label_visibility="collapsed",
                placeholder="Chatbot désactivé...",
                disabled=True
            )
        
        with col3:
            st.button("Send", use_container_width=True, disabled=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        return
    
    # Si on arrive ici, le chat est activé
    # ============= STYLE PROFESSIONNEL AMÉLIORÉ =============
    st.markdown("""
    <style>
    /* Style global - Thème dark bleu professionnel */
    .stApp {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 50%, #0F172A 100%);
        background-attachment: fixed;
    }
    
    /* Header professionnel - Palette exacte */
    .chat-header {
        background: linear-gradient(135deg, #162447 0%, #2563EB 50%, #162447 100%);
        color: #E5E7EB;
        padding: 30px 20px;
        text-align: center;
        box-shadow: 0 4px 20px rgba(14, 22, 40, 0.4);
        border-bottom: 1px solid rgba(37, 99, 235, 0.3);
        margin-bottom: 0;
        border-radius: 0 0 16px 16px;
    }
    
    .chat-header h1 {
        margin: 0;
        font-size: 32px;
        font-weight: 700;
        letter-spacing: -0.5px;
        color: #E5E7EB;
    }
    
    .chat-header p {
        margin: 10px 0 0 0;
        opacity: 0.9;
        font-size: 15px;
        font-weight: 400;
        color: #9CA3AF;
    }
    
    /* Zone des messages */
    .messages-area {
        padding: 30px 20px 120px 20px;
        max-width: 900px;
        margin: 0 auto;
        background: transparent;
    }
    
    /* Message utilisateur - Style professionnel */
    .user-message {
        display: flex;
        justify-content: flex-end;
        margin-bottom: 25px;
        animation: slideInRight 0.3s ease-out;
    }
    
    .user-message-bubble {
        background: #2563EB;
        color: white;
        padding: 16px 22px;
        border-radius: 18px 18px 4px 18px;
        max-width: 75%;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.4);
        line-height: 1.5;
        font-size: 15px;
        font-weight: 500;
        position: relative;
        border: 1px solid rgba(56, 189, 248, 0.3);
    }
    
    /* Message bot - Palette exacte */
    .bot-message {
        display: flex;
        justify-content: flex-start;
        margin-bottom: 25px;
        animation: slideInLeft 0.3s ease-out;
    }
    
    .bot-message-bubble {
        background: #162447;
        color: #E5E7EB;
        padding: 18px 22px;
        border-radius: 18px 18px 18px 4px;
        max-width: 75%;
        box-shadow: 0 4px 16px rgba(14, 22, 40, 0.4);
        line-height: 1.6;
        font-size: 15px;
        border: 1px solid rgba(37, 99, 235, 0.2);
        position: relative;
    }
    
    /* Avatar/icon pour les messages */
    .user-message-bubble::before {
        content: "👤";
        position: absolute;
        right: -35px;
        top: 50%;
        transform: translateY(-50%);
        background: white;
        border-radius: 50%;
        width: 30px;
        height: 30px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        font-size: 14px;
    }
    
    .bot-message-bubble::before {
        content: "🤖";
        position: absolute;
        left: -35px;
        top: 50%;
        transform: translateY(-50%);
        background: white;
        border-radius: 50%;
        width: 30px;
        height: 30px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        font-size: 14px;
    }
    
    /* Zone d'input fixe en bas - Palette exacte */
    .input-area {
        background: #162447;
        padding: 25px 20px;
        border-top: 1px solid rgba(37, 99, 235, 0.3);
        box-shadow: 0 -4px 25px rgba(14, 22, 40, 0.4);
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        z-index: 1000;
        backdrop-filter: blur(10px);
        background: rgba(22, 36, 71, 0.95);
    }
    
    /* Style pour les boutons professionnels - Palette exacte */
    .stButton > button {
        background: #2563EB;
        color: white;
        border: 1px solid #2563EB;
        padding: 12px 24px;
        border-radius: 10px;
        font-weight: 600;
        font-size: 15px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(56, 189, 248, 0.4);
        background: #1D4ED8;
        border-color: #38BDF8;
    }
    
    .stTextInput > div > div > input {
        border-radius: 12px !important;
        border: 1px solid rgba(37, 99, 235, 0.3) !important;
        padding: 14px 20px !important;
        font-size: 15px !important;
        transition: all 0.3s ease !important;
        background: #162447 !important;
        color: #E5E7EB !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #2563EB !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.2) !important;
        background: #162447 !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #9CA3AF !important;
    }
    
    /* Style du file uploader Streamlit - Thème bleu foncé complet */
    .stFileUploader {
        background: #162447 !important;
        border-radius: 12px !important;
    }
    
    .stFileUploader > div {
        background: #162447 !important;
        border: 2px dashed rgba(37, 99, 235, 0.4) !important;
        border-radius: 12px !important;
        padding: 20px !important;
        transition: all 0.3s ease !important;
    }
    
    .stFileUploader > div:hover {
        border-color: #38BDF8 !important;
        background: rgba(22, 36, 71, 0.8) !important;
        box-shadow: 0 4px 16px rgba(37, 99, 235, 0.3) !important;
    }
    
    .stFileUploader > div > div {
        background: #162447 !important;
        border: 2px dashed rgba(37, 99, 235, 0.4) !important;
        border-radius: 12px !important;
        color: #9CA3AF !important;
    }
    
    .stFileUploader > div > div:hover {
        border-color: #38BDF8 !important;
        background: rgba(22, 36, 71, 0.9) !important;
    }
    
    /* Zone de drop principale */
    .stFileUploader [data-testid="stFileUploaderDropzone"],
    .stFileUploader [data-baseweb="file-uploader"],
    .stFileUploader [data-baseweb="file-uploader"] > div {
        background: #162447 !important;
        border: 2px dashed rgba(37, 99, 235, 0.4) !important;
        border-radius: 12px !important;
        color: #9CA3AF !important;
    }
    
    .stFileUploader [data-testid="stFileUploaderDropzone"]:hover,
    .stFileUploader [data-baseweb="file-uploader"]:hover {
        border-color: #38BDF8 !important;
        background: rgba(22, 36, 71, 0.9) !important;
    }
    
    /* Texte dans la zone de drop */
    .stFileUploader [data-testid="stFileUploaderDropzone"] p,
    .stFileUploader [data-testid="stFileUploaderDropzone"] span,
    .stFileUploader [data-testid="stFileUploaderDropzone"] div,
    .stFileUploader [data-baseweb="file-uploader"] p,
    .stFileUploader [data-baseweb="file-uploader"] span,
    .stFileUploader [data-baseweb="file-uploader"] div {
        color: #9CA3AF !important;
    }
    
    /* Style du texte dans le file uploader */
    .stFileUploader p,
    .stFileUploader span,
    .stFileUploader div:not([data-baseweb]) {
        color: #9CA3AF !important;
    }
    
    /* Style du bouton "Browse files" */
    .stFileUploader button,
    .stFileUploader [data-baseweb="button"] {
        background: #2563EB !important;
        border: 1px solid #2563EB !important;
        color: #FFFFFF !important;
        border-radius: 8px !important;
        padding: 8px 16px !important;
        font-weight: 500 !important;
        transition: all 0.3s ease !important;
    }
    
    .stFileUploader button:hover,
    .stFileUploader [data-baseweb="button"]:hover {
        background: #1D4ED8 !important;
        border-color: #1D4ED8 !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.4) !important;
    }
    
    /* Override pour tous les éléments internes du file uploader */
    .stFileUploader * {
        color: #9CA3AF !important;
    }
    
    .stFileUploader [data-baseweb="file-uploader"] * {
        background-color: #162447 !important;
        color: #9CA3AF !important;
    }
    
    /* Animations */
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* Style pour les réponses formatées */
    .bot-response-content {
        line-height: 1.7;
    }
    
    .bot-response-content h3, .bot-response-content h4 {
        color: #60A5FA;
        margin-top: 15px;
        margin-bottom: 10px;
        font-weight: 600;
    }
    
    .bot-response-content ul, .bot-response-content ol {
        padding-left: 20px;
        margin: 10px 0;
    }
    
    .bot-response-content li {
        margin-bottom: 8px;
        color: #CBD5E1;
    }
    
    .bot-response-content strong {
        color: #60A5FA;
        font-weight: 600;
    }
    
    /* Indicateur d'image uploadée */
    .upload-indicator {
        background: #10b981;
        color: white;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 500;
        display: inline-flex;
        align-items: center;
        gap: 6px;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.8; }
        100% { opacity: 1; }
    }
    
    /* Message de bienvenue */
    .welcome-message {
        text-align: center;
        padding: 60px 20px;
        background: white;
        border-radius: 20px;
        box-shadow: 0 8px 30px rgba(0,0,0,0.06);
        margin: 30px auto;
        max-width: 600px;
        animation: fadeIn 0.8s ease-out;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header professionnel
    st.markdown("""
    <div class='chat-header'>
        <h1>🤖 Smart Car Assistant</h1>
        <p>Votre expert IA en reconnaissance et analyse automobile</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialisation du chatbot
    if "chatbot" not in st.session_state:
        # Récupérer l'ID utilisateur depuis la session
        current_user = StateManager.get("current_user")
        user_id = current_user.get("id") if current_user and isinstance(current_user, dict) else None
        st.session_state.chatbot = CarRecognitionChatbot(DatabaseManager(), user_id=user_id)

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if "uploaded_image" not in st.session_state:
        st.session_state.uploaded_image = None

    chatbot = st.session_state.chatbot
    
    # Zone des messages avec style amélioré
    with st.container():
        st.markdown("<div class='messages-area'>", unsafe_allow_html=True)
        
            # Afficher l'historique des messages avec style professionnel
        for msg in st.session_state.chat_history:
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div class='user-message'>
                        <div class='user-message-bubble'>{msg['content']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    # Formater la réponse du bot avec HTML pour une meilleure présentation
                    formatted_content = msg['content'].replace('\n', '<br>')
                    formatted_content = formatted_content.replace('**', '<strong>').replace('**', '</strong>')
                    formatted_content = formatted_content.replace('* ', '<li>').replace('\n', '</li>')
                    
                    st.markdown(f"""
                    <div class='bot-message'>
                        <div class='bot-message-bubble bot-response-content'>
                            {formatted_content}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)

    # Zone d'input améliorée
    st.markdown("<div class='input-area'>", unsafe_allow_html=True)
    
    # Layout professionnel pour les inputs
    col1, col2, col3, col4 = st.columns([1, 4, 1, 1.2])

    with col1:
        uploaded_file = st.file_uploader(
            "📸",
            type=["jpg", "jpeg", "png"],
            label_visibility="collapsed",
            help="Upload une image de voiture pour analyse",
            key="image_uploader"
        )
    
    with col2:
        user_input = st.text_input(
            "Votre message...",
            key="chat_input",
            label_visibility="collapsed",
            placeholder="Posez votre question ou décrivez votre besoin..."
        )
    
    with col3:
        send_button = st.button("Envoyer", use_container_width=True, type="primary")
    
    with col4:
        if uploaded_file is not None:
            st.markdown('<div class="upload-indicator">📸 Prêt</div>', unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)

    # Gestion de l'upload d'image
    if uploaded_file is not None and st.session_state.uploaded_image != uploaded_file.name:
        st.session_state.uploaded_image = uploaded_file.name
        
        # Ajouter un message utilisateur pour l'image
        st.session_state.chat_history.append({
            "role": "user",
            "content": f"📸 Image téléchargée : {uploaded_file.name}"
        })
        
        with st.spinner("🔍 **Analyse de l'image en cours...**"):
            try:
                result = chatbot.process_image(uploaded_file)
                bot_msg = result.get("response", "✅ Image analysée avec succès.")
            except Exception as e:
                bot_msg = f"⚠️ Une erreur est survenue lors de l'analyse de l'image : {str(e)}"
        
        st.session_state.chat_history.append({
            "role": "bot",
            "content": bot_msg
        })
        
        st.rerun()

    # Gestion des messages texte
    if send_button and user_input.strip() != "":
        # Ajouter le message utilisateur
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })

        # Obtenir la réponse du chatbot
        with st.spinner("💭 **Réflexion en cours...**"):
            response_dict = chatbot.process_message(user_input)
            bot_response = response_dict.get("response", "Je n'ai pas pu traiter votre demande. Veuillez réessayer.")

        # Ajouter la réponse du bot
        st.session_state.chat_history.append({
            "role": "bot",
            "content": bot_response
        })

        st.rerun()

    # Conseils d'utilisation en bas de page
    st.markdown("""
    <div style='text-align: center; padding: 20px; margin-top: 80px; color: #888; font-size: 13px;'>
        <div style='display: flex; justify-content: center; gap: 30px; margin-bottom: 15px;'>
            <span>💡 <strong>Conseil :</strong> Soyez précis dans vos questions</span>
            <span>📊 <strong>Fonctionnalité :</strong> Analyse d'images supportée</span>
            <span>🔄 <strong>Rafraîchir :</strong> F5 pour réinitialiser</span>
        </div>
        <p>Smart Car Assistant v1.0 • Optimisé pour les professionnels de l'automobile</p>
    </div>
    """, unsafe_allow_html=True)