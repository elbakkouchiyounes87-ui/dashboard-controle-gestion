import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from auth import verifier_authentification, afficher_bouton_deconnexion
from style import appliquer_theme_cockpit_dark

# 1. Configuration & Sécurité
st.set_page_config(
    page_title="Contrôle de Gestion Sociale - Atlas Production Maroc",
    page_icon="👥",
    layout="wide"
)

appliquer_theme_cockpit_dark()
verifier_authentification()
afficher_bouton_deconnexion()

# En-tête
st.title("👥 Contrôle de Gestion Sociale & RH — Atlas Production Maroc (2024)")
st.caption("Simulation interactive de la masse salariale, charges patronales, tableau de bord social, ROI formation et scénarios (Q1 à Q14).")

# 2. Barre latérale : Paramètres centraux modifiables
with st.sidebar:
    st.header("⚙️ Paramètres du Cas Atlas")
    ca_2024 = st.number_input("Chiffre d'affaires 2024 (DH)", value=18_000_000, step=500_000)
    mois_effet = st.slider("Mois d'effet (hausse & recrutements)", 1, 12, 7, help="7 = Juillet")
    nb_mois_s1 = mois_effet - 1
    nb_mois_s2 = 12 - nb_mois_s1

    hausse_pct = st.slider("Hausse des salaires fixes (%)", 0.0, 10.0, 3.0, step=0.5) / 100.0
    plafond_mensuel = st.number_input("Plafond mensuel par salarié (DH)", value=6_000, step=500)
    taux_sous_plafond = st.number_input("Taux charges sous plafond (%)", value=8.98, step=0.1) / 100.0
    taux_tout_brut = st.number_input("Taux charges sur tout le brut (%)", value=12.11, step=0.1) / 100.0

    st.divider()
    st.subheader("👥 Effectifs & Recrutements")
    recrues_prod = st.number_input("Recrutements Production", 0, 20, 4)
    depenses_sociales = st.number_input("Dépenses sociales (DH)", value=220_000, step=10_000)
    frais_recrutement = st.number_input("Frais de recrutement (DH)", value=20_000, step=5_000)

# 3. Données de base par catégorie (Janvier 2024)
categories = ["Production", "Admin. / technique", "Cadres"]
eff_init = np.array([30, 15, 5])
recrues = np.array([recrues_prod, 0, 0])
fixe_jan = np.array([4_500.0, 7_000.0, 12_000.0])
prime_jan = np.array([200.0, 300.0, 600.0])

# Q1 : Masse salariale initiale
brut_mens_jan_cat = eff_init * (fixe_jan + prime_jan)
brut_mens_jan_tot = brut_mens_jan_cat.sum()
masse_init_12m = brut_mens_jan_tot * 12

# Q2 & Q3 : Masse salariale brute annuelle 2024
eff_s2 = eff_init + recrues
brut_mens_s2_cat = eff_s2 * (fixe_jan * (1 + hausse_pct) + prime_jan)
brut_mens_s2_tot = brut_mens_s2_cat.sum()

masse_s1_cat = brut_mens_jan_cat * nb_mois_s1
masse_s2_cat = brut_mens_s2_cat * nb_mois_s2
masse_2024_cat = masse_s1_cat + masse_s2_cat
masse_2024_tot = masse_2024_cat.sum()

salaire_recrue_mens = fixe_jan[0] * (1 + hausse_pct) + prime_jan[0]
cout_une_recrue = salaire_recrue_mens * nb_mois_s2
cout_recrues_tot = cout_une_recrue * recrues_prod

# Q4 : Base plafonnée & Charges patronales
base_plaf_s1_cat = eff_init * np.minimum(fixe_jan + prime_jan, plafond_mensuel)
base_plaf_s2_cat = eff_s2 * np.minimum(fixe_jan * (1 + hausse_pct) + prime_jan, plafond_mensuel)
base_plaf_ann_cat = base_plaf_s1_cat * nb_mois_s1 + base_plaf_s2_cat * nb_mois_s2
base_plaf_ann_tot = base_plaf_ann_cat.sum()

charges_plaf_cat = base_plaf_ann_cat * taux_sous_plafond
charges_brut_cat = masse_2024_cat * taux_tout_brut
charges_tot_cat = charges_plaf_cat + charges_brut_cat
charges_2024_tot = charges_tot_cat.sum()
taux_effectif_tot = charges_2024_tot / masse_2024_tot if masse_2024_tot > 0 else 0

# Q5 & Q6 : Budget global & Ratios
autres_couts = depenses_sociales + frais_recrutement
budget_global = masse_2024_tot + charges_2024_tot + autres_couts
etp_moyen = (eff_init.sum() * nb_mois_s1 + eff_s2.sum() * nb_mois_s2) / 12.0
cout_charge_etp = (masse_2024_tot + charges_2024_tot) / etp_moyen if etp_moyen > 0 else 0
ratio_budget_ca = budget_global / ca_2024 if ca_2024 > 0 else 0

# Q7 & Q8 : Décomposition des effets & Report 2025
sal_ann_moy_init = masse_init_12m / eff_init.sum()
effet_volume = (etp_moyen - eff_init.sum()) * sal_ann_moy_init
effet_structure = cout_recrues_tot - effet_volume
effet_hausse = (eff_init * fixe_jan).sum() * hausse_pct * nb_mois_s2
variation_totale = masse_2024_tot - masse_init_12m

masse_2025_report = brut_mens_s2_tot * 12
effet_report_2025 = masse_2025_report - masse_2024_tot

# 4. Onglets de Navigation
tab_kpi, tab_variations, tab_social, tab_scenarios, tab_t3 = st.tabs([
    "💰 Budget & Charges (Q1–Q6)",
    "📊 Effets & Report 2025 (Q7–Q8)",
    "🎯 Tableau Social & ROI (Q9–Q11)",
    "🔀 Scénarios A / B (Q12)",
    "📉 Écart T3 & Limites (Q13–Q14)"
])

# --- ONGLET 1 : BUDGET & CHARGES (Q1 à Q6) ---
with tab_kpi:
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Masse Brute 2024", f"{masse_2024_tot:,.0f} DH".replace(",", " "), f"+{variation_totale:,.0f} DH vs init.")
    k2.metric("Charges Patronales", f"{charges_2024_tot:,.0f} DH".replace(",", " "), f"Taux effectif : {taux_effectif_tot*100:.2f}%")
    k3.metric("Budget Global RH", f"{budget_global:,.0f} DH".replace(",", " "), f"{ratio_budget_ca*100:.2f}% du CA")
    k4.metric("Coût Chargé / ETP", f"{cout_charge_etp:,.0f} DH".replace(",", " "), f"ETP moyen : {etp_moyen:.1f}")

    st.divider()
    col1, col2 = st.columns([1.3, 1])
    with col1:
        st.subheader("Détail Annuel par Catégorie (Q3 & Q4)")
        df_cat = pd.DataFrame({
            "Catégorie": categories,
            "Eff. Janv.": eff_init,
            "Eff. S2": eff_s2,
            "Masse Brute (DH)": masse_2024_cat,
            "Base Plafonnée (DH)": base_plaf_ann_cat,
            "Charges Totales (DH)": charges_tot_cat,
            "Taux Effectif (%)": (charges_tot_cat / masse_2024_cat) * 100
        })
        st.dataframe(df_cat.style.format({
            "Masse Brute (DH)": "{:,.0f}",
            "Base Plafonnée (DH)": "{:,.0f}",
            "Charges Totales (DH)": "{:,.0f}",
            "Taux Effectif (%)": "{:.2f}%"
        }), use_container_width=True)
    with col2:
        fig_pie = px.pie(
            names=["Masse Brute", "Charges Patronales", "Dépenses Sociales", "Recrutement"],
            values=[masse_2024_tot, charges_2024_tot, depenses_sociales, frais_recrutement],
            hole=0.45,
            title="Structure du Budget Global RH 2024",
            color_discrete_sequence=["#1E3A8A", "#0284C7", "#10B981", "#F59E0B"]
        )
        st.plotly_chart(fig_pie, use_container_width=True)

# --- ONGLET 2 : EFFETS & REPORT 2025 (Q7 & Q8) ---
with tab_variations:
    st.subheader("Décomposition de la Variation de Masse Salariale (Q7)")
    fig_wf = go.Figure(go.Waterfall(
        orientation="v",
        measure=["absolute", "relative", "relative", "relative", "total"],
        x=["Masse Initiale", "Effet Volume", "Effet Structure", "Effet Hausse", "Masse 2024"],
        y=[masse_init_12m, effet_volume, effet_structure, effet_hausse, masse_2024_tot],
        text=[f"{masse_init_12m:,.0f}", f"{effet_volume:+,.0f}", f"{effet_structure:+,.0f}", f"{effet_hausse:+,.0f}", f"{masse_2024_tot:,.0f}"],
        textposition="outside",
        increasing={"marker": {"color": "#10B981"}},
        decreasing={"marker": {"color": "#EF4444"}},
        totals={"marker": {"color": "#1E3A8A"}}
    ))
    fig_wf.update_layout(title="Pont de la Masse Salariale Brute (DH)", showlegend=False)
    st.plotly_chart(fig_wf, use_container_width=True)

    r1, r2, r3 = st.columns(3)
    r1.metric("Masse 2024", f"{masse_2024_tot:,.0f} DH".replace(",", " "))
    r2.metric("Masse 2025 (Base Décembre)", f"{masse_2025_report:,.0f} DH".replace(",", " "))
    r3.metric("Effet de Report sur 2025 (Q8)", f"+{effet_report_2025:,.0f} DH".replace(",", " "))

# --- ONGLET 3 : TABLEAU DE BORD SOCIAL & ROI (Q9 à Q11) ---
with tab_social:
    st.subheader("Tableau de Bord Social — Statut des 6 Indicateurs (Q9)")
    df_soc = pd.DataFrame({
        "Indicateur": ["Absentéisme", "Non-conformités", "Rotation du personnel", "Formation cumulée", "Postes critiques sécurisés", "Climat favorable"],
        "Sens favorable": ["Bas", "Bas", "Bas", "Haut", "Haut", "Haut"],
        "Objectif": ["3,00 %", "2,40 %", "1,50 %", "70,00 %", "75,00 %", "80,00 %"],
        "Observé": ["4,00 %", "3,00 %", "0,00 %", "66,67 %", "62,50 %", "80,95 %"],
        "Statut": ["Non atteint", "Non atteint", "Atteint", "Non atteint", "Non atteint", "Atteint"]
    })
    st.dataframe(df_soc, use_container_width=True)

    st.divider()
    st.subheader("Valorisation des Écarts & ROI du Projet de Formation (Q10 & Q11)")
    cout_horaire = cout_charge_etp / 1920.0
    ecart_abs = (eff_s2.sum() * 1920 * (0.04 - 0.03)) * cout_horaire
    ecart_qual = (48_000 * (0.03 - 0.024)) * 120.0
    cout_projet = st.number_input("Coût du projet de formation ciblée (DH)", value=29_000, step=1_000)
    gain_net = ecart_qual - cout_projet
    roi_pct = (gain_net / cout_projet) * 100 if cout_projet > 0 else 0

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Coût horaire chargé", f"{cout_horaire:.2f} DH/h")
    s2.metric("Coût Absentéisme", f"{ecart_abs:,.0f} DH".replace(",", " "))
    s3.metric("Coût Non-Qualité", f"{ecart_qual:,.0f} DH".replace(",", " "))
    s4.metric("ROI Formation", f"{roi_pct:.2f}%", f"Gain net : {gain_net:+,.0f} DH")

# --- ONGLET 4 : COMPARAISON DES SCÉNARIOS (Q12) ---
with tab_scenarios:
    st.subheader("Comparaison des Scénarios de Gestion (Q12)")
    # Scénario A : Recruter en octobre (3 mois au lieu de 6)
    diff_a_brut = -(recrues_prod * salaire_recrue_mens * 3)
    masse_a = masse_2024_tot + diff_a_brut
    charges_a = (base_plaf_ann_tot + diff_a_brut) * taux_sous_plafond + masse_a * taux_tout_brut
    budget_a = masse_a + charges_a + autres_couts

    # Scénario B : Heures supplémentaires (+20 000 DH)
    diff_b_brut = 20_000.0
    masse_b = masse_2024_tot + diff_b_brut
    charges_b = (base_plaf_ann_tot + diff_b_brut) * taux_sous_plafond + masse_b * taux_tout_brut
    budget_b = masse_b + charges_b + autres_couts

    df_scen = pd.DataFrame({
        "Indicateur": ["Masse salariale brute", "Charges patronales", "Autres coûts", "Budget global", "Écart vs Base", "Budget ÷ CA"],
        "Base (Juillet)": [f"{masse_2024_tot:,.0f}", f"{charges_2024_tot:,.0f}", f"{autres_couts:,.0f}", f"{budget_global:,.0f} DH", "0 DH", f"{ratio_budget_ca*100:.2f}%"],
        "A : Recruter en Oct.": [f"{masse_a:,.0f}", f"{charges_a:,.0f}", f"{autres_couts:,.0f}", f"{budget_a:,.0f} DH", f"{budget_a-budget_global:+,.0f} DH", f"{budget_a/ca_2024*100:.2f}%"],
        "B : Heures Sup.": [f"{masse_b:,.0f}", f"{charges_b:,.0f}", f"{autres_couts:,.0f}", f"{budget_b:,.0f} DH", f"{budget_b-budget_global:+,.0f} DH", f"{budget_b/ca_2024*100:.2f}%"]
    })
    st.dataframe(df_scen, use_container_width=True)

# --- ONGLET 5 : ÉCART T3 & LIMITES (Q13 & Q14) ---
with tab_t3:
    st.subheader("Analyse de l'Écart Budgétaire du 3e Trimestre (Q13)")
    bud_t3_brut = brut_mens_s2_tot * 3
    real_t3_brut = 1_035_000.0
    bud_t3_ch = (base_plaf_s2_cat.sum() * 3) * taux_sous_plafond + bud_t3_brut * taux_tout_brut
    real_t3_ch = 202_804.0

    t1, t2, t3 = st.columns(3)
    t1.metric("Écart Brut T3", f"{real_t3_brut - bud_t3_brut:+,.0f} DH".replace(",", " "), f"{((real_t3_brut-bud_t3_brut)/bud_t3_brut)*100:+.2f}%")
    t2.metric("Écart Charges T3", f"{real_t3_ch - bud_t3_ch:+,.0f} DH".replace(",", " "), f"{((real_t3_ch-bud_t3_ch)/bud_t3_ch)*100:+.2f}%")
    t3.metric("Écart Total T3", f"{(real_t3_brut+real_t3_ch)-(bud_t3_brut+bud_t3_ch):+,.0f} DH".replace(",", " "), "Effet prix / primes")

    st.info(
        "**Q14 — Limites du modèle :** Un point de hausse salariale supplémentaire (+1 %) coûte environ **22 215 DH**. "
        "Si le CA baisse de 5 %, le ratio Budget/CA passe de **27,46 % à 28,90 %**. "
        "Les départs, absences imprévues et coûts humains indirects (fatigue, surcharge) ne sont pas intégrés dans le modèle."
    )