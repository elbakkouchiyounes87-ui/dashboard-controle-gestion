from pathlib import Path
from auth import afficher_bouton_deconnexion, verifier_authentification
from fpdf import FPDF
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from style import appliquer_theme_cockpit_dark

# 1. Configuration & Sécurité
st.set_page_config(
    page_title="Logistique Portuaire & Transport International",
    page_icon="🚢",
    layout="wide",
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
    st.markdown(
        "<h1 style='font-size: 2.8rem; margin:0;'>🚢</h1>", unsafe_allow_html=True
    )
with col_h2:
  st.title("🚢 Logistique Portuaire & Transport International")
  st.caption(
      "Pilotage de la chaîne logistique globale : trafic EVP (TEU), Dwell"
      " Time portuaire, simulation d'expéditions et Green Supply Chain."
  )


# 2. Chargement des données
@st.cache_data
def charger_donnees_logistique():
  chemin_csv = chemin_racine / "donnees_logistique.csv"
  if not chemin_csv.exists():
    chemin_csv = Path(__file__).resolve().parent / "donnees_logistique.csv"
  if chemin_csv.exists():
    return pd.read_csv(chemin_csv)

  data = [
      [
          "Janvier",
          "Tanger Med - Europe (Algésiras/Marseille)",
          "Maritime Conteneur",
          420,
          5460,
          3850.0,
          2920.0,
          145.0,
          4.2,
          96.5,
          91.0,
      ],
      [
          "Janvier",
          "Tanger Med - Afrique de l'Ouest",
          "Maritime Conteneur",
          210,
          2890,
          2450.0,
          1910.0,
          180.0,
          6.8,
          91.0,
          88.5,
      ],
      [
          "Janvier",
          "Casablanca - Asie (Shanghai/Ningbo)",
          "Maritime Conteneur",
          310,
          4340,
          3600.0,
          2850.0,
          210.0,
          7.5,
          89.5,
          94.0,
      ],
      [
          "Janvier",
          "Corridor TIR Maroc - Espagne/France",
          "Transport Routier TIR",
          185,
          2220,
          1950.0,
          1480.0,
          40.0,
          1.5,
          98.2,
          87.0,
      ],
      [
          "Fevrier",
          "Tanger Med - Europe (Algésiras/Marseille)",
          "Maritime Conteneur",
          445,
          5785,
          4080.0,
          3060.0,
          130.0,
          3.9,
          97.0,
          92.5,
      ],
      [
          "Fevrier",
          "Tanger Med - Afrique de l'Ouest",
          "Maritime Conteneur",
          225,
          3100,
          2620.0,
          2010.0,
          165.0,
          6.4,
          92.0,
          89.0,
      ],
      [
          "Fevrier",
          "Casablanca - Asie (Shanghai/Ningbo)",
          "Maritime Conteneur",
          295,
          4130,
          3420.0,
          2730.0,
          230.0,
          8.1,
          88.0,
          93.5,
      ],
      [
          "Fevrier",
          "Corridor TIR Maroc - Espagne/France",
          "Transport Routier TIR",
          195,
          2340,
          2060.0,
          1550.0,
          35.0,
          1.4,
          98.5,
          88.5,
      ],
      [
          "Mars",
          "Tanger Med - Europe (Algésiras/Marseille)",
          "Maritime Conteneur",
          470,
          6110,
          4320.0,
          3210.0,
          120.0,
          3.8,
          97.4,
          93.0,
      ],
      [
          "Mars",
          "Tanger Med - Afrique de l'Ouest",
          "Maritime Conteneur",
          240,
          3310,
          2810.0,
          2140.0,
          155.0,
          6.0,
          93.2,
          90.0,
      ],
      [
          "Mars",
          "Casablanca - Asie (Shanghai/Ningbo)",
          "Maritime Conteneur",
          330,
          4620,
          3850.0,
          3010.0,
          190.0,
          7.0,
          90.5,
          95.0,
      ],
      [
          "Mars",
          "Corridor TIR Maroc - Espagne/France",
          "Transport Routier TIR",
          210,
          2520,
          2230.0,
          1670.0,
          30.0,
          1.3,
          98.8,
          90.0,
      ],
      [
          "Avril",
          "Tanger Med - Europe (Algésiras/Marseille)",
          "Maritime Conteneur",
          460,
          5980,
          4220.0,
          3150.0,
          125.0,
          4.0,
          96.8,
          92.0,
      ],
      [
          "Avril",
          "Tanger Med - Afrique de l'Ouest",
          "Maritime Conteneur",
          235,
          3240,
          2740.0,
          2090.0,
          170.0,
          6.3,
          92.5,
          89.5,
      ],
      [
          "Avril",
          "Casablanca - Asie (Shanghai/Ningbo)",
          "Maritime Conteneur",
          320,
          4480,
          3710.0,
          2920.0,
          205.0,
          7.3,
          90.0,
          94.5,
      ],
      [
          "Avril",
          "Corridor TIR Maroc - Espagne/France",
          "Transport Routier TIR",
          205,
          2460,
          2170.0,
          1630.0,
          35.0,
          1.4,
          98.4,
          89.0,
      ],
      [
          "Mai",
          "Tanger Med - Europe (Algésiras/Marseille)",
          "Maritime Conteneur",
          490,
          6370,
          4510.0,
          3340.0,
          115.0,
          3.6,
          97.8,
          94.0,
      ],
      [
          "Mai",
          "Tanger Med - Afrique de l'Ouest",
          "Maritime Conteneur",
          255,
          3520,
          2980.0,
          2260.0,
          150.0,
          5.8,
          93.8,
          91.0,
      ],
      [
          "Mai",
          "Casablanca - Asie (Shanghai/Ningbo)",
          "Maritime Conteneur",
          345,
          4830,
          4020.0,
          3120.0,
          185.0,
          6.8,
          91.2,
          95.5,
      ],
      [
          "Mai",
          "Corridor TIR Maroc - Espagne/France",
          "Transport Routier TIR",
          220,
          2640,
          2340.0,
          1740.0,
          28.0,
          1.2,
          99.0,
          91.0,
      ],
      [
          "Juin",
          "Tanger Med - Europe (Algésiras/Marseille)",
          "Maritime Conteneur",
          515,
          6695,
          4760.0,
          3510.0,
          110.0,
          3.5,
          98.0,
          94.5,
      ],
      [
          "Juin",
          "Tanger Med - Afrique de l'Ouest",
          "Maritime Conteneur",
          265,
          3655,
          3110.0,
          2350.0,
          145.0,
          5.6,
          94.1,
          91.5,
      ],
      [
          "Juin",
          "Casablanca - Asie (Shanghai/Ningbo)",
          "Maritime Conteneur",
          360,
          5040,
          4210.0,
          3250.0,
          175.0,
          6.5,
          91.8,
          96.0,
      ],
      [
          "Juin",
          "Corridor TIR Maroc - Espagne/France",
          "Transport Routier TIR",
          230,
          2760,
          2460.0,
          1820.0,
          25.0,
          1.2,
          99.1,
          92.0,
      ],
  ]
  colonnes = [
      "mois",
      "corridor",
      "mode_transport",
      "volume_evp",
      "tonnage",
      "ca_transit_kmad",
      "cout_direct_kmad",
      "cout_surestaries_kmad",
      "dwell_time_jours",
      "taux_otif_pct",
      "taux_remplissage_pct",
  ]
  return pd.DataFrame(data, columns=colonnes)


df_log = charger_donnees_logistique()

# 3. Filtres latéraux
with st.sidebar:
  st.header("⚙️ Paramètres Logistiques")
  mois_dispo = ["Tous les mois"] + list(df_log["mois"].unique())
  mois_choisi = st.selectbox("Période sous revue", mois_dispo, index=0)

  corridors_dispo = ["Tous les corridors"] + list(df_log["corridor"].unique())
  corridor_choisi = st.selectbox("Corridor / Ligne", corridors_dispo, index=0)

  modes_dispo = ["Tous les modes"] + list(df_log["mode_transport"].unique())
  mode_choisi = st.selectbox("Mode de Transport", modes_dispo, index=0)
  devise = st.radio("Devise", ["MAD", "EUR", "USD"])

df_vue = df_log.copy()
if mois_choisi != "Tous les mois":
  df_vue = df_vue[df_vue["mois"] == mois_choisi]
if corridor_choisi != "Tous les corridors":
  df_vue = df_vue[df_vue["corridor"] == corridor_choisi]
if mode_choisi != "Tous les modes":
  df_vue = df_vue[df_vue["mode_transport"] == mode_choisi]

# 4. Calculs des KPIs globaux
total_evp = df_vue["volume_evp"].sum()
total_tonnage = df_vue["tonnage"].sum()
ca_log_kmad = df_vue["ca_transit_kmad"].sum()
cout_direct_kmad = df_vue["cout_direct_kmad"].sum()
surestaries_kmad = df_vue["cout_surestaries_kmad"].sum()

cout_total_kmad = cout_direct_kmad + surestaries_kmad
marge_log_kmad = ca_log_kmad - cout_total_kmad
taux_marge_log = (marge_log_kmad / ca_log_kmad * 100) if ca_log_kmad > 0 else 0

cout_unitaire_evp = (cout_total_kmad * 1000) / total_evp if total_evp > 0 else 0
revenu_unitaire_evp = (ca_log_kmad * 1000) / total_evp if total_evp > 0 else 0
poids_surestaries = (
    (surestaries_kmad / cout_total_kmad * 100) if cout_total_kmad > 0 else 0
)

dwell_time_moyen = df_vue["dwell_time_jours"].mean()
otif_moyen = df_vue["taux_otif_pct"].mean()
remplissage_moyen = df_vue["taux_remplissage_pct"].mean()

# 5. Onglets de Navigation
tab_synthese, tab_portuaire, tab_simulateur, tab_whatif, tab_audit = st.tabs([
    "📊 Synthèse Trafic & Marges",
    "⚓ Performance Portuaire & Dwell Time",
    "🎓 Labo Simulation Expédition & Waterfall",
    "🔮 Simulateur Budgétaire Supply Chain",
    "📄 Note d'Audit Logistique (PDF)",
])

# --- ONGLET 1 : SYNTHÈSE TRAFIC & MARGES ---
with tab_synthese:
  st.subheader("Activité Globale de Transit & Transport International")
  k1, k2, k3, k4 = st.columns(4)
  k1.metric(
      "Volume Traité (EVP / TEU)",
      f"{total_evp:,.0f} EVP".replace(",", " "),
      f"{total_tonnage:,.0f} tonnes".replace(",", " "),
  )
  k2.metric(
      "Chiffre d'Affaires Transit",
      f"{ca_log_kmad:,.0f} k{devise}".replace(",", " "),
      f"Revenu/EVP : {revenu_unitaire_evp:,.0f} {devise}",
  )
  k3.metric(
      "Marge Nette Opérationnelle",
      f"{marge_log_kmad:,.0f} k{devise}".replace(",", " "),
      f"Taux : {taux_marge_log:.1f}%",
  )
  k4.metric(
      "Coût de Revient / EVP",
      f"{cout_unitaire_evp:,.0f} {devise}/EVP".replace(",", " "),
      f"Dont surestaries : {poids_surestaries:.1f}%",
      delta_color="inverse",
  )

  st.markdown(
      f"""
        <div class='diag-box'>
        <b>Diagnostic Supply Chain :</b> L'activité mobilise un trafic consolidé de <b>{total_evp:,.0f} EVP</b> ({total_tonnage:,.0f} tonnes) 
        avec une marge opérationnelle nette de <b>{taux_marge_log:.1f}%</b>. 
        Le taux de service client (OTIF) atteint <b>{otif_moyen:.1f}%</b>. Les frais de surestaries et stationnement portuaire représentent 
        <b>{surestaries_kmad:,.0f} k{devise}</b> ({poids_surestaries:.1f}% des coûts totaux).
        </div>
    """,
      unsafe_allow_html=True,
  )

  col_g1, col_g2 = st.columns(2)
  with col_g1:
    st.subheader("Évolution Mensuelle du Trafic (EVP) et des Marges")
    df_evol = df_vue.groupby("mois", as_index=False).agg({
        "volume_evp": "sum",
        "ca_transit_kmad": "sum",
        "cout_direct_kmad": "sum",
        "cout_surestaries_kmad": "sum",
    })
    df_evol["marge_kmad"] = (
        df_evol["ca_transit_kmad"]
        - df_evol["cout_direct_kmad"]
        - df_evol["cout_surestaries_kmad"]
    )
    ordre_mois = ["Janvier", "Fevrier", "Mars", "Avril", "Mai", "Juin"]
    df_evol["mois"] = pd.Categorical(
        df_evol["mois"], categories=ordre_mois, ordered=True
    )
    df_evol = df_evol.sort_values("mois")

    fig_evol = px.bar(
        df_evol,
        x="mois",
        y=["ca_transit_kmad", "marge_kmad"],
        barmode="group",
        title=f"CA Transit vs Marge Nette (k{devise})",
        labels={
            "value": f"Montant (k{devise})",
            "variable": "Indicateur",
            "mois": "Mois",
        },
        color_discrete_map={
            "ca_transit_kmad": "#1E3A8A",
            "marge_kmad": "#10B981",
        },
    )
    st.plotly_chart(fig_evol, use_container_width=True)

  with col_g2:
    st.subheader("Contribution par Corridor Logistique")
    df_corr = df_vue.groupby("corridor", as_index=False)["volume_evp"].sum()
    fig_corr = px.pie(
        df_corr,
        names="corridor",
        values="volume_evp",
        hole=0.45,
        title="Répartition des Volumes (EVP) par Ligne",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    st.plotly_chart(fig_corr, use_container_width=True)

# --- ONGLET 2 : PERFORMANCE PORTUAIRE & DWELL TIME ---
with tab_portuaire:
  st.subheader("Indicateurs Portuaires, Dédouanement & Efficience Flotte")
  st.caption(
      "Le Dwell Time mesure le temps d'immobilisation moyen d'un conteneur sur"
      " le terminal portuaire entre le débarquement et la sortie douane."
  )

  p1, p2, p3, p4 = st.columns(4)
  p1.metric(
      "Dwell Time Moyen Portuaire",
      f"{dwell_time_moyen:.1f} jours",
      "Objectif : < 4.5 j",
      delta_color="inverse",
  )
  p2.metric("Taux de Service (OTIF)", f"{otif_moyen:.1f}%", "Cible : > 95%")
  p3.metric("Taux de Remplissage (Load Factor)", f"{remplissage_moyen:.1f}%")
  p4.metric(
      "Coût Moyen Surestaries / EVP",
      f"{(surestaries_kmad*1000/total_evp if total_evp>0 else 0):,.0f} {devise}",
      delta_color="inverse",
  )

  st.divider()
  col_p1, col_p2 = st.columns(2)

  with col_p1:
    df_dwell = df_vue.groupby("corridor", as_index=False)[
        ["dwell_time_jours", "cout_surestaries_kmad"]
    ].mean()
    fig_dwell = px.bar(
        df_dwell,
        x="corridor",
        y="dwell_time_jours",
        text="dwell_time_jours",
        title="Dwell Time Moyen par Corridor (Jours sur terminal)",
        labels={"dwell_time_jours": "Jours", "corridor": "Corridor"},
        color="dwell_time_jours",
        color_continuous_scale="RdYlGn_r",
    )
    fig_dwell.update_traces(texttemplate="%{text:.1f} j", textposition="outside")
    fig_dwell.add_hline(
        y=5.0,
        line_dash="dash",
        line_color="#EF4444",
        annotation_text="Seuil Franchise Standard (5 j)",
    )
    st.plotly_chart(fig_dwell, use_container_width=True)

  with col_p2:
    df_otif = df_vue.groupby("corridor", as_index=False)[
        ["taux_otif_pct", "taux_remplissage_pct"]
    ].mean()
    fig_otif = go.Figure(
        data=[
            go.Bar(
                name="Taux de Service (OTIF %)",
                x=df_otif["corridor"],
                y=df_otif["taux_otif_pct"],
                marker_color="#1E3A8A",
            ),
            go.Bar(
                name="Taux Remplissage (%)",
                x=df_otif["corridor"],
                y=df_otif["taux_remplissage_pct"],
                marker_color="#0284C7",
            ),
        ]
    )
    fig_otif.update_layout(
        barmode="group",
        title="Qualité de Service (OTIF) vs Taux de Remplissage",
        yaxis=dict(range=[70, 105]),
    )
    st.plotly_chart(fig_otif, use_container_width=True)

# --- ONGLET 3 : LABO SIMULATION EXPÉDITION & WATERFALL ---
with tab_simulateur:
  st.subheader("🎓 Labo Interactif : Simulation d'Expédition, Waterfall & Bilan CO₂")
  st.caption(
      "Sélectionnez un cas d'étude prédéfini ou modifiez les curseurs pour"
      " observer l'impact du Dwell Time et des Incoterms sur la marge."
  )

  # Sélecteur de Scénarios Pédagogiques pré-chargés
  scenario_choisi = st.radio(
      "📌 Charger un scénario de simulation :",
      [
          "Cas 1 : Blocage Douanier Tanger Med (11 jours - Crise Surestaries)",
          "Cas 2 : Dédouanement Anticipé PortNet (4 jours - Zéro Surestaries)",
          "Cas 3 : Expédition Express Routière TIR Maroc-Espagne",
          "Mode Personnalisé (Saisie libre)",
      ],
      horizontal=True,
  )

  # Paramètres par défaut selon le scénario
  if "Cas 1" in scenario_choisi:
    def_incoterm = 1  # CIF
    def_equip = 1  # 40' HC (2 EVP)
    def_nb = 8
    def_prix = 240000.0
    def_fret = 18000.0
    def_douane = 5500.0
    def_franchise = 5
    def_sejour = 11
    def_penalite = 850.0
    def_distance = 14500
  elif "Cas 2" in scenario_choisi:
    def_incoterm = 1  # CIF
    def_equip = 1  # 40' HC (2 EVP)
    def_nb = 8
    def_prix = 240000.0
    def_fret = 18000.0
    def_douane = 5500.0
    def_franchise = 5
    def_sejour = 4
    def_penalite = 850.0
    def_distance = 14500
  elif "Cas 3" in scenario_choisi:
    def_incoterm = 2  # DDP
    def_equip = 2  # Remorque TIR (2 EVP)
    def_nb = 4
    def_prix = 128000.0
    def_fret = 21000.0
    def_douane = 2800.0
    def_franchise = 2
    def_sejour = 1
    def_penalite = 1200.0
    def_distance = 1850
  else:
    def_incoterm = 0
    def_equip = 0
    def_nb = 5
    def_prix = 145000.0
    def_fret = 14500.0
    def_douane = 4800.0
    def_franchise = 5
    def_sejour = 7
    def_penalite = 650.0
    def_distance = 4500

  st.divider()
  s_col1, s_col2 = st.columns(2)
  with s_col1:
    st.markdown("#### 1. Paramètres Commerciaux & Équipement")
    incoterm = st.selectbox(
        "Incoterm de référence :",
        [
            "FOB (Free On Board)",
            "CIF (Cost, Insurance & Freight)",
            "DDP (Delivered Duty Paid)",
        ],
        index=def_incoterm,
    )
    type_conteneur = st.selectbox(
        "Équipement :",
        [
            "Conteneur 20' Dry (1 EVP)",
            "Conteneur 40' High Cube (2 EVP)",
            "Remorque TIR Complète (2 EVP)",
        ],
        index=def_equip,
    )
    # Coefficient EVP
    coef_evp = 1 if "20'" in type_conteneur else 2

    nb_unites = st.number_input(
        "Nombre de conteneurs / remorques", min_value=1, value=def_nb
    )
    volume_evp_dossier = nb_unites * coef_evp
    st.caption(
        f"📦 Capacité équivalente du lot : **{volume_evp_dossier} EVP (TEU)**"
    )

    prix_vente_dossier = st.number_input(
        f"Facturation client totale ({devise})", value=def_prix, step=5000.0
    )
    distance_km = st.number_input(
        "Distance parcourue (km) pour bilan carbone",
        min_value=100,
        value=def_distance,
        step=500,
    )

  with s_col2:
    st.markdown("#### 2. Coûts Directs & Séjour Portuaire (Dwell Time)")
    fret_unitaire = st.number_input(
        f"Fret maritime / routier unitaire ({devise})",
        value=def_fret,
        step=500.0,
    )
    manutention_douane_u = st.number_input(
        f"Acconage, THC, transit & douane / unité ({devise})",
        value=def_douane,
        step=200.0,
    )
    jours_franchise = st.number_input(
        "Jours de franchise portuaire accordés (Free Time)",
        min_value=1,
        value=def_franchise,
    )
    jours_sejour_reels = st.slider(
        "Durée réelle d'immobilisation au port (jours)", 1, 20, def_sejour
    )
    tarif_surestarie_jour = st.number_input(
        f"Pénalité surestarie & magasinage / unité / jour ({devise})",
        value=def_penalite,
        step=50.0,
    )

  # Calculs financiers & environnementaux du dossier
  jours_depassement = max(0, jours_sejour_reels - jours_franchise)
  cout_fret_total = fret_unitaire * nb_unites
  cout_port_douane_total = manutention_douane_u * nb_unites
  penalite_surestaries_totale = (
      jours_depassement * tarif_surestarie_jour * nb_unites
  )

  cout_revient_dossier = (
      cout_fret_total + cout_port_douane_total + penalite_surestaries_totale
  )
  marge_dossier = prix_vente_dossier - cout_revient_dossier
  taux_marge_dossier = (
      (marge_dossier / prix_vente_dossier * 100) if prix_vente_dossier > 0 else 0
  )

  cout_par_evp = (
      cout_revient_dossier / volume_evp_dossier if volume_evp_dossier > 0 else 0
  )
  marge_par_evp = (
      marge_dossier / volume_evp_dossier if volume_evp_dossier > 0 else 0
  )

  # Calcul Empreinte Carbone CO2 (Facteurs moyens : Maritime = 15g CO2/t.km, Routier = 85g CO2/t.km, poids moyen 14T/EVP)
  tonnage_estime = volume_evp_dossier * 14.0
  facteur_emission = 0.085 if "TIR" in type_conteneur else 0.015  # en kg CO2 / t.km
  emissions_co2_tonnes = (tonnage_estime * distance_km * facteur_emission) / 1000.0

  st.divider()
  st.subheader("3. Tableau de Bord du Dossier Simulé")

  res1, res2, res3, res4, res5 = st.columns(5)
  res1.metric(
      "Coût de Revient Total",
      f"{cout_revient_dossier:,.0f} {devise}".replace(",", " "),
      f"{cout_par_evp:,.0f} {devise}/EVP",
  )
  res2.metric(
      "Pénalités Surestaries",
      f"{penalite_surestaries_totale:,.0f} {devise}".replace(",", " "),
      f"{jours_depassement} j hors franchise",
      delta_color="inverse",
  )
  res3.metric(
      "Marge Nette Dossier",
      f"{marge_dossier:,.0f} {devise}".replace(",", " "),
      f"Taux : {taux_marge_dossier:.1f}%",
  )
  res4.metric(
      "Marge Unitaire / EVP",
      f"{marge_par_evp:,.0f} {devise}/EVP".replace(",", " "),
  )
  res5.metric(
      "Empreinte Carbone (RSE)",
      f"{emissions_co2_tonnes:.2f} t CO₂",
      f"{tonnage_estime:.0f} T transportées",
  )

  if jours_depassement > 0:
    st.error(
        f"🚨 **Destruction de Marge Détectée :** Un retard de"
        f" **{jours_depassement} jour(s)** au-delà de la franchise ampute la"
        f" marge du dossier de **{penalite_surestaries_totale:,.0f} {devise}**"
        f" (soit **{(penalite_surestaries_totale/prix_vente_dossier*100):.1f}%**"
        " du chiffre d'affaires)."
    )
  else:
    st.success(
        "✅ **Performance Optimale :** Enlèvement dans les délais de"
        " franchise. Aucune pénalité portuaire encourue."
    )

  # Graphique Waterfall (Cascade de formation de la marge)
  st.subheader("4. Cascade de Formation de la Marge (Waterfall Chart)")
  fig_waterfall = go.Figure(
      go.Waterfall(
          name="Décomposition Dossier",
          orientation="v",
          measure=["absolute", "relative", "relative", "relative", "total"],
          x=[
              "Chiffre d'Affaires",
              "Fret Transport",
              "Acconage & Douane",
              "Surestaries Port",
              "Marge Nette",
          ],
          textposition="outside",
          text=[
              f"{prix_vente_dossier:,.0f}",
              f"-{cout_fret_total:,.0f}",
              f"-{cout_port_douane_total:,.0f}",
              f"-{penalite_surestaries_totale:,.0f}",
              f"{marge_dossier:,.0f}",
          ],
          y=[
              prix_vente_dossier,
              -cout_fret_total,
              -cout_port_douane_total,
              -penalite_surestaries_totale,
              marge_dossier,
          ],
          connector={"line": {"color": "rgb(100, 116, 139)"}},
          decreasing={"marker": {"color": "#EF4444"}},
          increasing={"marker": {"color": "#1E3A8A"}},
          totals={"marker": {"color": "#10B981" if marge_dossier >= 0 else "#DC2626"}},
      )
  )
  fig_waterfall.update_layout(
      title=f"Cascade de Formation du Résultat sur le Dossier ({devise})",
      yaxis_title=f"Montant ({devise})",
      showlegend=False,
  )
  st.plotly_chart(fig_waterfall, use_container_width=True)

# --- ONGLET 4 : SIMULATEUR BUDGÉTAIRE SUPPLY CHAIN (WHAT-IF) ---
with tab_whatif:
  st.subheader("🔮 Simulateur Budgétaire Global (What-If Supply Chain)")
  st.caption(
      "Mesurez l'impact d'un plan d'action logistique global sur la rentabilité"
      " annuelle des corridors."
  )

  w_col1, w_col2, w_col3 = st.columns(3)
  with w_col1:
    var_trafic_pct = st.slider(
        "Croissance du volume EVP (%)", -20, 30, 10, step=1
    )
  with w_col2:
    reduction_surestaries_pct = st.slider(
        "Réduction des surestaries via PortNet (%)", 0, 80, 40, step=5
    )
  with w_col3:
    variation_fret_pct = st.slider(
        "Variation des taux de fret achats (%)", -15, 25, 3, step=1
    )

  ca_simule = ca_log_kmad * (1 + var_trafic_pct / 100.0)
  cout_direct_simule = (
      cout_direct_kmad
      * (1 + var_trafic_pct / 100.0)
      * (1 + variation_fret_pct / 100.0)
  )
  surestaries_simulees = (
      surestaries_kmad
      * (1 + var_trafic_pct / 100.0)
      * (1 - reduction_surestaries_pct / 100.0)
  )

  marge_simulee = ca_simule - cout_direct_simule - surestaries_simulees
  gain_marge = marge_simulee - marge_log_kmad

  m1, m2, m3 = st.columns(3)
  m1.metric(
      "CA Transit Projeté",
      f"{ca_simule:,.0f} k{devise}".replace(",", " "),
      f"{var_trafic_pct:+}%",
  )
  m2.metric(
      "Économie Surestaries",
      f"{(surestaries_kmad - surestaries_simulees):+,.0f} k{devise}".replace(
          ",", " "
      ),
  )
  m3.metric(
      "Nouvelle Marge Nette",
      f"{marge_simulee:,.0f} k{devise}".replace(",", " "),
      f"{gain_marge:+,.0f} k{devise}",
  )

# --- ONGLET 5 : NOTE D'AUDIT LOGISTIQUE PDF ---
with tab_audit:
  st.subheader("📄 Note de Synthèse Logistique & Portuaire (PDF)")


  def generer_pdf_logistique(
      periode,
      corr,
      dev,
      evp,
      ton,
      ca,
      marge,
      tx_marge,
      dwell,
      otif,
      surest,
      logo_p,
  ):
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    if logo_p.exists():
      pdf.image(str(logo_p), x=15, y=10, w=35)
      pdf.set_xy(55, 15)
    else:
      pdf.set_xy(15, 15)

    pdf.set_font("Helvetica", "B", 15)
    pdf.set_text_color(30, 58, 138)
    pdf.cell(
        0,
        9,
        "NOTE DE CONTRÔLE DE GESTION - LOGISTIQUE & TRANSIT",
        ln=True,
        align="L" if logo_p.exists() else "C",
    )

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 116, 139)
    if logo_p.exists():
      pdf.set_x(55)
    pdf.cell(
        0,
        6,
        f"Période : {periode} | Périmètre : {corr} | Direction Supply Chain",
        ln=True,
    )
    pdf.ln(12)

    pdf.set_draw_color(226, 232, 240)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(6)

    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 8, "1. Volumes & Rentabilité Opérationnelle", ln=True)
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 10)
    pdf.cell(90, 8, f"  - Trafic Traite : {evp:,.0f} EVP ({ton:,.0f} T)", 1)
    pdf.cell(90, 8, f"  - Chiffre d'Affaires : {ca:,.0f} k{dev}", 1, ln=True)
    pdf.cell(90, 8, f"  - Marge Nette Transit : {marge:,.0f} k{dev}", 1)
    pdf.cell(90, 8, f"  - Taux de Marge : {tx_marge:.1f} %", 1, ln=True)
    pdf.ln(6)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "2. Efficience Portuaire & Qualité de Service", ln=True)
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 10)
    pdf.cell(90, 8, f"  - Dwell Time Moyen : {dwell:.1f} jours", 1)
    pdf.cell(90, 8, f"  - Taux de Service (OTIF) : {otif:.1f} %", 1, ln=True)
    pdf.cell(90, 8, f"  - Cout Surestaries : {surest:,.0f} k{dev}", 1)
    pdf.cell(90, 8, "  - Statut Douane : Fluide", 1, ln=True)
    pdf.ln(6)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "3. Recommandations du Contrôleur de Gestion", ln=True)
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(51, 65, 85)
    reco = (
        f"L'activite logistique totalise {evp:,.0f} EVP pour une marge nette de"
        f" {tx_marge:.1f}%.\nLe Dwell Time moyen de {dwell:.1f} jours genere"
        f" {surest:,.0f} k{dev} de frais de surestaries et stationnement.\nIl"
        " est recommande d'anticiper les declarations douanieres (BAD/DUM)"
        " avant l'arrivee navire afin de ramener le sejour terminal sous les"
        " 4 jours et proteger la marge unitaire par EVP."
    )
    pdf.multi_cell(180, 5, reco, 1)

    return bytes(pdf.output())


  pdf_log_bytes = generer_pdf_logistique(
      mois_choisi,
      corridor_choisi,
      devise,
      total_evp,
      total_tonnage,
      ca_log_kmad,
      marge_log_kmad,
      taux_marge_log,
      dwell_time_moyen,
      otif_moyen,
      surestaries_kmad,
      chemin_logo,
  )

  st.download_button(
      label="📥 Télécharger la Note d'Audit Logistique (PDF)",
      data=pdf_log_bytes,
      file_name=f"Audit_Logistique_Portuaire_{mois_choisi}.pdf",
      mime="application/pdf",
  )