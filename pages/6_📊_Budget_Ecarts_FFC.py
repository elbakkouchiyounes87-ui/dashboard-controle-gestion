from pathlib import Path
from auth import afficher_bouton_deconnexion, verifier_authentification
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from style import appliquer_theme_cockpit_dark

# 1. Configuration & Sécurité
st.set_page_config(
    page_title="Budget & Analyse des Écarts - FFC Style SARL",
    page_icon="📊",
    layout="wide",
)

appliquer_theme_cockpit_dark()
verifier_authentification()
afficher_bouton_deconnexion()

# En-tête
st.title("📊 Pilotage Budgétaire & Analyse des Écarts — FFC Style SARL (2026)")
st.caption(
    "Synthèse des budgets prévisionnels (Ventes, Production, Trésorerie, CPC)"
    " et décomposition des écarts sur CA et sous-activité."
)

# 2. Chargement optionnel du fichier Excel ou utilisation des paramètres par défaut
with st.sidebar:
  st.header("⚙️ Paramètres du Modèle")
  fichier_excel = st.file_uploader(
      "Importer un classeur Excel (optionnel)", type=["xlsx"]
  )
  taux_tva = st.slider("Taux de TVA (%)", 0, 25, 20, step=1) / 100.0
  devise = "DH"

  st.divider()
  st.subheader("🔧 Simulation Ventes & Écarts")
  qte_prev_a = st.number_input("Qté prévue T-shirts (A)", value=120000, step=5000)
  pu_prev_a = st.number_input("Prix prévu T-shirts (DH HT)", value=80.0, step=1.0)
  qte_reel_a = st.number_input("Qté réelle T-shirts (A)", value=115000, step=5000)
  pu_reel_a = st.number_input("Prix réel T-shirts (DH HT)", value=79.0, step=1.0)

  qte_prev_b = st.number_input("Qté prévue Pantalons (B)", value=80000, step=5000)
  pu_prev_b = st.number_input(
      "Prix prévu Pantalons (DH HT)", value=150.0, step=1.0
  )
  qte_reel_b = st.number_input("Qté réelle Pantalons (B)", value=78000, step=5000)
  pu_reel_b = st.number_input(
      "Prix réel Pantalons (DH HT)", value=152.0, step=1.0
  )

# 3. Calculs Budgétaires de Base
ca_prev_a = qte_prev_a * pu_prev_a
ca_prev_b = qte_prev_b * pu_prev_b
ca_prev_total = ca_prev_a + ca_prev_b

ca_reel_a = qte_reel_a * pu_reel_a
ca_reel_b = qte_reel_b * pu_reel_b
ca_reel_total = ca_reel_a + ca_reel_b

tva_collectee_annuelle = ca_prev_total * taux_tva
ca_ttc_total = ca_prev_total + tva_collectee_annuelle

# Écarts sur CA
ecart_prix_a = (pu_reel_a - pu_prev_a) * qte_reel_a
ecart_prix_b = (pu_reel_b - pu_prev_b) * qte_reel_b
ecart_prix_total = ecart_prix_a + ecart_prix_b

ecart_qte_a = (qte_reel_a - qte_prev_a) * pu_prev_a
ecart_qte_b = (qte_reel_b - qte_prev_b) * pu_prev_b
ecart_qte_total = ecart_qte_a + ecart_qte_b

ecart_global_ca = ca_reel_total - ca_prev_total

# 4. Onglets du Module
tab_ventes, tab_prod_cpc, tab_ecarts_ca, tab_sous_activite = st.tabs([
    "💰 Budget des Ventes & TVA",
    "🏭 Production & CPC Prévisionnel",
    "📉 Analyse des Écarts sur CA",
    "⚙️ Écart de Sous-Activité (IR)",
])

# --- ONGLET 1 : BUDGET DES VENTES ---
with tab_ventes:
  st.subheader("1. Synthèse Annuelle du Budget des Ventes (2026)")
  k1, k2, k3, k4 = st.columns(4)
  k1.metric(
      "CA Prévisionnel HT",
      f"{ca_prev_total:,.0f} {devise}".replace(",", " "),
  )
  k2.metric(
      f"TVA Collectée ({taux_tva*100:.0f}%)",
      f"{tva_collectee_annuelle:,.0f} {devise}".replace(",", " "),
  )
  k3.metric(
      "CA Prévisionnel TTC",
      f"{ca_ttc_total:,.0f} {devise}".replace(",", " "),
  )
  k4.metric(
      "Volume Total Prévu",
      f"{qte_prev_a + qte_prev_b:,.0f} unités".replace(",", " "),
  )

  df_ventes = pd.DataFrame({
      "Produit": ["T-shirts (Produit A)", "Pantalons (Produit B)"],
      "Quantités": [qte_prev_a, qte_prev_b],
      "PU HT (DH)": [pu_prev_a, pu_prev_b],
      "CA HT (DH)": [ca_prev_a, ca_prev_b],
      "TVA (DH)": [ca_prev_a * taux_tva, ca_prev_b * taux_tva],
      "CA TTC (DH)": [
          ca_prev_a * (1 + taux_tva),
          ca_prev_b * (1 + taux_tva),
      ],
      "Part CA (%)": [
          (ca_prev_a / ca_prev_total * 100) if ca_prev_total else 0,
          (ca_prev_b / ca_prev_total * 100) if ca_prev_total else 0,
      ],
  })
  st.dataframe(
      df_ventes.style.format({
          "Quantités": "{:,.0f}",
          "PU HT (DH)": "{:,.2f}",
          "CA HT (DH)": "{:,.0f}",
          "TVA (DH)": "{:,.0f}",
          "CA TTC (DH)": "{:,.0f}",
          "Part CA (%)": "{:.1f}%",
      }),
      use_container_width=True,
  )

  # Ventilation mensuelle (1/12e)
  mois = [
      "Jan",
      "Fév",
      "Mar",
      "Avr",
      "Mai",
      "Juin",
      "Juil",
      "Août",
      "Sep",
      "Oct",
      "Nov",
      "Déc",
  ]
  df_mensuel = pd.DataFrame({
      "Mois": mois,
      "CA T-shirts (DH HT)": [ca_prev_a / 12] * 12,
      "CA Pantalons (DH HT)": [ca_prev_b / 12] * 12,
  })
  fig_m = px.bar(
      df_mensuel,
      x="Mois",
      y=["CA T-shirts (DH HT)", "CA Pantalons (DH HT)"],
      title="Ventilation Mensuelle du Chiffre d'Affaires HT (1/12e)",
      barmode="stack",
      color_discrete_sequence=["#1E3A8A", "#0284C7"],
  )
  st.plotly_chart(fig_m, use_container_width=True)

# --- ONGLET 2 : PRODUCTION & CPC PRÉVISIONNEL ---
with tab_prod_cpc:
  st.subheader("2. Structure des Coûts de Production (Hors Amortissements)")

  df_prod_couts = pd.DataFrame({
      "Élément de coût": [
          "Matières premières & fournitures",
          "Main-d'œuvre directe (MOD)",
          "Charges variables de production",
          "Charges fixes de production",
      ],
      "Montant Annuel HT (DH)": [6956000, 2221000, 1069000, 1200000],
  })
  cout_prod_total = df_prod_couts["Montant Annuel HT (DH)"].sum()

  col_p1, col_p2 = st.columns([1.2, 1])
  with col_p1:
    st.dataframe(
        df_prod_couts.style.format({"Montant Annuel HT (DH)": "{:,.0f}"}),
        use_container_width=True,
    )
    st.metric(
        "Coût Total de Production (hors amort.)",
        f"{cout_prod_total:,.0f} {devise}".replace(",", " "),
    )
  with col_p2:
    fig_pie_p = px.pie(
        df_prod_couts,
        names="Élément de coût",
        values="Montant Annuel HT (DH)",
        hole=0.45,
        title="Répartition du Coût de Production",
        color_discrete_sequence=["#1E3A8A", "#0284C7", "#10B981", "#F59E0B"],
    )
    st.plotly_chart(fig_pie_p, use_container_width=True)

  st.divider()
  st.subheader("Synthèse CPC Prévisionnel (DH HT)")
  si_pf, sf_pf = 600000, 750000
  cpv = cout_prod_total + si_pf - sf_pf
  frais_generaux = 1300000
  dot_amort = 277000
  dot_prov = 34780
  total_charges_exp = cpv + frais_generaux + dot_amort + dot_prov
  resultat_exp = ca_prev_total - total_charges_exp

  c1, c2, c3, c4 = st.columns(4)
  c1.metric(
      "Coût des Produits Vendus (CPV)",
      f"{cpv:,.0f} {devise}".replace(",", " "),
  )
  c2.metric(
      "Total Charges d'Exploitation",
      f"{total_charges_exp:,.0f} {devise}".replace(",", " "),
  )
  c3.metric(
      "Résultat d'Exploitation",
      f"{resultat_exp:,.0f} {devise}".replace(",", " "),
  )
  c4.metric(
      "Marge d'Exploitation",
      f"{(resultat_exp/ca_prev_total*100 if ca_prev_total else 0):.1f}%",
  )

# --- ONGLET 3 : ANALYSE DES ÉCARTS SUR CA ---
with tab_ecarts_ca:
  st.subheader("3. Décomposition de l'Écart Global sur Chiffre d'Affaires")

  e1, e2, e3 = st.columns(3)
  e1.metric(
      "Écart Global sur CA",
      f"{ecart_global_ca:+,.0f} {devise}".replace(",", " "),
      "Favorable" if ecart_global_ca >= 0 else "Défavorable",
  )
  e2.metric(
      "Écart sur Prix (E/P)",
      f"{ecart_prix_total:+,.0f} {devise}".replace(",", " "),
      "Favorable" if ecart_prix_total >= 0 else "Défavorable",
  )
  e3.metric(
      "Écart sur Quantité (E/Q)",
      f"{ecart_qte_total:+,.0f} {devise}".replace(",", " "),
      "Favorable" if ecart_qte_total >= 0 else "Défavorable",
  )

  # Graphique Waterfall de réconciliation du CA
  fig_wf = go.Figure(
      go.Waterfall(
          orientation="v",
          measure=["absolute", "relative", "relative", "total"],
          x=["CA Prévu", "Écart sur Prix (E/P)", "Écart sur Volume (E/Q)", "CA Réel"],
          y=[ca_prev_total, ecart_prix_total, ecart_qte_total, ca_reel_total],
          text=[
              f"{ca_prev_total:,.0f}",
              f"{ecart_prix_total:+,.0f}",
              f"{ecart_qte_total:+,.0f}",
              f"{ca_reel_total:,.0f}",
          ],
          textposition="outside",
          decreasing={"marker": {"color": "#EF4444"}},
          increasing={"marker": {"color": "#10B981"}},
          totals={"marker": {"color": "#1E3A8A"}},
      )
  )
  fig_wf.update_layout(
      title="Cascade de Réconciliation : CA Prévu → CA Réel (DH HT)",
      showlegend=False,
  )
  st.plotly_chart(fig_wf, use_container_width=True)

  df_ecarts = pd.DataFrame({
      "Produit": ["T-shirts (A)", "Pantalons (B)", "TOTAL"],
      "CA Prévu": [ca_prev_a, ca_prev_b, ca_prev_total],
      "CA Réel": [ca_reel_a, ca_reel_b, ca_reel_total],
      "Écart Prix": [ecart_prix_a, ecart_prix_b, ecart_prix_total],
      "Écart Quantité": [ecart_qte_a, ecart_qte_b, ecart_qte_total],
      "Écart Global": [
          ca_reel_a - ca_prev_a,
          ca_reel_b - ca_prev_b,
          ecart_global_ca,
      ],
  })
  st.dataframe(
      df_ecarts.style.format({
          "CA Prévu": "{:,.0f}",
          "CA Réel": "{:,.0f}",
          "Écart Prix": "{:+,.0f}",
          "Écart Quantité": "{:+,.0f}",
          "Écart Global": "{:+,.0f}",
      }),
      use_container_width=True,
  )

# --- ONGLET 4 : ÉCART DE SOUS-ACTIVITÉ (IMPUTATION RATIONNELLE) ---
with tab_sous_activite:
  st.subheader("4. Calcul de l'Écart de Sous-Activité (Imputation Rationnelle)")

  sa_c1, sa_c2, sa_c3 = st.columns(3)
  with sa_c1:
    an_normale = st.number_input(
        "Activité normale An (h-machine)", value=240000, step=10000
    )
  with sa_c2:
    ar_reelle = st.number_input(
        "Activité réelle Ar (h-machine)", value=216000, step=10000
    )
  with sa_c3:
    cf_budgetees = st.number_input(
        "Charges fixes budgétées CF (DH)", value=1200000, step=50000
    )

  cir = ar_reelle / an_normale if an_normale > 0 else 0
  taux_sous_act = 1 - cir
  cf_imputees = cf_budgetees * cir
  ecart_sous_act = cf_budgetees * taux_sous_act

  m1, m2, m3, m4 = st.columns(4)
  m1.metric("Coeff. d'Imputation (CIR)", f"{cir*100:.1f}%")
  m2.metric("Taux de Sous-Activité", f"{taux_sous_act*100:.1f}%")
  m3.metric(
      "Charges Fixes Imputées",
      f"{cf_imputees:,.0f} {devise}".replace(",", " "),
  )
  m4.metric(
      "Coût de Sous-Activité",
      f"{ecart_sous_act:,.0f} {devise}".replace(",", " "),
      "Charge non absorbée" if ecart_sous_act > 0 else "Boni de sur-activité",
      delta_color="inverse",
  )

  fig_sa = go.Figure(
      data=[
          go.Bar(
              name="CF Imputées (absorbées)",
              x=["Répartition Charges Fixes"],
              y=[cf_imputees],
              marker_color="#10B981",
          ),
          go.Bar(
              name="Coût de Sous-Activité",
              x=["Répartition Charges Fixes"],
              y=[max(0, ecart_sous_act)],
              marker_color="#EF4444",
          ),
      ]
  )
  fig_sa.update_layout(
      barmode="stack",
      title=f"Absorption des Charges Fixes Budgétées ({cf_budgetees:,.0f} DH)",
  )
  st.plotly_chart(fig_sa, use_container_width=True)