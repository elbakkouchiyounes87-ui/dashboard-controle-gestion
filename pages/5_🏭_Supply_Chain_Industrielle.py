import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from pathlib import Path
from fpdf import FPDF
from auth import verifier_authentification, afficher_bouton_deconnexion
from style import appliquer_theme_cockpit_dark

# 1. Configuration & Sécurité
st.set_page_config(
    page_title="Supply Chain Industrielle - Achats, Stocks & Transport",
    page_icon="🏭",
    layout="wide"
)

appliquer_theme_cockpit_dark()
verifier_authentification()
afficher_bouton_deconnexion()

# En-tête
chemin_racine = Path(__file__).resolve().parent.parent
chemin_logo = chemin_racine / "assets" / "logo.png"

col_h1, col_h2 = st.columns([1, 5])
with col_h1:
    if chemin_logo.exists():
        st.image(str(chemin_logo), width=110)
    else:
        st.markdown("<h1 style='font-size: 2.8rem; margin:0;'>🏭</h1>", unsafe_allow_html=True)
with col_h2:
    st.title("🏭 Contrôle de Gestion Supply Chain Industrielle")
    st.caption("Pilotage intégré de bout en bout (Modèle SCOR) : Approvisionnements, Gestion des Stocks, Entreposage et Transport Aval.")

# 2. Jeu de données industriel intégré (Matières Premières, Composants & Produits Finis)
@st.cache_data
def charger_donnees_sc_industrielle():
    data = [
        # Janvier
        ["Janvier", "Matières Premières (Acier/Résine)", "Approvisionnement", 1850.0, 420.0, 94.5, 98.2, 14, 1.8, 88.0, 95.0, 120.0],
        ["Janvier", "Composants Électroniques", "Approvisionnement", 1240.0, 310.0, 89.0, 96.5, 28, 3.2, 85.0, 91.0, 65.0],
        ["Janvier", "Emballages & Conditionnement", "Approvisionnement", 420.0, 85.0, 97.5, 99.1, 7, 0.5, 92.0, 98.0, 45.0],
        ["Janvier", "Produits Finis - Réseau National", "Distribution Aval", 4200.0, 580.0, 96.0, 99.5, 2, 1.2, 91.5, 96.2, 210.0],
        ["Janvier", "Produits Finis - Export", "Distribution Aval", 2950.0, 410.0, 92.5, 99.0, 9, 2.1, 94.0, 93.0, 290.0],
        # Fevrier
        ["Fevrier", "Matières Premières (Acier/Résine)", "Approvisionnement", 1920.0, 435.0, 95.0, 98.5, 13, 1.5, 89.0, 95.5, 125.0],
        ["Fevrier", "Composants Électroniques", "Approvisionnement", 1310.0, 325.0, 88.5, 96.0, 30, 3.8, 86.0, 90.0, 70.0],
        ["Fevrier", "Emballages & Conditionnement", "Approvisionnement", 440.0, 88.0, 98.0, 99.3, 7, 0.4, 93.0, 98.5, 48.0],
        ["Fevrier", "Produits Finis - Réseau National", "Distribution Aval", 4350.0, 595.0, 96.5, 99.6, 2, 1.0, 92.0, 96.8, 215.0],
        ["Fevrier", "Produits Finis - Export", "Distribution Aval", 3100.0, 425.0, 93.0, 99.2, 8, 1.9, 94.5, 93.8, 305.0],
        # Mars
        ["Mars", "Matières Premières (Acier/Résine)", "Approvisionnement", 2050.0, 450.0, 95.5, 98.8, 13, 1.2, 90.0, 96.0, 130.0],
        ["Mars", "Composants Électroniques", "Approvisionnement", 1380.0, 340.0, 90.0, 97.0, 26, 2.9, 87.5, 91.5, 72.0],
        ["Mars", "Emballages & Conditionnement", "Approvisionnement", 460.0, 90.0, 98.2, 99.4, 6, 0.3, 93.5, 98.8, 50.0],
        ["Mars", "Produits Finis - Réseau National", "Distribution Aval", 4600.0, 610.0, 97.0, 99.7, 2, 0.8, 93.0, 97.2, 225.0],
        ["Mars", "Produits Finis - Export", "Distribution Aval", 3300.0, 440.0, 94.0, 99.3, 8, 1.5, 95.0, 94.5, 315.0],
        # Avril
        ["Avril", "Matières Premières (Acier/Résine)", "Approvisionnement", 1980.0, 440.0, 94.8, 98.4, 14, 1.6, 89.5, 95.2, 128.0],
        ["Avril", "Composants Électroniques", "Approvisionnement", 1340.0, 330.0, 89.5, 96.8, 27, 3.1, 86.5, 91.0, 68.0],
        ["Avril", "Emballages & Conditionnement", "Approvisionnement", 450.0, 89.0, 97.8, 99.2, 7, 0.5, 92.5, 98.2, 49.0],
        ["Avril", "Produits Finis - Réseau National", "Distribution Aval", 4480.0, 600.0, 96.2, 99.5, 2, 1.1, 92.2, 96.5, 220.0],
        ["Avril", "Produits Finis - Export", "Distribution Aval", 3200.0, 430.0, 93.5, 99.1, 8, 1.7, 94.2, 94.0, 300.0],
        # Mai
        ["Mai", "Matières Premières (Acier/Résine)", "Approvisionnement", 2150.0, 460.0, 96.0, 99.0, 12, 1.0, 91.0, 96.5, 135.0],
        ["Mai", "Composants Électroniques", "Approvisionnement", 1450.0, 345.0, 91.5, 97.5, 25, 2.4, 88.0, 92.5, 75.0],
        ["Mai", "Emballages & Conditionnement", "Approvisionnement", 480.0, 92.0, 98.5, 99.5, 6, 0.2, 94.0, 99.0, 52.0],
        ["Mai", "Produits Finis - Réseau National", "Distribution Aval", 4750.0, 620.0, 97.5, 99.8, 2, 0.7, 93.8, 97.6, 232.0],
        ["Mai", "Produits Finis - Export", "Distribution Aval", 3450.0, 450.0, 94.8, 99.4, 7, 1.3, 95.5, 95.2, 325.0],
        # Juin
        ["Juin", "Matières Premières (Acier/Résine)", "Approvisionnement", 2250.0, 470.0, 96.5, 99.1, 12, 0.9, 91.5, 97.0, 140.0],
        ["Juin", "Composants Électroniques", "Approvisionnement", 1520.0, 350.0, 92.2, 97.8, 24, 2.0, 89.0, 93.2, 78.0],
        ["Juin", "Emballages & Conditionnement", "Approvisionnement", 500.0, 94.0, 98.8, 99.6, 6, 0.2, 94.5, 99.2, 54.0],
        ["Juin", "Produits Finis - Réseau National", "Distribution Aval", 4920.0, 635.0, 97.8, 99.8, 2, 0.6, 94.2, 98.0, 240.0],
        ["Juin", "Produits Finis - Export", "Distribution Aval", 3600.0, 460.0, 95.2, 99.5, 7, 1.1, 96.0, 95.8, 338.0],
    ]
    colonnes = [
        "mois", "famille_article", "flux", "valeur_flux_kmad", "stock_moyen_kmad",
        "taux_otd_pct", "qualite_reception_pct", "lead_time_jours", "taux_rupture_pct",
        "taux_remplissage_pct", "taux_otif_pct", "cout_transport_kmad"
    ]
    return pd.DataFrame(data, columns=colonnes)

df_sc = charger_donnees_sc_industrielle()

# 3. Filtres latéraux
with st.sidebar:
    st.header("⚙️ Paramètres Supply Chain")
    mois_dispo = ["Tous les mois"] + list(df_sc["mois"].unique())
    mois_choisi = st.selectbox("Période sous revue", mois_dispo, index=0)

    flux_dispo = ["Tous les flux"] + list(df_sc["flux"].unique())
    flux_choisi = st.selectbox("Segment de Flux", flux_dispo, index=0)

    familles_dispo = ["Toutes les familles"] + list(df_sc["famille_article"].unique())
    famille_choisie = st.selectbox("Famille d'Articles", familles_dispo, index=0)
    devise = st.radio("Devise", ["MAD", "EUR", "USD"])

df_vue = df_sc.copy()
if mois_choisi != "Tous les mois":
    df_vue = df_vue[df_vue["mois"] == mois_choisi]
if flux_choisi != "Tous les flux":
    df_vue = df_vue[df_vue["flux"] == flux_choisi]
if famille_choisie != "Toutes les familles":
    df_vue = df_vue[df_vue["famille_article"] == famille_choisie]

# 4. Calculs des Indicateurs Industriels (SCOR)
nb_mois = df_vue["mois"].nunique()
valeur_flux_totale = df_vue["valeur_flux_kmad"].sum()
stock_moyen_global = df_vue.groupby("famille_article")["stock_moyen_kmad"].mean().sum()
cout_transport_total = df_vue["cout_transport_kmad"].sum()

# Indicateurs de Stock
rotation_stock_annualisee = ((valeur_flux_totale / (nb_mois or 1)) * 12) / (stock_moyen_global or 1)
couverture_stock_jours = 365.0 / (rotation_stock_annualisee or 1)
cout_possession_estime = stock_moyen_global * 0.18  # Coût standard de possession ~18%/an (entrepôt, assurance, BFR, obsolescence)

# Indicateurs Approvisionnements & Transport
otd_fournisseur_moyen = df_vue["taux_otd_pct"].mean()
qualite_reception_moyenne = df_vue["qualite_reception_pct"].mean()
lead_time_moyen = df_vue["lead_time_jours"].mean()
taux_rupture_moyen = df_vue["taux_rupture_pct"].mean()
otif_client_moyen = df_vue["taux_otif_pct"].mean()
remplissage_camion_moyen = df_vue["taux_remplissage_pct"].mean()
ratio_cout_transport = (cout_transport_total / valeur_flux_totale * 100) if valeur_flux_totale > 0 else 0

# 5. Onglets de Navigation
tab_appro, tab_stocks, tab_transport, tab_wilson, tab_pdf = st.tabs([
    "🤝 Approvisionnements & Fournisseurs",
    "📦 Stocks, Rotation & Analyse ABC",
    "🚛 Transport & Distribution Aval",
    "🧮 Simulateur Stock Sécurité & Wilson (EOQ)",
    "📄 Rapport Audit Supply Chain (PDF)"
])

# --- ONGLET 1 : APPROVISIONNEMENTS & PERFORMANCE FOURNISSEURS ---
with tab_appro:
    st.subheader("Pilotage Amont : Fiabilité Fournisseurs & Délais (Lead Time)")
    a1, a2, a3, a4 = st.columns(4)
    a1.metric("OTD Fournisseurs (On-Time Delivery)", f"{otd_fournisseur_moyen:.1f}%", "Cible : > 95%")
    a2.metric("Conformité Qualité Réception", f"{qualite_reception_moyenne:.1f}%", "Objectif : > 98.5%")
    a3.metric("Lead Time Moyen", f"{lead_time_moyen:.1f} jours", delta_color="inverse")
    a4.metric("Taux de Rupture Production", f"{taux_rupture_moyen:.2f}%", "Seuil alerte : < 1.5%", delta_color="inverse")

    st.markdown(f"""
        <div class='diag-box'>
        <b>Diagnostic Approvisionnements :</b> Le taux de livraison à l'heure des fournisseurs (OTD) s'établit à <b>{otd_fournisseur_moyen:.1f}%</b> 
        avec un délai moyen de réapprovisionnement (Lead Time) de <b>{lead_time_moyen:.1f} jours</b>. 
        Le taux de rupture sur ligne ou commande ressort à <b>{taux_rupture_moyen:.2f}%</b>.
        </div>
    """, unsafe_allow_html=True)

    col_a1, col_a2 = st.columns(2)
    with col_a1:
        df_fourn = df_vue.groupby("famille_article", as_index=False)[["taux_otd_pct", "qualite_reception_pct"]].mean()
        fig_fourn = go.Figure(data=[
            go.Bar(name="OTD Délai (%)", x=df_fourn["famille_article"], y=df_fourn["taux_otd_pct"], marker_color="#1E3A8A"),
            go.Bar(name="Conformité Qualité (%)", x=df_fourn["famille_article"], y=df_fourn["qualite_reception_pct"], marker_color="#10B981")
        ])
        fig_fourn.update_layout(barmode="group", title="Performance Délai (OTD) vs Qualité par Famille", yaxis=dict(range=[80, 102]))
        st.plotly_chart(fig_fourn, use_container_width=True)

    with col_a2:
        df_lt = df_vue.groupby("famille_article", as_index=False)[["lead_time_jours", "taux_rupture_pct"]].mean()
        fig_lt = px.bar(
            df_lt, x="famille_article", y="lead_time_jours", text="lead_time_jours",
            title="Lead Time Moyen d'Approvisionnement / Livraison (Jours)",
            labels={"lead_time_jours": "Jours", "famille_article": "Famille"},
            color="lead_time_jours", color_continuous_scale="Blues"
        )
        fig_lt.update_traces(texttemplate="%{text:.1f} j", textposition="outside")
        st.plotly_chart(fig_lt, use_container_width=True)

# --- ONGLET 2 : STOCKS, ROTATION & ANALYSE ABC ---
with tab_stocks:
    st.subheader("Efficience des Stocks & Immobilisation Financière (BFR)")
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Valeur du Stock Moyen", f"{stock_moyen_global:,.0f} k{devise}".replace(",", " "))
    s2.metric("Taux de Rotation des Stocks", f"{rotation_stock_annualisee:.1f} tours/an", help="Coût des ventes / Stock moyen")
    s3.metric("Couverture de Stock", f"{couverture_stock_jours:.0f} jours", "Nombre de jours de consommation en stock")
    s4.metric("Coût de Possession Annuel (18%)", f"{cout_possession_estime:,.0f} k{devise}/an".replace(",", " "), delta_color="inverse")

    st.divider()
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        # Calcul de la couverture par famille
        df_st_fam = df_vue.groupby("famille_article", as_index=False).agg({"valeur_flux_kmad": "sum", "stock_moyen_kmad": "mean"})
        df_st_fam["rotation_an"] = ((df_st_fam["valeur_flux_kmad"] / (nb_mois or 1)) * 12) / df_st_fam["stock_moyen_kmad"]
        df_st_fam["couverture_jours"] = 365.0 / df_st_fam["rotation_an"]

        fig_couv = px.bar(
            df_st_fam, x="famille_article", y="couverture_jours", text="couverture_jours",
            title="Couverture de Stock par Famille d'Articles (en Jours)",
            labels={"couverture_jours": "Jours de stock", "famille_article": "Famille"},
            color="couverture_jours", color_continuous_scale="RdYlGn_r"
        )
        fig_couv.update_traces(texttemplate="%{text:.0f} j", textposition="outside")
        st.plotly_chart(fig_couv, use_container_width=True)

    with col_s2:
        # Analyse ABC (Pareto des stocks)
        df_abc = df_st_fam.sort_values("stock_moyen_kmad", ascending=False).copy()
        df_abc["part_pct"] = (df_abc["stock_moyen_kmad"] / df_abc["stock_moyen_kmad"].sum()) * 100
        df_abc["cumul_pct"] = df_abc["part_pct"].cumsum()
        df_abc["Classe ABC"] = np.where(df_abc["cumul_pct"] <= 80, "Classe A (Critique)", np.where(df_abc["cumul_pct"] <= 95, "Classe B (Intermédiaire)", "Classe C (Courant)"))

        fig_abc = px.pie(
            df_abc, names="famille_article", values="stock_moyen_kmad", hole=0.45,
            title="Classification ABC : Répartition de la Valeur des Stocks",
            color_discrete_sequence=px.colors.qualitative.Prism
        )
        st.plotly_chart(fig_abc, use_container_width=True)

# --- ONGLET 3 : TRANSPORT & DISTRIBUTION AVAL ---
with tab_transport:
    st.subheader("Performance Transport, Chargement & Service Client (OTIF)")
    t1, t2, t3, t4 = st.columns(4)
    t1.metric("Budget Transport Cumulé", f"{cout_transport_total:,.0f} k{devise}".replace(",", " "))
    t2.metric("Ratio Coût Transport / Flux", f"{ratio_cout_transport:.2f}%", "Seuil industriel : < 6.5%", delta_color="inverse")
    t3.metric("Taux de Service Client (OTIF)", f"{otif_client_moyen:.1f}%", "Cible : > 96%")
    t4.metric("Remplissage Flotte (Load Factor)", f"{remplissage_camion_moyen:.1f}%", "Optimisation tournées")

    df_tr_evol = df_vue.groupby("mois", as_index=False).agg({"cout_transport_kmad": "sum", "valeur_flux_kmad": "sum", "taux_otif_pct": "mean"})
    df_tr_evol["ratio_tr_pct"] = (df_tr_evol["cout_transport_kmad"] / df_tr_evol["valeur_flux_kmad"]) * 100
    ordre_mois = ["Janvier", "Fevrier", "Mars", "Avril", "Mai", "Juin"]
    df_tr_evol["mois"] = pd.Categorical(df_tr_evol["mois"], categories=ordre_mois, ordered=True)
    df_tr_evol = df_tr_evol.sort_values("mois")

    fig_tr = px.line(
        df_tr_evol, x="mois", y="ratio_tr_pct", markers=True,
        title="Évolution du Poids du Transport (% de la valeur des flux)",
        labels={"ratio_tr_pct": "Poids Transport (%)", "mois": "Mois"},
        color_discrete_sequence=["#EA580C"]
    )
    st.plotly_chart(fig_tr, use_container_width=True)

# --- ONGLET 4 : SIMULATEUR STOCK DE SÉCURITÉ & FORMULE DE WILSON (EOQ) ---
with tab_wilson:
    st.subheader("🧮 Optimiseur Industriel : Formule de Wilson (EOQ) & Stock de Sécurité")
    st.caption("Déterminez la quantité économique optimale à commander et le stock de sécurité pour éviter les ruptures en production.")

    w_col1, w_col2 = st.columns(2)
    with w_col1:
        st.markdown("#### 1. Paramètres de Demande & Coûts")
        demande_annuelle = st.number_input("Consommation annuelle prévue (unités)", min_value=100, value=24000, step=1000)
        cout_passation = st.number_input(f"Coût administratif de passation d'une commande ({devise})", min_value=10.0, value=450.0, step=50.0)
        prix_unitaire_art = st.number_input(f"Prix d'achat unitaire de l'article ({devise})", min_value=1.0, value=120.0, step=10.0)
        taux_possession_pct = st.slider("Taux annuel de possession des stocks (%)", 10, 35, 20, step=1) / 100.0

    with w_col2:
        st.markdown("#### 2. Aléas & Délai d'Approvisionnement")
        delai_livraison_j = st.number_input("Délai moyen de livraison fournisseur (jours)", min_value=1, value=15)
        ecart_type_demande_j = st.number_input("Variabilité quotidienne de la demande (écart-type unités/j)", min_value=1.0, value=18.0, step=2.0)
        niveau_service_cible = st.selectbox(
            "Taux de service visé (probabilité sans rupture) :",
            ["90% (Coef Z = 1.28)", "95% (Coef Z = 1.65)", "98% (Coef Z = 2.05)", "99% (Coef Z = 2.33)"],
            index=1
        )
        coef_z = float(niveau_service_cible.split("Z = ")[1].replace(")", ""))

    # --- CALCULS DE WILSON & STOCK DE SÉCURITÉ ---
    cout_possession_unitaire = prix_unitaire_art * taux_possession_pct
    # Quantité Économique de Commande (QEC / EOQ) = sqrt((2 * D * Cl) / Cs)
    qec_wilson = np.sqrt((2 * demande_annuelle * cout_passation) / (cout_possession_unitaire or 1))
    nb_commandes_an = demande_annuelle / (qec_wilson or 1)
    cadence_jours = 365.0 / (nb_commandes_an or 1)

    # Stock de Sécurité (SS) = Z * sigma_d * sqrt(L)
    stock_securite = coef_z * ecart_type_demande_j * np.sqrt(delai_livraison_j)
    consommation_journaliere = demande_annuelle / 365.0
    # Point de Commande (Reorder Point - ROP) = (Demande_j * Délai) + Stock_Sécurité
    point_de_commande = (consommation_journaliere * delai_livraison_j) + stock_securite

    cout_total_gestion_opt = (nb_commandes_an * cout_passation) + ((qec_wilson / 2 + stock_securite) * cout_possession_unitaire)

    st.divider()
    st.subheader("3. Résultats d'Optimisation & Paramètres ERP")
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Quantité Économique (Wilson)", f"{qec_wilson:,.0f} unités".replace(",", " "), f"{nb_commandes_an:.1f} commandes/an")
    r2.metric("Stock de Sécurité (SS)", f"{stock_securite:,.0f} unités".replace(",", " "), f"Couverture aléas : {stock_securite/consommation_journaliere:.1f} j")
    r3.metric("Point de Commande (ROP)", f"{point_de_commande:,.0f} unités".replace(",", " "), "Seuil de déclenchement ERP")
    r4.metric("Coût Total de Gestion Stock", f"{cout_total_gestion_opt:,.0f} {devise}/an".replace(",", " "))

    # Courbe théorique d'arbitrage de Wilson (Coût de passation vs Coût de possession)
    q_range = np.linspace(max(50, qec_wilson * 0.3), qec_wilson * 2.2, 50)
    cout_pass_curve = (demande_annuelle / q_range) * cout_passation
    cout_poss_curve = (q_range / 2) * cout_possession_unitaire
    cout_tot_curve = cout_pass_curve + cout_poss_curve

    fig_wilson = go.Figure()
    fig_wilson.add_trace(go.Scatter(x=q_range, y=cout_tot_curve, mode="lines", name="Coût Total de Stockage", line=dict(color="#1E3A8A", width=3)))
    fig_wilson.add_trace(go.Scatter(x=q_range, y=cout_pass_curve, mode="lines", name="Coût de Passation Commandes", line=dict(color="#10B981", dash="dash")))
    fig_wilson.add_trace(go.Scatter(x=q_range, y=cout_poss_curve, mode="lines", name="Coût de Possession Stock", line=dict(color="#EA580C", dash="dash")))
    fig_wilson.add_vline(x=qec_wilson, line_dash="dot", line_color="#EF4444", annotation_text=f"Optimum Wilson ({qec_wilson:.0f} u)")
    fig_wilson.update_layout(title="Courbe d'Arbitrage Économique de Wilson (EOQ)", xaxis_title="Quantité Commandée (unités)", yaxis_title=f"Coût Annuel ({devise})")
    st.plotly_chart(fig_wilson, use_container_width=True)

# --- ONGLET 5 : RAPPORT D'AUDIT SUPPLY CHAIN PDF ---
with tab_pdf:
    st.subheader("📄 Note de Synthèse Supply Chain Industrielle (PDF)")

    def generer_pdf_sc_indus(periode, flx, fam, dev, val_f, stk_m, rot, couv, otd, otif, r_tr, logo_p):
        pdf = FPDF(orientation='P', unit='mm', format='A4')
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)

        if logo_p.exists():
            pdf.image(str(logo_p), x=15, y=10, w=35)
            pdf.set_xy(55, 15)
        else:
            pdf.set_xy(15, 15)

        pdf.set_font('Helvetica', 'B', 15)
        pdf.set_text_color(30, 58, 138)
        pdf.cell(0, 9, "RAPPORT DE CONTRÔLE DE GESTION - SUPPLY CHAIN", ln=True, align='L' if logo_p.exists() else 'C')

        pdf.set_font('Helvetica', '', 10)
        pdf.set_text_color(100, 116, 139)
        if logo_p.exists():
            pdf.set_x(55)
        pdf.cell(0, 6, f"Période : {periode} | Flux : {flx} | Famille : {fam}", ln=True)
        pdf.ln(12)

        pdf.set_draw_color(226, 232, 240)
        pdf.line(15, pdf.get_y(), 195, pdf.get_y())
        pdf.ln(6)

        pdf.set_font('Helvetica', 'B', 12)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 8, "1. Gestion des Stocks & Immobilisation Financière", ln=True)
        pdf.ln(2)

        pdf.set_font('Helvetica', '', 10)
        pdf.cell(90, 8, f"  - Volume des Flux Traites : {val_f:,.0f} k{dev}", 1)
        pdf.cell(90, 8, f"  - Stock Moyen Immobilise : {stk_m:,.0f} k{dev}", 1, ln=True)
        pdf.cell(90, 8, f"  - Rotation des Stocks : {rot:.1f} tours/an", 1)
        pdf.cell(90, 8, f"  - Couverture Moyenne : {couv:.0f} jours", 1, ln=True)
        pdf.ln(6)

        pdf.set_font('Helvetica', 'B', 12)
        pdf.cell(0, 8, "2. Fiabilité Fournisseurs (Amont) & Distribution (Aval)", ln=True)
        pdf.ln(2)

        pdf.set_font('Helvetica', '', 10)
        pdf.cell(90, 8, f"  - OTD Fournisseurs : {otd:.1f} %", 1)
        pdf.cell(90, 8, f"  - OTIF Clients : {otif:.1f} %", 1, ln=True)
        pdf.cell(90, 8, f"  - Poids Transport / Flux : {r_tr:.2f} %", 1)
        pdf.cell(90, 8, "  - Referentiel : Modele SCOR", 1, ln=True)
        pdf.ln(6)

        pdf.set_font('Helvetica', 'B', 12)
        pdf.cell(0, 8, "3. Recommandations du Contrôleur de Gestion Industriel", ln=True)
        pdf.ln(2)

        pdf.set_font('Helvetica', '', 9)
        pdf.set_text_color(51, 65, 85)
        reco = (
            f"La rotation des stocks s'etablit a {rot:.1f} tours par an (couverture moyenne de {couv:.0f} jours).\n"
            f"La fiabilite de livraison client (OTIF) atteint {otif:.1f}% tandis que le poids du transport reste maitrise a {r_tr:.2f}%.\n"
            "Il est preconise de resserrer les parametres de point de commande sur les articles de Classe A (composants critiques) "
            "afin de reduire le BFR d'exploitation sans degrader le taux de service."
        )
        pdf.multi_cell(180, 5, reco, 1)

        return bytes(pdf.output())

    pdf_sc_bytes = generer_pdf_sc_indus(
        mois_choisi, flux_choisi, famille_choisie, devise,
        valeur_flux_totale, stock_moyen_global, rotation_stock_annualisee,
        couverture_stock_jours, otd_fournisseur_moyen, otif_client_moyen,
        ratio_cout_transport, chemin_logo
    )

    st.download_button(
        label="📥 Télécharger le Rapport Supply Chain Industrielle (PDF)",
        data=pdf_sc_bytes,
        file_name=f"Audit_Supply_Chain_Industrielle_{mois_choisi}.pdf",
        mime="application/pdf"
    )