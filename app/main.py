"""
Main Streamlit application - Car Recognition System
TOUT-EN-UN : Sidebars intégrées directement
"""
import streamlit as st
import sys
from pathlib import Path
#from app.config_manager import config_manager  # <-- AJOUTER CET IMPORT


# ============================================
# ⚙️ CONFIGURATION PATH
# ============================================
sys.path.insert(0, str(Path(__file__).parent.parent))

# ============================================
# 🧠 IMPORT DES MODULES
# ============================================
from app.core.state_manager import StateManager

# ============================================
# ⚙️ CONFIGURATION PAGE (DOIT ÊTRE EN PREMIER)
# ============================================

st.set_page_config(
    page_title="Car Recognition System",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================
# 🎨 CSS GLOBAL PROFESSIONNEL - PALETTE EXACTE
# ============================================
st.markdown("""
<style>
/* ============================================
   VARIABLES CSS - PALETTE EXACTE
   ============================================ */
:root {
    --bg-main: #0E1628;
    --bg-secondary: #162447;
    
    --primary: #2563EB;
    --info: #38BDF8;
    --accent: #6366F1;
    
    --success: #22C55E;
    --warning: #F59E0B;
    --danger: #EF4444;
    
    --text-main: #E5E7EB;
    --text-muted: #9CA3AF;
}

/* ============================================
   MASQUER LA BARRE DE MENU STREAMLIT
   ============================================ */
/* Cacher la barre de menu en haut (Deploy, menu, etc.) */
#MainMenu {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    display: none !important;
}

/* Cacher le bouton de menu hamburger */
button[title="View app source"] {
    display: none !important;
}

/* Cacher le bouton "Deploy" et autres éléments du header */
div[data-testid="stToolbar"] {
    display: none !important;
}

/* Cacher le footer Streamlit */
footer[data-testid="stFooter"] {
    display: none !important;
}

/* Cacher les éléments de débogage Streamlit */
div[data-testid="stDecoration"] {
    display: none !important;
}

/* Ajuster le padding du contenu principal après suppression du header */
.main .block-container {
    padding-top: 1rem !important;
}

/* ============================================
   FOND PRINCIPAL - BLEU NUIT PROFESSIONNEL
   ============================================ */
.stApp {
    background: var(--bg-main) !important;
    background-attachment: fixed;
}

/* Container principal */
.main .block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}

/* ============================================
   SIDEBAR - BLEU FONCÉ SECONDAIRE
   ============================================ */
[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid rgba(37, 99, 235, 0.2);
    min-width: 280px !important;
    display: block !important;
    visibility: visible !important;
}

/* Forcer la sidebar à être visible - Surcharger les états cachés */
[data-testid="stSidebar"][aria-expanded="false"],
[data-testid="stSidebar"][aria-expanded="true"] {
    display: block !important;
    visibility: visible !important;
    transform: translateX(0) !important;
    opacity: 1 !important;
}

/* Bouton pour ouvrir/fermer la sidebar - Toujours visible */
button[data-testid="baseButton-header"],
button[kind="header"],
button[aria-label*="Close"],
button[aria-label*="Open"],
button[aria-label*="sidebar"],
button[title*="Close"],
button[title*="Open"],
button[title*="sidebar"] {
    display: block !important;
    visibility: visible !important;
    opacity: 1 !important;
    z-index: 9999 !important;
    position: relative !important;
}

/* Bouton de collapse/expand de Streamlit - Toujours visible */
button[data-testid*="collapsed"],
button[data-testid*="expanded"],
.stApp > header button,
.stApp > header [role="button"] {
    display: block !important;
    visibility: visible !important;
    opacity: 1 !important;
    z-index: 9999 !important;
}

/* Surcharger les styles qui cachent la sidebar */
[data-testid="stSidebar"][style*="display: none"],
[data-testid="stSidebar"][style*="visibility: hidden"] {
    display: block !important;
    visibility: visible !important;
}

/* Forcer la sidebar à être toujours visible même si fermée */
section[data-testid="stSidebar"] {
    display: block !important;
    visibility: visible !important;
    transform: translateX(0) !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: var(--text-main);
}

/* ============================================
   BOUTONS PROFESSIONNELS - PALETTE EXACTE
   ============================================ */
/* Boutons secondaires (par défaut) */
.stButton > button {
    background: rgba(22, 36, 71, 0.6) !important;
    border: 1px solid rgba(37, 99, 235, 0.3) !important;
    color: var(--text-main) !important;
    font-weight: 500 !important;
    border-radius: 10px !important;
    padding: 0.6rem 1.2rem !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 2px 8px rgba(14, 22, 40, 0.3) !important;
    font-size: 0.95rem !important;
    margin: 4px 0 !important;
}

.stButton > button:hover {
    background: rgba(37, 99, 235, 0.2) !important;
    border-color: var(--info) !important;
    color: var(--info) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(56, 189, 248, 0.3) !important;
}

/* Boutons primaires (actifs) */
.stButton > button[kind="primary"] {
    background: var(--primary) !important;
    border: 1px solid var(--primary) !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 16px rgba(37, 99, 235, 0.4) !important;
}

.stButton > button[kind="primary"]:hover {
    background: #1D4ED8 !important;
    box-shadow: 0 8px 24px rgba(37, 99, 235, 0.5) !important;
    transform: translateY(-2px) !important;
}

/* Boutons dans sidebar */
[data-testid="stSidebar"] .stButton > button {
    background: rgba(14, 22, 40, 0.4) !important;
    border: 1px solid rgba(37, 99, 235, 0.2) !important;
    color: var(--text-main) !important;
    width: 100% !important;
    margin: 6px 0 !important;
    position: relative !important;
    padding-left: 2.5rem !important;
    text-align: left !important;
}

/* Icônes dans les boutons sidebar */
[data-testid="stSidebar"] .stButton > button .menu-icon {
    position: absolute !important;
    left: 0.8rem !important;
    top: 50% !important;
    transform: translateY(-50%) !important;
    width: 18px !important;
    height: 18px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    pointer-events: none !important;
    z-index: 1 !important;
}

[data-testid="stSidebar"] .stButton > button .menu-icon svg {
    width: 100% !important;
    height: 100% !important;
    display: block !important;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(37, 99, 235, 0.3) !important;
    border-color: var(--primary) !important;
    transform: translateX(4px) !important;
}

[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: var(--primary) !important;
    border: 1px solid var(--info) !important;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.4) !important;
}

/* ============================================
   ICÔNES DANS LES BOUTONS SIDEBAR
   ============================================ */
/* Les icônes sont injectées via JavaScript - CSS pour le positionnement uniquement */

/* ============================================
   BOUTON COLLAPSE/EXPAND SIDEBAR - TOUJOURS VISIBLE
   ============================================ */
/* S'assurer que le bouton de collapse/expand est toujours visible */
button[data-testid*="collapsed"],
button[data-testid*="expanded"],
button[aria-label*="Close"],
button[aria-label*="Open"],
button[aria-label*="sidebar"],
.stApp > header button,
.stApp > header [role="button"],
[data-testid="stSidebar"] + button,
section[data-testid="stSidebar"] + button {
    display: block !important;
    visibility: visible !important;
    opacity: 1 !important;
    z-index: 9999 !important;
    position: relative !important;
    background: rgba(37, 99, 235, 0.2) !important;
    border: 1px solid rgba(37, 99, 235, 0.5) !important;
    color: #E5E7EB !important;
    border-radius: 6px !important;
    padding: 8px !important;
    cursor: pointer !important;
}

button[data-testid*="collapsed"]:hover,
button[data-testid*="expanded"]:hover,
button[aria-label*="Close"]:hover,
button[aria-label*="Open"]:hover {
    background: rgba(37, 99, 235, 0.4) !important;
    border-color: #2563EB !important;
}

/* ============================================
   TEXTES ET TYPOGRAPHIE - PALETTE EXACTE
   ============================================ */
h1, h2, h3, h4, h5, h6 {
    color: var(--text-main) !important;
    font-weight: 600 !important;
}

p, span, div {
    color: var(--text-main) !important;
}

.stMarkdown {
    color: var(--text-main);
}

.stMarkdown p, .stMarkdown li {
    color: var(--text-muted);
}

/* ============================================
   CARTES ET CONTAINERS - PALETTE EXACTE
   ============================================ */
.metric-card {
    background: var(--bg-secondary);
    border: 1px solid rgba(37, 99, 235, 0.2);
    border-radius: 12px;
    padding: 24px;
    color: var(--text-main);
    text-align: center;
    box-shadow: 0 4px 16px rgba(14, 22, 40, 0.4);
    transition: all 0.3s ease;
}

.metric-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(37, 99, 235, 0.3);
    border-color: var(--primary);
}

/* ============================================
   INPUTS ET FORMULAIRES - PALETTE EXACTE
   ============================================ */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stSelectbox > div > div > select,
.stTextArea > div > div > textarea {
    background: var(--bg-secondary) !important;
    border: 1px solid rgba(37, 99, 235, 0.3) !important;
    color: var(--text-main) !important;
    border-radius: 8px !important;
}

.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus,
.stSelectbox > div > div > select:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.2) !important;
}

.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder {
    color: var(--text-muted) !important;
}

/* ============================================
   SEPARATEURS ET DIVIDERS
   ============================================ */
hr {
    border-color: rgba(59, 130, 246, 0.2) !important;
    margin: 2rem 0 !important;
}

/* ============================================
   EXPANDERS ET ACCORDÉONS
   ============================================ */
.streamlit-expanderHeader {
    background: #1E293B !important;
    color: #F8FAFC !important;
    border: 1px solid rgba(59, 130, 246, 0.2) !important;
    border-radius: 8px !important;
}

/* ============================================
   TABLES ET DATAFRAMES
   ============================================ */
.dataframe {
    background: #1E293B !important;
    border: 1px solid rgba(59, 130, 246, 0.2) !important;
}

/* ============================================
   SUCCESS/ERROR/INFO/WARNING - PALETTE EXACTE
   ============================================ */
.stSuccess {
    background: rgba(34, 197, 94, 0.1) !important;
    border-left: 4px solid var(--success) !important;
    border-radius: 8px !important;
    color: var(--text-main) !important;
}

.stError {
    background: rgba(239, 68, 68, 0.1) !important;
    border-left: 4px solid var(--danger) !important;
    border-radius: 8px !important;
    color: var(--text-main) !important;
}

.stInfo {
    background: rgba(56, 189, 248, 0.1) !important;
    border-left: 4px solid var(--info) !important;
    border-radius: 8px !important;
    color: var(--text-main) !important;
}

.stWarning {
    background: rgba(245, 158, 11, 0.1) !important;
    border-left: 4px solid var(--warning) !important;
    border-radius: 8px !important;
    color: var(--text-main) !important;
}
</style>
<script>
// S'assurer que le bouton de collapse/expand de la sidebar est toujours visible
(function() {
    function ensureSidebarToggleVisible() {
        // Chercher tous les boutons qui pourraient être le bouton de collapse/expand
        const buttons = document.querySelectorAll('button');
        buttons.forEach(button => {
            const ariaLabel = button.getAttribute('aria-label') || '';
            const title = button.getAttribute('title') || '';
            const testId = button.getAttribute('data-testid') || '';
            
            // Si c'est un bouton de sidebar (collapse/expand)
            if (ariaLabel.toLowerCase().includes('close') || 
                ariaLabel.toLowerCase().includes('open') ||
                ariaLabel.toLowerCase().includes('sidebar') ||
                title.toLowerCase().includes('sidebar') ||
                testId.toLowerCase().includes('sidebar')) {
                button.style.display = 'block';
                button.style.visibility = 'visible';
                button.style.opacity = '1';
                button.style.zIndex = '9999';
            }
        });
        
        // S'assurer que la sidebar est visible
        const sidebar = document.querySelector('[data-testid="stSidebar"]');
        if (sidebar) {
            sidebar.style.display = 'block';
            sidebar.style.visibility = 'visible';
            sidebar.style.transform = 'translateX(0)';
            sidebar.setAttribute('aria-expanded', 'true');
        }
    }
    
    // Exécuter immédiatement
    ensureSidebarToggleVisible();
    
    // Observer les changements du DOM
    const observer = new MutationObserver(ensureSidebarToggleVisible);
    observer.observe(document.body, { childList: true, subtree: true, attributes: true });
    
    // Vérifier périodiquement
    setInterval(ensureSidebarToggleVisible, 1000);
})();
</script>
""", unsafe_allow_html=True)

# ============================================
# 🔐 PAGE D'AUTHENTIFICATION
# ============================================
def show_auth_page():
    """Page de connexion/inscription"""
    from app.auth.login import show_login
    from app.auth.register import show_register
    
    st.markdown("""
    <div style='text-align: center; margin: 40px 0;'>
        <h1 style='font-size: 2.5rem; color: #667eea;'>🚗 Car Recognition AI</h1>
        <p style='color: #64748b; font-size: 1.1rem;'>
            Système intelligent de détection et classification de voitures
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.get("show_register", False):
        show_register()
        if st.button("← Retour à la connexion"):
            st.session_state.show_register = False
            st.rerun()
    else:
        show_login()

# ============================================
# 👑 SIDEBAR ADMIN (INTÉGRÉE)
# ============================================
def render_admin_sidebar():
    """Sidebar administrateur intégrée"""
    
    with st.sidebar:
        # Header
        st.markdown("""
        <div style='text-align: center; padding: 20px 0; color: white;'>
            <h1 style='margin: 0; font-size: 1.8rem;'>Admin Panel</h1>
            <p style='opacity: 0.9; margin: 5px 0 0 0;'>Dashboard Administrateur</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Récupérer la page actuelle
        current_page = StateManager.get("admin_page", "Adashboard")
        
        # Menu de navigation
        st.subheader("Navigation")
        
        menu_items = [
            ("dashboard", "Dashboard", "Adashboard"),
            ("analytics", "Rapports", "analytics"),
            ("users", "Gestion Utilisateurs", "user_manager"),
            ("chat", "Chatbot", "chatbot_admin"),
            ("search", "Détection", "detection_admin"),
            ("history", "Historique", "history"),
            ("settings", "Paramètres de site", "site_settings"),
        ]
        
        # JavaScript pour injecter les icônes dans les boutons admin
        js_code_admin = """
        <script>
        function addIconsToAdminButtons() {
            const sidebar = document.querySelector('[data-testid="stSidebar"]');
            if (!sidebar) return;
            
            const buttons = sidebar.querySelectorAll('.stButton > button');
            const iconMap = {
                'Dashboard': '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>',
                'Rapports': '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>',
                'Gestion Utilisateurs': '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg>',
                'Chatbot': '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>',
                'Détection': '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><path d="m21 21-4.35-4.35"></path></svg>',
                'Historique': '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>',
                'Paramètres de site': '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"></circle><path d="M12 1v6m0 6v6m9-9h-6m-6 0H3m15.364 6.364l-4.243-4.243m-4.242 0L5.636 17.364m12.728 0l-4.243-4.243m-4.242 0L5.636 6.636"></path></svg>',
                'Déconnexion': '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path><polyline points="16 17 21 12 16 7"></polyline><line x1="21" y1="12" x2="9" y2="12"></line></svg>'
            };
            
            buttons.forEach(button => {
                const text = button.textContent.trim();
                if (iconMap[text] && !button.querySelector('.menu-icon')) {
                    const icon = document.createElement('span');
                    icon.className = 'menu-icon';
                    icon.innerHTML = iconMap[text];
                    button.insertBefore(icon, button.firstChild);
                }
            });
        }
        
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', addIconsToAdminButtons);
        } else {
            addIconsToAdminButtons();
        }
        
        const observer = new MutationObserver(() => {
            setTimeout(addIconsToAdminButtons, 50);
        });
        observer.observe(document.body, { childList: true, subtree: true });
        setInterval(addIconsToAdminButtons, 500);
        </script>
        """
        st.markdown(js_code_admin, unsafe_allow_html=True)
        
        for icon_name, label, page_id in menu_items:
            is_active = (current_page == page_id)
            
            if st.button(
                label,
                key=f"admin_{page_id}",
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):
                StateManager.set("admin_page", page_id)
                st.rerun()
        
        st.markdown("---")
        
        # Infos utilisateur
        current_user = StateManager.get("current_user")
        if current_user:
            st.markdown(f"""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; 
                        border-radius: 8px; color: white; text-align: center;'>
                <div style='font-weight: bold; font-size: 1.1em;'>
                    {current_user.get('username', 'Admin')}
                </div>
                <div style='font-size: 0.9em; opacity: 0.8; margin-top: 5px;'>
                    {current_user.get('email', '')}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Bouton déconnexion (l'icône sera ajoutée par JavaScript)
        if st.button("Déconnexion", use_container_width=True, type="secondary"):
            StateManager.logout()
            st.rerun()
# ============================================
# 👤 SIDEBAR USER (INTÉGRÉE)
# ============================================
def render_user_sidebar():
    """Sidebar utilisateur intégrée - Thème bleu professionnel"""
    
    with st.sidebar:
        # Header professionnel avec logo - Palette exacte
        from app.core.icons import get_icon_svg
        car_icon = get_icon_svg("car", 32, "#2563EB")
        st.markdown(f"""
        <div style='text-align: center; padding: 25px 15px; background: rgba(14, 22, 40, 0.5); 
                    border-radius: 12px; margin-bottom: 25px; border: 1px solid rgba(37, 99, 235, 0.3);
                    box-shadow: 0 4px 12px rgba(14, 22, 40, 0.4);'>
            <div style='display: flex; align-items: center; justify-content: center; gap: 12px; margin-bottom: 8px;'>
                <span style='display: flex; align-items: center;'>{car_icon}</span>
                <h1 style='color: #E5E7EB; font-size: 1.8rem; font-weight: 700; margin: 0; 
                           text-shadow: 0 2px 4px rgba(0,0,0,0.3); letter-spacing: -0.5px;'>Car Recognition</h1>
            </div>
            <p style='color: #9CA3AF; font-size: 0.9rem; margin: 0; opacity: 0.9; 
                      font-weight: 400;'>Système de Détection IA</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Récupérer la page actuelle
        current_page = StateManager.get("user_page", "Home")
        
        # Menu de navigation
        st.markdown("### <span style='color: #F8FAFC; font-size: 0.95rem; font-weight: 600;'>Navigation</span>", unsafe_allow_html=True)
        
        from app.core.icons import icon_with_text
        
        menu_items = [
            ("home", "Accueil", "Home"),
            ("search", "Détection", "Detection"),
            ("chat", "Chatbot", "Chatbot"),
            ("star", "Recommandations", "Recommendations"),
            ("dashboard", "Dashboard", "Dashboard"),
            ("history", "Historique", "History"),
            ("file", "Rapports", "Reports"),
            ("help", "Aide", "Aide"),
        ]
        
        # Mapping des icônes SVG professionnelles
        icon_map = {
            "Accueil": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path><polyline points="9 22 9 12 15 12 15 22"></polyline></svg>',
            "Détection": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><path d="m21 21-4.35-4.35"></path></svg>',
            "Chatbot": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>',
            "Recommandations": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg>',
            "Dashboard": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>',
            "Historique": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>',
            "Rapports": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>',
            "Aide": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>',
            "Déconnexion": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path><polyline points="16 17 21 12 16 7"></polyline><line x1="21" y1="12" x2="9" y2="12"></line></svg>'
        }
        
        for icon_name, label, page_id in menu_items:
            is_active = (current_page == page_id)
            
            # Couleur de l'icône en bleu
            icon_color = "#2563EB"  # Bleu primaire
            icon_svg = icon_map.get(label, "")
            
            # Créer un conteneur avec icône à côté du bouton
            button_key = f"user_{page_id}"
            
            # Utiliser des colonnes pour placer l'icône à côté du bouton
            col_icon, col_button = st.columns([0.12, 0.88])
            
            with col_icon:
                st.markdown(f"""
                <div style="display: flex; align-items: center; justify-content: center; 
                           height: 100%; padding-top: 0.6rem;">
                    <span style="color: {icon_color};">
                        {icon_svg}
                    </span>
                </div>
                """, unsafe_allow_html=True)
            
            with col_button:
                if st.button(
                    label,
                    key=button_key,
                    use_container_width=True,
                    type="primary" if is_active else "secondary"
                ):
                    StateManager.set("user_page", page_id)
                    st.rerun()
        
        st.markdown("---")
        
        # Infos utilisateur - Palette exacte
        current_user = StateManager.get("current_user")
        if current_user:
            st.markdown(f"""
            <div style='background: rgba(14, 22, 40, 0.5); border: 1px solid rgba(37, 99, 235, 0.3); 
                        border-radius: 10px; padding: 15px; text-align: center; margin: 15px 0;
                        box-shadow: 0 2px 8px rgba(14, 22, 40, 0.3);'>
                <div style='color: #E5E7EB; font-weight: 600; font-size: 1rem; margin: 0;'>
                    {current_user.get('username', 'Utilisateur')}
                </div>
                <div style='color: #9CA3AF; font-size: 0.85rem; margin: 5px 0 0 0; opacity: 0.9;'>
                    {current_user.get('email', '')}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Bouton déconnexion avec icône à côté
        logout_icon = icon_map.get("Déconnexion", "")
        logout_icon_color = "#2563EB"  # Bleu primaire
        
        col_logout_icon, col_logout_button = st.columns([0.12, 0.88])
        
        with col_logout_icon:
            st.markdown(f"""
            <div style="display: flex; align-items: center; justify-content: center; 
                       height: 100%; padding-top: 0.6rem;">
                <span style="color: {logout_icon_color};">
                    {logout_icon}
                </span>
            </div>
            """, unsafe_allow_html=True)
        
        with col_logout_button:
            if st.button("Déconnexion", use_container_width=True, type="secondary"):
                StateManager.logout()
                st.rerun()

# ============================================
# 👑 INTERFACE ADMIN
# ============================================
def show_admin_interface():
    """Interface administrateur complète"""
    
    # ✅ Afficher la sidebar EN PREMIER
    render_admin_sidebar()
    
    # Récupérer la page actuelle
    current_page = StateManager.get("admin_page", "Adashboard")
    
    # Afficher le contenu de la page
    try:
        if current_page == "Adashboard":
            from app.admin.Adashboard import show_admin_dashboard
            show_admin_dashboard()
        
        elif current_page == "analytics":
            from app.admin.analytics import show_analytics
            show_analytics()
        
        elif current_page == "user_manager":
            from app.admin.user_manager import show_user_manager
            show_user_manager()
        
        elif current_page == "history":
            try:
                from app.admin.historyA import show_history
                show_history()
            except Exception as e:
                st.error(f"❌ Erreur lors du chargement de l'historique : {e}")
                import traceback
                with st.expander("🐛 Détails de l'erreur"):
                    st.code(traceback.format_exc())
        
        elif current_page == "Detection":
            from app.user.detection import show_detection
            show_detection()
        elif current_page == "Chatbot":
            from app.user.chatbot import show_chatbot
            show_chatbot()
        
        elif current_page == "site_settings":
            from app.admin.site_settings import show_site_settings
            show_site_settings()
        
        elif current_page == "chatbot_admin":
            # Admin utilise la même page chatbot que les users
            from app.user.chatbot import show_chatbot
            show_chatbot()
        
        elif current_page == "detection_admin":
            # Admin utilise la même page détection que les users
            from app.user.detection import show_detection
            show_detection()
        
        else:
            st.error(f"❌ Page non trouvée : {current_page}")
    
    except ImportError as e:
        st.error(f"❌ Erreur d'import : {e}")
        st.info(f"Vérifiez que le fichier `app/admin/{current_page}.py` existe")
    
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement de la page : {e}")
        with st.expander("🐛 Détails de l'erreur"):
            st.code(str(e))

# ============================================
# 👤 INTERFACE USER
# ============================================
def show_user_interface():
    """Interface utilisateur complète"""
    
    # ✅ Afficher la sidebar EN PREMIER
    render_user_sidebar()
    
    # Récupérer la page actuelle
    current_page = StateManager.get("user_page", "Home")
    
    # Afficher le contenu de la page
    try:
        if current_page == "Home":
            from app.user.home import show_home
            show_home()
        
        elif current_page == "Detection":
            from app.user.detection import show_detection
            show_detection()
        
        elif current_page == "Chatbot":
            from app.user.chatbot import show_chatbot
            show_chatbot()
        
        elif current_page == "Recommendations":
            from app.user.recommendations import show_recommendations
            show_recommendations()
        
        elif current_page == "Dashboard":
            from app.user.dashboard import show_dashboard
            show_dashboard()
        
        elif current_page == "History":
            from app.user.history import show_history
            show_history()
        
        elif current_page == "Reports":
            from app.user.reports import show_reports
            show_reports()
        
        elif current_page == "Aide":
            from app.user.help import show_help
            show_help()
        
        else:
            st.error(f"❌ Page non trouvée : {current_page}")
    
    except ImportError as e:
        st.error(f"❌ Erreur d'import : {e}")
        st.info(f"Vérifiez que le fichier `app/user/{current_page}.py` existe")
    
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement de la page : {e}")
        with st.expander("🐛 Détails de l'erreur"):
            st.code(str(e))

# ============================================
# 🧭 ROUTEUR PRINCIPAL
# ============================================
def main():
    """Point d'entrée principal de l'application"""
    
    # Initialiser l'état
    StateManager.init_defaults(force=False)
    
    # Router selon l'état de connexion
    if not StateManager.get("user_connected", False):
        # Non connecté → Page d'authentification
        show_auth_page()
    
    else:
        # Connecté → Interface selon le rôle
        if StateManager.get("is_admin", False):
            show_admin_interface()
        else:
            show_user_interface()

# ============================================
# 🚀 POINT D'ENTRÉE
# ============================================
if __name__ == "__main__":
    main()