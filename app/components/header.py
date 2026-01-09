"""
Header professionnel avec adaptation selon le rôle
"""
import streamlit as st
from datetime import datetime

def render_professional_header():
    """
    Header professionnel avec logo, informations utilisateur et navigation
    """
    
    # CSS personnalisé
    st.markdown("""
    <style>
    /* Header principal */
    .main-header {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        z-index: 9999;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    }
    
    /* Conteneur header */
    .header-container {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0 30px;
        height: 70px;
    }
    
    /* Section gauche : Logo + Titre */
    .header-left {
        display: flex;
        align-items: center;
        gap: 15px;
    }
    
    .logo-container {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .logo-icon {
        font-size: 28px;
        background: rgba(255, 255, 255, 0.1);
        width: 45px;
        height: 45px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .app-title {
        font-size: 22px;
        font-weight: 700;
        letter-spacing: 0.5px;
        background: linear-gradient(90deg, #fff 0%, #a8e6cf 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .app-subtitle {
        font-size: 12px;
        opacity: 0.8;
        margin-top: -5px;
        letter-spacing: 1px;
    }
    
    /* Section droite : Informations utilisateur */
    .header-right {
        display: flex;
        align-items: center;
        gap: 20px;
    }
    
    .user-info {
        display: flex;
        align-items: center;
        gap: 12px;
        background: rgba(255, 255, 255, 0.1);
        padding: 8px 16px;
        border-radius: 25px;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s ease;
    }
    
    .user-info:hover {
        background: rgba(255, 255, 255, 0.15);
        transform: translateY(-1px);
    }
    
    .user-avatar {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        font-size: 16px;
        color: white;
    }
    
    .user-details {
        display: flex;
        flex-direction: column;
    }
    
    .user-name {
        font-weight: 600;
        font-size: 14px;
        color: white;
    }
    
    .user-role {
        font-size: 11px;
        opacity: 0.8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Badge rôle */
    .role-badge {
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.5px;
    }
    
    .role-badge.admin {
        background: linear-gradient(135deg, #ff6b6b 0%, #ff8e53 100%);
        color: white;
    }
    
    .role-badge.user {
        background: linear-gradient(135deg, #4ecdc4 0%, #44a08d 100%);
        color: white;
    }
    
    /* Boutons d'action */
    .action-buttons {
        display: flex;
        gap: 10px;
        align-items: center;
    }
    
    .action-btn {
        padding: 8px 20px;
        border-radius: 20px;
        border: none;
        font-weight: 600;
        font-size: 13px;
        cursor: pointer;
        transition: all 0.3s ease;
        text-decoration: none;
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }
    
    .action-btn.primary {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    .action-btn.secondary {
        background: rgba(255, 255, 255, 0.1);
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.3);
    }
    
    .action-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2);
    }
    
    /* Indicateur de connexion */
    .connection-status {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 11px;
        opacity: 0.8;
    }
    
    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #4ade80;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    /* Espace pour éviter que le contenu soit caché sous le header */
    body {
        padding-top: 70px !important;
    }
    
    /* Responsive */
    @media (max-width: 768px) {
        .header-container {
            padding: 0 15px;
        }
        
        .app-title {
            font-size: 18px;
        }
        
        .user-name {
            display: none;
        }
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Récupérer les informations utilisateur
    is_connected = st.session_state.get('user_connected', False)
    current_user = st.session_state.get('current_user', {})
    is_admin = st.session_state.get('is_admin', False)
    
    # Préparer les informations utilisateur
    username = current_user.get('username', 'Invité')
    first_name = current_user.get('first_name', '')
    last_name = current_user.get('last_name', '')
    email = current_user.get('email', '')
    
    # Nom complet ou username
    display_name = f"{first_name} {last_name}".strip() if first_name or last_name else username
    
    # Initiales pour l'avatar
    if first_name and last_name:
        initials = f"{first_name[0]}{last_name[0]}".upper()
    elif username:
        initials = username[:2].upper()
    else:
        initials = "??"
    
    # Rôle et badge
    role = "admin" if is_admin else ("user" if is_connected else "guest")
    role_display = "👑 Administrateur" if is_admin else ("👤 Utilisateur" if is_connected else "👤 Invité")
    role_badge_class = "admin" if is_admin else "user"
    
    # Date et heure actuelle
    now = datetime.now()
    current_time = now.strftime("%H:%M")
    current_date = now.strftime("%d/%m/%Y")
    
    # Construction du HTML du header
    header_html = f"""
    <div class="main-header">
        <div class="header-container">
            <!-- Section gauche : Logo + Titre -->
            <div class="header-left">
                <div class="logo-container">
                    <div class="logo-icon">🚗</div>
                    <div>
                        <div class="app-title">Car Recognition AI</div>
                        <div class="app-subtitle">SYSTÈME INTELLIGENT DE DÉTECTION</div>
                    </div>
                </div>
            </div>
            
            <!-- Section droite : Informations utilisateur -->
            <div class="header-right">
                <div class="connection-status">
                    <div class="status-dot"></div>
                    <span>Connecté</span>
                </div>
                
                <div class="user-info">
                    <div class="user-avatar">{initials}</div>
                    <div class="user-details">
                        <div class="user-name">{display_name}</div>
                        <div class="user-role">
                            <span class="role-badge {role_badge_class}">{role_display}</span>
                        </div>
                    </div>
                </div>
                
                <div class="action-buttons">
                    <button class="action-btn secondary" onclick="window.location.href='#profile'">
                        <span>⚙️</span>
                    </button>
                    <button class="action-btn secondary" onclick="window.location.href='#help'">
                        <span>❓</span>
                    </button>
                </div>
            </div>
        </div>
    </div>
    """
    
    # Afficher le header HTML
    st.markdown(header_html, unsafe_allow_html=True)
    
    # Ajouter les boutons Streamlit (invisibles mais fonctionnels)
    if is_connected:
        # Créer une ligne invisible pour les boutons
        col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])
        
        with col5:
            # Bouton de déconnexion stylisé
            if st.button("🚪 **Déconnexion**", use_container_width=True, 
                        help="Se déconnecter du système"):
                st.session_state.user_connected = False
                st.session_state.current_user = None
                st.session_state.is_admin = False
                st.rerun()
    
    # Ajouter un séparateur discret
    st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)


def render_welcome_section():
    """
    Section de bienvenue sous le header
    """
    is_connected = st.session_state.get('user_connected', False)
    is_admin = st.session_state.get('is_admin', False)
    
    if is_connected:
        username = st.session_state.current_user.get('username', '')
        first_name = st.session_state.current_user.get('first_name', '')
        
        greeting_name = first_name if first_name else username
        
        if is_admin:
            welcome_html = f"""
            <div style="text-align: center; padding: 30px 0; background: linear-gradient(135deg, rgba(255,107,107,0.1) 0%, rgba(255,142,83,0.1) 100%); border-radius: 15px; margin: 20px 0;">
                <h2 style="color: #2a5298; font-size: 2.2rem; margin-bottom: 10px;">
                    👑 Bienvenue, {greeting_name} !
                </h2>
                <p style="color: #4b5563; font-size: 1.1rem; max-width: 800px; margin: 0 auto;">
                    Vous êtes connecté en tant qu'<strong>Administrateur</strong>. Accédez au panel d'administration pour gérer le système.
                </p>
                <div style="margin-top: 20px; display: flex; gap: 10px; justify-content: center;">
                    <span style="background: #ff6b6b; color: white; padding: 5px 15px; border-radius: 20px; font-size: 0.9rem;">
                        Accès complet
                    </span>
                    <span style="background: #4ecdc4; color: white; padding: 5px 15px; border-radius: 20px; font-size: 0.9rem;">
                        Gestion système
                    </span>
                    <span style="background: #667eea; color: white; padding: 5px 15px; border-radius: 20px; font-size: 0.9rem;">
                        Analytics avancés
                    </span>
                </div>
            </div>
            """
        else:
            welcome_html = f"""
            <div style="text-align: center; padding: 30px 0; background: linear-gradient(135deg, rgba(78,205,196,0.1) 0%, rgba(68,160,141,0.1) 100%); border-radius: 15px; margin: 20px 0;">
                <h2 style="color: #2a5298; font-size: 2.2rem; margin-bottom: 10px;">
                    👋 Bonjour, {greeting_name} !
                </h2>
                <p style="color: #4b5563; font-size: 1.1rem; max-width: 800px; margin: 0 auto;">
                    Prêt à détecter et classifier des voitures ? Explorez les fonctionnalités du système.
                </p>
                <div style="margin-top: 20px; display: flex; gap: 10px; justify-content: center;">
                    <span style="background: #4ecdc4; color: white; padding: 5px 15px; border-radius: 20px; font-size: 0.9rem;">
                        Détection IA
                    </span>
                    <span style="background: #667eea; color: white; padding: 5px 15px; border-radius: 20px; font-size: 0.9rem;">
                        Chatbot assistant
                    </span>
                    <span style="background: #ff6b6b; color: white; padding: 5px 15px; border-radius: 20px; font-size: 0.9rem;">
                        Historique personnel
                    </span>
                </div>
            </div>
            """
        
        st.markdown(welcome_html, unsafe_allow_html=True)


def render_stats_bar():
    """
    Barre de statistiques rapides (optionnelle)
    """
    if st.session_state.get('user_connected', False):
        try:
            from app.database import DatabaseManager
            db = DatabaseManager()
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                # Nombre de détections
                try:
                    conn = db._get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT COUNT(*) FROM detections WHERE user_id = %s", 
                                 (st.session_state.current_user['id'],))
                    detections = cursor.fetchone()[0] or 0
                    conn.close()
                    
                    st.metric("📸 Détections", detections, delta="+0 aujourd'hui")
                except:
                    st.metric("📸 Détections", "N/A")
            
            with col2:
                # Messages chatbot
                try:
                    conn = db._get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT COUNT(*) FROM chat_history WHERE user_id = %s", 
                                 (st.session_state.current_user['id'],))
                    messages = cursor.fetchone()[0] or 0
                    conn.close()
                    
                    st.metric("💬 Messages", messages)
                except:
                    st.metric("💬 Messages", "N/A")
            
            with col3:
                # Dernière activité
                try:
                    conn = db._get_connection()
                    cursor = conn.cursor()
                    cursor.execute("""
                        SELECT MAX(created_at) 
                        FROM (
                            SELECT created_at FROM detections WHERE user_id = %s
                            UNION ALL
                            SELECT created_at FROM chat_history WHERE user_id = %s
                        ) activities
                    """, (st.session_state.current_user['id'], st.session_state.current_user['id']))
                    
                    last_activity = cursor.fetchone()[0]
                    conn.close()
                    
                    if last_activity:
                        from datetime import datetime
                        now = datetime.now()
                        last = last_activity.replace(tzinfo=None) if hasattr(last_activity, 'tzinfo') else last_activity
                        delta = now - last
                        
                        if delta.days > 0:
                            activity_text = f"{delta.days}j"
                        elif delta.seconds // 3600 > 0:
                            activity_text = f"{delta.seconds // 3600}h"
                        else:
                            activity_text = "Récemment"
                    else:
                        activity_text = "Jamais"
                    
                    st.metric("⏱️ Dernière activité", activity_text)
                except:
                    st.metric("⏱️ Dernière activité", "N/A")
            
            with col4:
                # Statut
                role = "👑 Admin" if st.session_state.get('is_admin', False) else "👤 User"
                st.metric("🎭 Rôle", role)
                
        except:
            # Version simplifiée si la base de données n'est pas accessible
            cols = st.columns(4)
            cols[0].metric("📸 Détections", "0")
            cols[1].metric("💬 Messages", "0")
            cols[2].metric("⏱️ Activité", "N/A")
            cols[3].metric("🎭 Rôle", "👤 User")


# Fonction principale à appeler depuis app.py
def render_header():
    """
    Fonction principale pour afficher le header complet
    """
    # Header fixe en haut
    render_professional_header()
    
    # Section de bienvenue
    render_welcome_section()
    
    # Barre de statistiques (optionnelle - commentez si vous ne la voulez pas)
    # render_stats_bar()


if __name__ == "__main__":
    # Pour tester le header
    st.session_state.user_connected = True
    st.session_state.current_user = {
        'username': 'jdoe',
        'first_name': 'John',
        'last_name': 'Doe',
        'email': 'john.doe@example.com'
    }
    st.session_state.is_admin = True
    
    render_header()
    st.write("Contenu de la page ici...")