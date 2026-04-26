import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Configuration de la page
st.set_page_config(page_title="Fisc-Analyst Pro", layout="wide")

# --- STYLE ET DESIGN ---
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    </style>
    """, unsafe_allow_html=True)

# --- LOGIQUE DE CALCUL ---
def calculer_ratios(df):
    # On simule l'extraction par numéros de comptes OHADA
    # Dans une version réelle, on filtrerait les colonnes 'Compte'
    data = dict(zip(df['Compte'].astype(str), df['Solde']))
    
    def get_val(prefix):
        return sum(v for k, v in data.items() if k.startswith(prefix))

    cp = get_val('10') + get_val('11') + get_val('12')
    total_bilan = sum(data.values())
    actif_circ = get_val('3') + get_val('4') + get_val('5')
    passif_circ = get_val('44') + get_val('52') # Simplifié
    ca = get_val('70')
    rn = get_val('13') # Résultat net

    ratios = {
        "Autonomie Financière": cp / total_bilan if total_bilan != 0 else 0,
        "Liquidité Générale": actif_circ / passif_circ if passif_circ != 0 else 0,
        "Marge Nette (%)": (rn / ca * 100) if ca != 0 else 0,
        "Délai Client (jours)": (get_val('41') / ca * 360) if ca != 0 else 0
    }
    return ratios

# --- INTERFACE UTILISATEUR ---
st.sidebar.title("🚀 Fisc-Analyst Pro")
menu = st.sidebar.radio("Navigation", ["Tableau de Bord", "Analyse Ratios", "Rapport Expert", "Transposition IFRS"])

st.title("Système d'Analyse Financière SYSCOHADA")

# 1. Importation des données
uploaded_file = st.sidebar.file_uploader("Importer votre Balance (Excel/CSV)", type=['csv', 'xlsx'])

if uploaded_file:
    # Lecture des données
    if uploaded_file.name.endswith('.csv'):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    
    st.success("Données importées avec succès !")
    
    # Calculs
    ratios = calculer_ratios(df)

    if menu == "Tableau de Bord":
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Autonomie Fin.", f"{ratios['Autonomie Financière']:.2f}", "Cible > 0.5")
        col2.metric("Liquidité Gén.", f"{ratios['Liquidité Générale']:.2f}", "Cible > 1.0")
        col3.metric("Marge Nette", f"{ratios['Marge Nette (%)']:.1f}%")
        col4.metric("Délai Client", f"{int(ratios['Délai Client (jours)'])} jrs")

        # Graphique de performance
        st.subheader("Performance de l'Activité")
        fig = px.bar(df[df['Compte'].astype(str).str.startswith('7')], x='Compte', y='Solde', title="Détail des Produits (Classe 7)")
        st.plotly_chart(fig, use_container_width=True)

    elif menu == "Analyse Ratios":
        st.subheader("Analyse détaillée des Ratios")
        # Jauge pour l'autonomie
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = ratios['Autonomie Financière'],
            title = {'text': "Indépendance Financière"},
            gauge = {'axis': {'range': [0, 1]},
                     'bar': {'color': "darkblue"},
                     'steps' : [
                         {'range': [0, 0.4], 'color': "red"},
                         {'range': [0.4, 0.6], 'color': "orange"},
                         {'range': [0.6, 1], 'color': "green"}]}))
        st.plotly_chart(fig_gauge)

    elif menu == "Rapport Expert":
        st.subheader("📝 Rapport de l'Expert Financier")
        st.info("Ce rapport est généré automatiquement par l'IA de Fisc-Analyst Pro.")
        
        # Logique de texte automatisé
        if ratios['Autonomie Financière'] < 0.4:
            st.error("**CONSTAT SUR LA SOLVABILITÉ :** L'entreprise présente une dépendance forte aux capitaux étrangers. Une capitalisation est recommandée.")
        else:
            st.success("**CONSTAT SUR LA SOLVABILITÉ :** La structure financière est solide. L'entreprise dispose d'une bonne capacité d'endettement.")
            
        if ratios['Délai Client (jours)'] > 90:
            st.warning("**ALERTE GESTION :** Le délai de recouvrement client est trop élevé. Risque sur la trésorerie nette.")

else:
    st.info("Veuillez importer un fichier Excel contenant deux colonnes : 'Compte' (ex: 101, 701) et 'Solde' (montant).")
