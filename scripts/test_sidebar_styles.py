"""
Script de diagnostic pour vérifier les styles de la sidebar
Aide à identifier les sélecteurs CSS réels utilisés par Streamlit
"""
import streamlit as st

st.title("🔍 Diagnostic Styles Sidebar")

st.markdown("""
### Instructions pour diagnostiquer :

1. **Ouvrez les DevTools du navigateur** (F12)
2. **Allez dans l'onglet "Elements" ou "Éléments"**
3. **Sélectionnez un bouton dans la sidebar**
4. **Regardez les classes CSS** dans l'inspecteur
5. **Notez les sélecteurs** qui s'appliquent réellement

### Classes CSS probables de Streamlit :

- `.stButton > button`
- `button[data-baseweb="button"]`
- Classes dynamiques comme `.css-xxxxx`
- `[kind="primary"]` ou `[kind="secondary"]`

### Test des styles actuels :

""")

# Test bouton dans sidebar
with st.sidebar:
    st.markdown("### Test Navigation")
    if st.button("🏠 Home", key="test_home", type="primary"):
        st.write("Home clicked")
    if st.button("🔍 Detection", key="test_detection", type="secondary"):
        st.write("Detection clicked")

st.markdown("""
### CSS à vérifier dans DevTools :

Cherchez ces propriétés sur les boutons :
- `color` : Doit être `#A8A9B0`
- `background` : Doit être `rgba(42, 44, 52, 0.4)` avec `backdrop-filter: blur(10px)`
- `border` : Doit avoir une bordure translucide

Si ces styles ne sont pas appliqués, notez quels sélecteurs Streamlit utilise réellement.
""")



