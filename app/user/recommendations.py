"""
Recommendations page with form interface
"""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chatbot.recommendation_engine import RecommendationEngine
from src.logger import setup_logger

logger = setup_logger(__name__)

def show_recommendations():
    """Display recommendations page with form - Thème bleu professionnel"""
    
    # Styles CSS professionnels
    st.markdown("""
    <style>
    /* ============================================
       SURCHARGER LES STYLES GLOBAUX DE MAIN.PY
       ============================================ */
    /* Forcer le noir pour tous les textes dans les inputs et dropdowns */
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select,
    .stSelectbox [data-baseweb="select"],
    .stSelectbox [data-baseweb="select"] *,
    .stMultiSelect [data-baseweb="select"],
    .stMultiSelect [data-baseweb="select"] * {
        color: #000000 !important;
    }
    
    /* Surcharger les variables CSS globales pour cette page */
    .stSelectbox [data-baseweb="popover"],
    .stMultiSelect [data-baseweb="popover"] {
        --text-main: #000000 !important;
        --text-muted: #000000 !important;
    }
    
    /* Forcer le noir dans tous les dropdowns - Règle très spécifique */
    [data-baseweb="popover"] *,
    [data-baseweb="popover"] li,
    [data-baseweb="popover"] span,
    [data-baseweb="popover"] div,
    [data-baseweb="popover"] a {
        color: #000000 !important;
    }
    
    .recommendations-header {
        text-align: center;
        padding: 50px 30px;
        background: linear-gradient(135deg, #162447 0%, #2563EB 50%, #162447 100%);
        border-radius: 16px;
        margin-bottom: 40px;
        box-shadow: 0 8px 32px rgba(14, 22, 40, 0.4);
        border: 1px solid rgba(37, 99, 235, 0.3);
    }
    
    .recommendations-header h1 {
        color: #E5E7EB;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.5px;
    }
    
    .recommendations-header p {
        color: #000000;
        font-size: 1.1rem;
        margin-top: 12px;
        font-weight: 400;
    }
    
    /* Règle globale pour éliminer TOUS les fonds blancs */
    .stForm *[style*="white"],
    .stForm *[style*="#fff"],
    .stForm *[style*="#ffffff"],
    .stForm div[style*="background: white"],
    .stForm div[style*="background-color: white"],
    .stForm div[style*="background: #fff"],
    .stForm div[style*="background-color: #fff"] {
        background: rgba(37, 99, 235, 0.15) !important;
        background-color: rgba(37, 99, 235, 0.15) !important;
    }
    
    .criteria-card {
        background: #162447;
        border: 1px solid rgba(37, 99, 235, 0.2);
        border-radius: 12px;
        padding: 25px;
        margin: 20px 0;
        box-shadow: 0 4px 16px rgba(14, 22, 40, 0.4);
    }
    
    .result-card {
        background: #162447;
        border: 1px solid rgba(37, 99, 235, 0.2);
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        transition: all 0.3s ease;
        border-left: 4px solid #2563EB;
    }
    
    .result-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(37, 99, 235, 0.3);
        border-color: #38BDF8;
    }
    
    /* Styles pour les champs de formulaire - Thème bleu foncé */
    /* Éliminer TOUT le blanc dans le formulaire */
    .stForm,
    .stForm > div,
    .stForm > div > div {
        background: transparent !important;
    }
    
    /* Labels - Couleur claire avec fond bleu comme "Cas d'usage" */
    .stForm label,
    .stForm p,
    .stForm .stMarkdown p {
        color: #9CA3AF !important;
        font-weight: 500 !important;
        background: rgba(37, 99, 235, 0.15) !important;
        padding: 6px 12px !important;
        border-radius: 8px !important;
        display: inline-block !important;
        margin-bottom: 8px !important;
        border: 1px solid rgba(37, 99, 235, 0.3) !important;
    }
    
    /* Éliminer les fonds blancs partout dans le formulaire */
    .stForm *[style*="background: white"],
    .stForm *[style*="background-color: white"],
    .stForm *[style*="background: #fff"],
    .stForm *[style*="background-color: #fff"],
    .stForm *[style*="background: #ffffff"],
    .stForm *[style*="background-color: #ffffff"] {
        background: rgba(37, 99, 235, 0.15) !important;
        background-color: rgba(37, 99, 235, 0.15) !important;
    }
    
    /* Champs number_input - Fond bleu avec bordure en pointillés */
    .stNumberInput > div > div > input {
        background: rgba(37, 99, 235, 0.15) !important;
        border: 2px dashed rgba(37, 99, 235, 0.5) !important;
        color: #000000 !important;
        border-radius: 8px !important;
        padding: 0.5rem 0.75rem !important;
    }
    
    .stNumberInput > div > div > input:focus {
        background: rgba(37, 99, 235, 0.25) !important;
        border: 2px dashed #2563EB !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.2) !important;
        outline: none !important;
        color: #000000 !important;
    }
    
    .stNumberInput > div > div > input::placeholder {
        color: #666666 !important;
        opacity: 0.8 !important;
    }
    
    /* Boutons + et - du number_input */
    .stNumberInput button {
        background: #2563EB !important;
        border: 1px solid #2563EB !important;
        color: #FFFFFF !important;
        border-radius: 6px !important;
    }
    
    .stNumberInput button:hover {
        background: #1D4ED8 !important;
        border-color: #1D4ED8 !important;
    }
    
    /* Champs selectbox - Fond bleu avec bordure en pointillés */
    .stSelectbox > div > div > select {
        background: rgba(37, 99, 235, 0.15) !important;
        border: 2px dashed rgba(37, 99, 235, 0.5) !important;
        color: #000000 !important;
        border-radius: 8px !important;
        padding: 0.5rem 0.75rem !important;
    }
    
    .stSelectbox > div > div > select:focus {
        background: rgba(37, 99, 235, 0.25) !important;
        border: 2px dashed #2563EB !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.2) !important;
        outline: none !important;
        color: #000000 !important;
    }
    
    .stSelectbox > div > div > select option {
        background: rgba(37, 99, 235, 0.15) !important;
        color: #000000 !important;
    }
    
    /* Dropdown BaseWeb pour selectbox - Bordure en pointillés */
    .stSelectbox [data-baseweb="select"] {
        background: rgba(37, 99, 235, 0.15) !important;
        border: 2px dashed rgba(37, 99, 235, 0.5) !important;
        border-radius: 8px !important;
    }
    
    .stSelectbox [data-baseweb="select"] > div {
        background: rgba(37, 99, 235, 0.15) !important;
        color: #000000 !important;
    }
    
    .stSelectbox [data-baseweb="select"]:focus {
        background: rgba(37, 99, 235, 0.25) !important;
        border: 2px dashed #2563EB !important;
    }
    
    /* Styles supplémentaires pour selectbox BaseWeb - Texte en noir */
    .stSelectbox [data-baseweb="select"] span,
    .stSelectbox [data-baseweb="select"] div,
    .stSelectbox [data-baseweb="select"] input {
        color: #000000 !important;
    }
    
    /* Placeholder du selectbox - Gris foncé */
    .stSelectbox [data-baseweb="select"] input::placeholder,
    .stSelectbox [data-baseweb="select"] span::placeholder {
        color: #666666 !important;
        opacity: 0.8 !important;
    }
    
    /* Dropdown menu - Fond bleu avec bordure en pointillés comme detection */
    .stSelectbox [data-baseweb="popover"] {
        background: #162447 !important;
        border: 2px dashed rgba(37, 99, 235, 0.5) !important;
        border-radius: 8px !important;
        box-shadow: 0 4px 16px rgba(14, 22, 40, 0.3) !important;
    }
    
    /* FORCER LE FOND BLEU pour TOUS les éléments du dropdown selectbox - ÉLIMINER TOUT LE BLANC */
    .stSelectbox [data-baseweb="popover"],
    .stSelectbox [data-baseweb="popover"] *,
    .stSelectbox [data-baseweb="popover"] *::before,
    .stSelectbox [data-baseweb="popover"] *::after,
    .stSelectbox [data-baseweb="popover"] [style*="color"],
    .stSelectbox [data-baseweb="popover"] [style*="color"] *,
    .stSelectbox [data-baseweb="popover"] [style*="background"],
    .stSelectbox [data-baseweb="popover"] [style*="background"] * {
        background: #162447 !important;
        background-color: #162447 !important;
        color: #000000 !important;
    }
    
    /* Surcharger spécifiquement les styles inline - Forcer fond bleu */
    .stSelectbox [data-baseweb="popover"] [style*="white"],
    .stSelectbox [data-baseweb="popover"] [style*="#fff"],
    .stSelectbox [data-baseweb="popover"] [style*="#ffffff"] {
        background: #162447 !important;
        background-color: #162447 !important;
        color: #000000 !important;
    }
    
    .stSelectbox [data-baseweb="popover"] li {
        background: #162447 !important;
        color: #000000 !important;
        padding: 8px 12px !important;
        font-weight: 500 !important;
        border-radius: 4px !important;
        margin: 2px 0 !important;
    }
    
    .stSelectbox [data-baseweb="popover"] li:hover {
        background: rgba(37, 99, 235, 0.3) !important;
        color: #000000 !important;
    }
    
    /* Texte dans le dropdown - FORCER NOIR avec fond bleu */
    .stSelectbox [data-baseweb="popover"] ul,
    .stSelectbox [data-baseweb="popover"] div,
    .stSelectbox [data-baseweb="popover"] span,
    .stSelectbox [data-baseweb="popover"] a,
    .stSelectbox [data-baseweb="popover"] button,
    .stSelectbox [data-baseweb="popover"] p,
    .stSelectbox [data-baseweb="popover"] text {
        background: #162447 !important;
        background-color: #162447 !important;
        color: #000000 !important;
    }
    
    /* Texte des options dans le dropdown - FORCER NOIR */
    .stSelectbox [data-baseweb="popover"] li > *,
    .stSelectbox [data-baseweb="popover"] li span,
    .stSelectbox [data-baseweb="popover"] li div,
    .stSelectbox [data-baseweb="popover"] li a {
        color: #000000 !important;
    }
    
    /* Items sélectionnés dans le dropdown - FORCER NOIR avec fond bleu */
    .stSelectbox [data-baseweb="popover"] li[aria-selected="true"],
    .stSelectbox [data-baseweb="popover"] li[data-highlighted="true"],
    .stSelectbox [data-baseweb="popover"] li[aria-selected="true"] *,
    .stSelectbox [data-baseweb="popover"] li[data-highlighted="true"] * {
        background: rgba(37, 99, 235, 0.4) !important;
        background-color: rgba(37, 99, 235, 0.4) !important;
        color: #000000 !important;
        font-weight: 600 !important;
    }
    
    /* Champs multiselect - Fond bleu avec bordure en pointillés - Éliminer tout le blanc */
    .stMultiSelect {
        background: rgba(37, 99, 235, 0.15) !important;
    }
    
    .stMultiSelect > div {
        background: rgba(37, 99, 235, 0.15) !important;
    }
    
    .stMultiSelect > div > div {
        background: rgba(37, 99, 235, 0.15) !important;
        border: 2px dashed rgba(37, 99, 235, 0.5) !important;
        border-radius: 8px !important;
    }
    
    .stMultiSelect > div > div > div {
        background: rgba(37, 99, 235, 0.15) !important;
        color: #E5E7EB !important;
    }
    
    .stMultiSelect > div > div > div:focus {
        background: rgba(37, 99, 235, 0.25) !important;
        border: 2px dashed #2563EB !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.2) !important;
    }
    
    /* BaseWeb select - Fond bleu avec bordure en pointillés, pas de blanc */
    .stMultiSelect [data-baseweb="select"] {
        background: rgba(37, 99, 235, 0.15) !important;
        border: 2px dashed rgba(37, 99, 235, 0.5) !important;
        border-radius: 8px !important;
    }
    
    .stMultiSelect [data-baseweb="select"] > div {
        background: rgba(37, 99, 235, 0.15) !important;
        color: #000000 !important;
    }
    
    .stMultiSelect [data-baseweb="select"] > div > div {
        background: rgba(37, 99, 235, 0.15) !important;
        color: #000000 !important;
    }
    
    .stMultiSelect [data-baseweb="select"] input {
        background: rgba(37, 99, 235, 0.15) !important;
        color: #E5E7EB !important;
    }
    
    .stMultiSelect [data-baseweb="select"] input::placeholder {
        color: #000000 !important;
        opacity: 0.8 !important;
    }
    
    /* Texte visible dans multiselect - Noir */
    .stMultiSelect [data-baseweb="select"] span,
    .stMultiSelect [data-baseweb="select"] div,
    .stMultiSelect [data-baseweb="select"] p,
    .stMultiSelect [data-baseweb="select"] input {
        color: #000000 !important;
    }
    
    /* Texte "Choose options" dans multiselect - Noir */
    .stMultiSelect [data-baseweb="select"] > div > div {
        color: #000000 !important;
    }
    
    .stMultiSelect [data-baseweb="select"] input::placeholder {
        color: #666666 !important;
        opacity: 0.8 !important;
    }
    
    /* Éliminer tous les fonds blancs dans multiselect - Forcer le bleu */
    .stMultiSelect * {
        background-color: rgba(37, 99, 235, 0.15) !important;
        background: rgba(37, 99, 235, 0.15) !important;
    }
    
    .stMultiSelect [data-baseweb="select"],
    .stMultiSelect [data-baseweb="select"] * {
        background-color: rgba(37, 99, 235, 0.15) !important;
        background: rgba(37, 99, 235, 0.15) !important;
    }
    
    /* Zone de liste des options sélectionnées - Pas de blanc */
    .stMultiSelect ul,
    .stMultiSelect li,
    .stMultiSelect div[role="listbox"],
    .stMultiSelect div[role="option"],
    .stMultiSelect div[style*="white"],
    .stMultiSelect div[style*="background: white"],
    .stMultiSelect div[style*="background-color: white"] {
        background: rgba(37, 99, 235, 0.15) !important;
        background-color: rgba(37, 99, 235, 0.15) !important;
        color: #000000 !important;
    }
    
    /* Override pour tous les éléments qui pourraient être blancs */
    .stMultiSelect div[style*="background"],
    .stMultiSelect div[style*="background-color"] {
        background: rgba(37, 99, 235, 0.15) !important;
        background-color: rgba(37, 99, 235, 0.15) !important;
    }
    
    /* Dropdown menu pour multiselect - Fond bleu avec bordure en pointillés comme detection */
    .stMultiSelect [data-baseweb="popover"] {
        background: #162447 !important;
        border: 2px dashed rgba(37, 99, 235, 0.5) !important;
        border-radius: 8px !important;
        box-shadow: 0 4px 16px rgba(14, 22, 40, 0.3) !important;
    }
    
    /* FORCER LE FOND BLEU pour TOUS les éléments du dropdown multiselect - ÉLIMINER TOUT LE BLANC */
    .stMultiSelect [data-baseweb="popover"],
    .stMultiSelect [data-baseweb="popover"] *,
    .stMultiSelect [data-baseweb="popover"] *::before,
    .stMultiSelect [data-baseweb="popover"] *::after,
    .stMultiSelect [data-baseweb="popover"] [style*="color"],
    .stMultiSelect [data-baseweb="popover"] [style*="color"] *,
    .stMultiSelect [data-baseweb="popover"] [style*="background"],
    .stMultiSelect [data-baseweb="popover"] [style*="background"] * {
        background: #162447 !important;
        background-color: #162447 !important;
        color: #000000 !important;
    }
    
    /* Surcharger spécifiquement les styles inline - Forcer fond bleu */
    .stMultiSelect [data-baseweb="popover"] [style*="white"],
    .stMultiSelect [data-baseweb="popover"] [style*="#fff"],
    .stMultiSelect [data-baseweb="popover"] [style*="#ffffff"] {
        background: #162447 !important;
        background-color: #162447 !important;
        color: #000000 !important;
    }
    
    .stMultiSelect [data-baseweb="popover"] li {
        background: #162447 !important;
        color: #000000 !important;
        padding: 8px 12px !important;
        font-weight: 500 !important;
        border-radius: 4px !important;
        margin: 2px 0 !important;
    }
    
    .stMultiSelect [data-baseweb="popover"] li:hover {
        background: rgba(37, 99, 235, 0.3) !important;
        color: #000000 !important;
    }
    
    /* Texte dans le dropdown multiselect - FORCER NOIR avec fond bleu */
    .stMultiSelect [data-baseweb="popover"] ul,
    .stMultiSelect [data-baseweb="popover"] div,
    .stMultiSelect [data-baseweb="popover"] span,
    .stMultiSelect [data-baseweb="popover"] a,
    .stMultiSelect [data-baseweb="popover"] button,
    .stMultiSelect [data-baseweb="popover"] p,
    .stMultiSelect [data-baseweb="popover"] text {
        background: #162447 !important;
        background-color: #162447 !important;
        color: #000000 !important;
    }
    
    /* Texte des options dans le dropdown multiselect - FORCER NOIR */
    .stMultiSelect [data-baseweb="popover"] li > *,
    .stMultiSelect [data-baseweb="popover"] li span,
    .stMultiSelect [data-baseweb="popover"] li div,
    .stMultiSelect [data-baseweb="popover"] li a {
        color: #000000 !important;
    }
    
    /* Items sélectionnés dans le dropdown multiselect - FORCER NOIR avec fond bleu */
    .stMultiSelect [data-baseweb="popover"] li[aria-selected="true"],
    .stMultiSelect [data-baseweb="popover"] li[data-highlighted="true"],
    .stMultiSelect [data-baseweb="popover"] li[aria-selected="true"] *,
    .stMultiSelect [data-baseweb="popover"] li[data-highlighted="true"] * {
        background: rgba(37, 99, 235, 0.4) !important;
        background-color: rgba(37, 99, 235, 0.4) !important;
        color: #000000 !important;
        font-weight: 600 !important;
    }
    
    /* Tags sélectionnés dans multiselect */
    .stMultiSelect [data-baseweb="tag"] {
        background: rgba(37, 99, 235, 0.3) !important;
        color: #E5E7EB !important;
        border: 1px solid rgba(37, 99, 235, 0.5) !important;
    }
    
    /* Zone de liste des options sélectionnées */
    .stMultiSelect ul,
    .stMultiSelect li {
        background: rgba(37, 99, 235, 0.15) !important;
        color: #000000 !important;
    }
    
    /* Caption */
    .stCaption {
        color: #000000 !important;
    }
    
    /* Bouton de recherche */
    .stForm .stButton > button {
        background: #2563EB !important;
        border: 1px solid #2563EB !important;
        color: #FFFFFF !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        padding: 0.75rem 2rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.4) !important;
    }
    
    .stForm .stButton > button:hover {
        background: #1D4ED8 !important;
        border-color: #38BDF8 !important;
        box-shadow: 0 6px 20px rgba(56, 189, 248, 0.4) !important;
        transform: translateY(-2px) !important;
    }
    
    /* Override pour tous les textes dans le formulaire - Sauf les labels */
    .stForm *:not(label) {
        color: #000000 !important;
    }
    
    .stForm label {
        color: #9CA3AF !important;
    }
    
    /* Ajuster les labels des champs - Fond bleu comme "Cas d'usage" */
    .stNumberInput label,
    .stSelectbox label,
    .stMultiSelect label {
        color: #9CA3AF !important;
        font-weight: 500 !important;
        background: rgba(37, 99, 235, 0.15) !important;
        padding: 6px 12px !important;
        border-radius: 8px !important;
        display: inline-block !important;
        margin-bottom: 8px !important;
        border: 1px solid rgba(37, 99, 235, 0.3) !important;
    }
    
    /* Éliminer TOUT le blanc dans la page recommendations - Règles globales */
    /* Conteneurs principaux */
    .main .block-container {
        background: #0E1628 !important;
    }
    
    /* Expanders - Fond bleu */
    .streamlit-expanderHeader {
        background: #162447 !important;
        color: #E5E7EB !important;
        border: 1px solid rgba(37, 99, 235, 0.2) !important;
    }
    
    .streamlit-expanderContent {
        background: #162447 !important;
        color: #E5E7EB !important;
    }
    
    /* Dataframes et tables - Fond bleu */
    .dataframe {
        background: #162447 !important;
        color: #E5E7EB !important;
    }
    
    .dataframe thead {
        background: rgba(37, 99, 235, 0.2) !important;
        color: #E5E7EB !important;
    }
    
    .dataframe tbody tr {
        background: #162447 !important;
        color: #E5E7EB !important;
    }
    
    .dataframe tbody tr:nth-child(even) {
        background: rgba(22, 36, 71, 0.5) !important;
    }
    
    /* Tabs - Fond bleu */
    .stTabs [data-baseweb="tab-list"] {
        background: #162447 !important;
        border-bottom: 1px solid rgba(37, 99, 235, 0.2) !important;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: #162447 !important;
        color: #E5E7EB !important;
    }
    
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background: rgba(37, 99, 235, 0.3) !important;
        color: #E5E7EB !important;
        border-bottom: 2px solid #2563EB !important;
    }
    
    /* Info boxes - Fond bleu */
    .stInfo,
    .stSuccess,
    .stWarning,
    .stError {
        background: rgba(22, 36, 71, 0.6) !important;
        border-left: 4px solid rgba(37, 99, 235, 0.5) !important;
        color: #E5E7EB !important;
    }
    
    /* Override global pour tous les éléments blancs */
    *[style*="background: white"],
    *[style*="background-color: white"],
    *[style*="background: #fff"],
    *[style*="background-color: #fff"],
    *[style*="background: #ffffff"],
    *[style*="background-color: #ffffff"] {
        background: #162447 !important;
        background-color: #162447 !important;
    }
    
    /* Conteneurs Streamlit généraux */
    [data-testid="stVerticalBlock"] > div,
    [data-testid="stHorizontalBlock"] > div {
        background: transparent !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header professionnel
    st.markdown("""
    <div class='recommendations-header'>
        <h1>🎯 Recommandations de Voitures</h1>
        <p>Trouvez la voiture idéale selon vos critères</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize recommendation engine
    if "recommendation_engine" not in st.session_state:
        st.session_state.recommendation_engine = RecommendationEngine()
    
    engine = st.session_state.recommendation_engine
    
    # Default values (used if user doesn't change them)
    DEFAULT_MAX_PRICE = 30000
    DEFAULT_MIN_MPG = 30
    DEFAULT_MIN_HORSEPOWER = 100
    DEFAULT_MIN_SEATS = 5
    
    # Create form for criteria - Style professionnel
    st.markdown("""
    <div class='criteria-card'>
        <h3 style='color: #E5E7EB; font-size: 1.3rem; font-weight: 600; margin-bottom: 20px;'>📋 Critères de recherche</h3>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("recommendation_form", clear_on_submit=False):
        st.caption("💡 Les valeurs par défaut sont utilisées. Mettez 0 pour ignorer un critère (aucune contrainte).")
        
        col1, col2 = st.columns(2)
        
        with col1:
            max_price = st.number_input(
                "💰 Budget maximum (€)",
                min_value=0,
                max_value=200000,
                value=DEFAULT_MAX_PRICE,
                step=1000,
                help="Prix maximum que vous souhaitez payer (mettez 0 pour aucune limite)"
            )
            
            min_mpg = st.number_input(
                "⛽ Consommation minimale (MPG)",
                min_value=0,
                max_value=200,
                value=DEFAULT_MIN_MPG,
                step=1,
                help="Consommation minimale souhaitée (mettez 0 pour aucune contrainte)"
            )
            
            min_horsepower = st.number_input(
                "⚡ Puissance minimale (CV)",
                min_value=0,
                max_value=1000,
                value=DEFAULT_MIN_HORSEPOWER,
                step=10,
                help="Puissance minimale souhaitée (mettez 0 pour aucune contrainte)"
            )
        
        with col2:
            category = st.selectbox(
                "🚗 Catégorie",
                options=["", "hatchback", "sedan", "suv", "coupe", "wagon", "convertible", "minivan", "pickup"],
                help="Type de voiture recherché (laissez vide si non pertinent)"
            )
            
            min_seats = st.number_input(
                "👥 Nombre de places minimum",
                min_value=0,
                max_value=9,
                value=DEFAULT_MIN_SEATS,
                step=1,
                help="Nombre minimum de places nécessaires (mettez 0 pour aucune contrainte)"
            )
            
            fuel_type = st.selectbox(
                "⛽ Type de carburant",
                options=["", "hybrid", "electric", "diesel", "regular unleaded", "premium unleaded"],
                help="Type de carburant préféré (laissez vide si non pertinent)"
            )
        
        use_cases = st.multiselect(
            "🎯 Cas d'usage",
            options=["économique", "city", "family", "sport", "outdoor", "luxury", "commute"],
            help="Sélectionnez les cas d'usage qui vous intéressent (laissez vide si non pertinent)"
        )
        
        submitted = st.form_submit_button("🔍 Rechercher", use_container_width=True)
    
    # Process form submission
    if submitted:
        # Build criteria dictionary
        # Use default values if not changed, but ignore if user explicitly sets to 0
        criteria = {}
        
        # Add max_price if not 0 (0 means no constraint)
        if max_price > 0:
            criteria["max_price"] = float(max_price)
        
        # Add min_mpg if not 0 (0 means no constraint)
        if min_mpg > 0:
            criteria["min_mpg"] = float(min_mpg)
        
        # Add min_horsepower if not 0 (0 means no constraint)
        if min_horsepower > 0:
            criteria["min_horsepower"] = float(min_horsepower)
        
        # Add category if user selected one (not empty)
        if category:
            criteria["category"] = category
        
        # Add min_seats if not 0 (0 means no constraint)
        if min_seats > 0:
            criteria["min_seats"] = int(min_seats)
        
        # Add fuel_type if user selected one (not empty)
        if fuel_type:
            criteria["fuel_type"] = fuel_type
        
        # Add use_cases if user selected at least one
        if use_cases:
            criteria["use_cases"] = use_cases
        
        if not criteria:
            st.warning("⚠️ Veuillez remplir au moins un critère de recherche (ou laissez les valeurs par défaut).")
        else:
            # Show loading spinner
            with st.spinner("🔍 Recherche de voitures correspondant à vos critères..."):
                # Perform dynamic matching
                matches = engine.match_cars_by_criteria(criteria, limit=20)
            
            if matches:
                st.success(f"✅ {len(matches)} voiture(s) trouvée(s) correspondant à vos critères")
                
                # Display results
                st.markdown("---")
                st.markdown("### 🏆 Résultats (triés par pertinence)")
                
                # Create tabs for different views
                tab1, tab2 = st.tabs(["📊 Vue détaillée", "📋 Vue compacte"])
                
                with tab1:
                    # Detailed view with cards
                    for i, match in enumerate(matches, 1):
                        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"#{i}"
                        
                        with st.container():
                            col1, col2, col3 = st.columns([3, 2, 1])
                            
                            with col1:
                                st.markdown(f"### {medal} {match['brand']} {match['model']}")
                                
                                # Key specifications
                                specs_cols = st.columns(3)
                                with specs_cols[0]:
                                    if match.get("price"):
                                        # Format price as integer without decimal points
                                        price_int = int(match['price'])
                                        st.metric("💰 Prix", f"{price_int}€")
                                with specs_cols[1]:
                                    if match.get("mpg"):
                                        st.metric("⛽ MPG", f"{match['mpg']}")
                                with specs_cols[2]:
                                    if match.get("horsepower"):
                                        st.metric("⚡ Puissance", f"{match['horsepower']} CV")
                                
                                # Additional details
                                details = []
                                if match.get("year"):
                                    details.append(f"Année: {match['year']}")
                                if match.get("category"):
                                    details.append(f"Catégorie: {match['category']}")
                                if match.get("seats"):
                                    details.append(f"Places: {match['seats']}")
                                if match.get("fuel_type"):
                                    details.append(f"Carburant: {match['fuel_type']}")
                                
                                if details:
                                    st.caption(" • ".join(details))
                                
                                # Match details
                                if match.get("match_details"):
                                    with st.expander("📋 Détails de correspondance"):
                                        for key, value in match["match_details"].items():
                                            st.write(f"**{key.replace('_', ' ').title()}**: {value}")
                            
                            st.markdown("---")
                
                with tab2:
                    # Compact table view
                    import pandas as pd
                    
                    # Prepare data for table
                    table_data = []
                    for i, match in enumerate(matches, 1):
                        # Format price as integer without decimal points
                        price_display = "N/A"
                        if match.get("price"):
                            price_int = int(match['price'])
                            price_display = f"{price_int}"
                        
                        table_data.append({
                            "Rang": i,
                            "Marque": match["brand"],
                            "Modèle": match["model"],
                            "Prix (€)": price_display,
                            "MPG": match.get("mpg", "N/A"),
                            "Puissance (CV)": match.get("horsepower", "N/A"),
                            "Catégorie": match.get("category", "N/A"),
                            "Places": match.get("seats", "N/A")
                        })
                    
                    df = pd.DataFrame(table_data)
                    st.dataframe(df, use_container_width=True, hide_index=True)
                
                # Summary statistics
                st.markdown("---")
                st.markdown("### 📊 Statistiques des résultats")
                
                stat_cols = st.columns(3)
                with stat_cols[0]:
                    prices = [m.get("price") for m in matches if m.get("price")]
                    if prices:
                        avg_price = sum(prices) / len(prices)
                        # Format as integer without decimal points
                        avg_price_int = int(avg_price)
                        st.metric("Prix moyen", f"{avg_price_int}€")
                    else:
                        st.metric("Prix moyen", "N/A")
                with stat_cols[1]:
                    mpgs = [m.get("mpg") for m in matches if m.get("mpg")]
                    if mpgs:
                        avg_mpg = sum(mpgs) / len(mpgs)
                        st.metric("MPG moyen", f"{avg_mpg:.1f}")
                    else:
                        st.metric("MPG moyen", "N/A")
                with stat_cols[2]:
                    st.metric("Nombre de résultats", len(matches))
            else:
                st.warning("⚠️ Aucune voiture trouvée correspondant à vos critères. Essayez d'élargir vos critères de recherche.")
                
                # Suggest adjustments
                st.info("💡 Suggestions :\n"
                       "- Augmentez votre budget maximum\n"
                       "- Réduisez la consommation minimale\n"
                       "- Essayez une autre catégorie\n"
                       "- Réduisez le nombre de places minimum")
    
    # Show help section
    with st.expander("ℹ️ Comment utiliser cette page"):
        st.markdown("""
        **Cette page vous permet de rechercher des voitures selon vos critères précis :**
        
        1. **Budget maximum** : Le prix maximum que vous souhaitez payer
        2. **Consommation minimale** : La consommation minimale souhaitée (en MPG)
        3. **Puissance minimale** : La puissance minimale souhaitée (en CV)
        4. **Catégorie** : Le type de voiture (hatchback, sedan, SUV, etc.)
        5. **Nombre de places** : Le nombre minimum de places nécessaires
        6. **Type de carburant** : Le type de carburant préféré
        7. **Cas d'usage** : Les situations d'utilisation (économique, familiale, sport, etc.)
        
        **Le système calcule la pertinence de chaque voiture** basé sur vos critères.
        Les résultats sont triés par pertinence décroissante (les meilleures correspondances en premier).
        
        💡 **Astuce** : Vous pouvez aussi utiliser le chatbot pour des recommandations en langage naturel !
        """)



