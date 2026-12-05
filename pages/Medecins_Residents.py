import io
import re
from datetime import datetime
import pandas as pd
import plotly.express as px
import streamlit as st
from fpdf import FPDF

st.set_page_config(
    page_title="Pilotage RH - Médecins Résidents",
    page_icon="🩺",
    layout="wide",
)

# --- STYLE CLAIR CORPORATIF ---
st.markdown(
    """
    <style>
    .stApp { background-color: #F8FAFC; color: #0F172A; }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 14px 18px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    .id-card {
        background: linear-gradient(135deg, #FFFFFF 0%, #F1F5F9 100%);
        border: 1px solid #CBD5E1;
        border-left: 6px solid #0284C7;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px -1px rgba(15, 23, 42, 0.07);
    }
    .rtl-box {
        direction: rtl;
        text-align: right;
        font-family: 'Segoe UI', Tahoma, sans-serif;
        background-color: #FFFFFF;
        padding: 16px;
        border-radius: 10px;
        border: 1px solid #E2E8F0;
        border-right: 5px solid #0F766E;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🩺 Pilotage RH & Audit Intégral — Médecins Résidents")
st.caption("Indicateurs globaux, suivi 2026, mouvements, paiements bénévoles, détection d'anomalies et éditions PDF")

uploaded_file = st.sidebar.file_uploader(
    "📂 Importer le classeur Excel (.xlsx)",
    type=["xlsx", "xls"],
)

def sanitize_sheet_name(name):
    """Nettoie un nom d'onglet Excel pour éviter toute ValueError (caractères interdits et > 31 car.)."""
    cleaned = re.sub(r'[\\/*?:\[\]]', '-', str(name)).strip()
    return cleaned[:31] if cleaned else "Feuille"

def clean_text_pdf(val):
    if pd.isna(val) or str(val).strip() in ["", "nan", "NaT", "None"]:
        return "-"
    txt = str(val).strip()
    return txt.encode("latin-1", "replace").decode("latin-1")

@st.cache_data
def load_and_clean_sheets(file_bytes):
    xls = pd.ExcelFile(io.BytesIO(file_bytes))
    data = {}
    for sheet in xls.sheet_names:
        if "Paiemant" in sheet or "Paiement" in sheet:
            df_raw = pd.read_excel(xls, sheet_name=sheet, header=1)
        else:
            df_raw = pd.read_excel(xls, sheet_name=sheet)
        df_raw.columns = [str(c).strip() for c in df_raw.columns]
        df_raw = df_raw.dropna(how="all").reset_index(drop=True)
        data[sheet] = df_raw

    if "base Globale résidents" in data:
        df_b = data["base Globale résidents"].copy()
        if "Sexe" in df_b.columns:
            df_b["Sexe_Brut"] = df_b["Sexe"].fillna("MANQUANT").astype(str).str.strip()
            df_b["Sexe"] = (
                df_b["Sexe"]
                .astype(str)
                .str.strip()
                .str.upper()
                .replace({"H": "M", "NAN": "Non renseigné", "": "Non renseigné"})
            )
        if "CIN" in df_b.columns:
            df_b["CIN"] = df_b["CIN"].astype(str).str.strip().str.upper()
        for col_dt in ["Date de début de formation", "Date de prise de service", "Date de Fin de formation"]:
            if col_dt in df_b.columns:
                df_b[col_dt] = pd.to_datetime(df_b[col_dt], errors="coerce")
        data["base Globale résidents"] = df_b

    return data

# --- MOTEUR DE DÉTECTION DES ANOMALIES ---
def detect_anomalies(df_base, df_mouv):
    anomalies = {}

    # 1. Doublons CIN
    if "CIN" in df_base.columns:
        cin_s = df_base["CIN"].astype(str).str.strip().str.upper()
        mask_cin = cin_s.duplicated(keep=False) & ~cin_s.isin(["NAN", "NONE", ""])
        anomalies["Doublons CIN"] = df_base[mask_cin].sort_values("CIN")
    else:
        anomalies["Doublons CIN"] = pd.DataFrame()

    # 2. Noms doubles ou inversés (FR)
    if "Nom" in df_base.columns and "Prénom" in df_base.columns:
        nom_clean = df_base["Nom"].fillna("").astype(str).str.strip().str.upper().str.replace(r"\s+", " ", regex=True)
        prenom_clean = df_base["Prénom"].fillna("").astype(str).str.strip().str.upper().str.replace(r"\s+", " ", regex=True)
        cle_canonique = [
            " ".join(sorted([n, p])) if (n or p) else ""
            for n, p in zip(nom_clean, prenom_clean)
        ]
        s_canon = pd.Series(cle_canonique, index=df_base.index)
        mask_nom = s_canon.duplicated(keep=False) & (s_canon != "")
        anomalies["Noms Doubles ou Inverses FR"] = df_base[mask_nom].sort_values(["Nom", "Prénom"])
    else:
        anomalies["Noms Doubles ou Inverses FR"] = pd.DataFrame()

    # 3. Noms doubles (Arabe)
    if "الاسم و النسب" in df_base.columns:
        ar_clean = df_base["الاسم و النسب"].fillna("").astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
        mask_ar = ar_clean.duplicated(keep=False) & (ar_clean != "")
        anomalies["Noms Doubles Arabe"] = df_base[mask_ar].sort_values("الاسم و النسب")
    else:
        anomalies["Noms Doubles Arabe"] = pd.DataFrame()

    # 4. Actifs présents dans MOUVEMENT (cessation / abandon)
    if "CIN" in df_base.columns and not df_mouv.empty and "CIN" in df_mouv.columns:
        cins_partis = set(df_mouv["CIN"].dropna().astype(str).str.strip().str.upper()) - {"", "NAN", "NONE"}
        mask_actif_parti = df_base["CIN"].isin(cins_partis)
        df_conflit = df_base[mask_actif_parti].copy()
        if not df_conflit.empty and "Situation" in df_mouv.columns:
            mouv_unique = df_mouv.dropna(subset=["CIN"]).copy()
            mouv_unique["CIN_CLEAN"] = mouv_unique["CIN"].astype(str).str.strip().str.upper()
            motif_map = mouv_unique.drop_duplicates("CIN_CLEAN").set_index("CIN_CLEAN")["Situation"].to_dict()
            df_conflit["Motif_Mouvement"] = df_conflit["CIN"].map(motif_map)
        anomalies["Actifs dans MOUVEMENT"] = df_conflit
    else:
        anomalies["Actifs dans MOUVEMENT"] = pd.DataFrame()

    # 5. Sexe manquant ou code invalide (ex: H au lieu de M)
    if "Sexe_Brut" in df_base.columns:
        mask_sexe = ~df_base["Sexe_Brut"].str.upper().isin(["M", "F"])
        anomalies["Sexe Manquant ou Invalide"] = df_base[mask_sexe]
    else:
        anomalies["Sexe Manquant ou Invalide"] = pd.DataFrame()

    # 6. Dates incohérentes (Fin < Début)
    if "Date de début de formation" in df_base.columns and "Date de Fin de formation" in df_base.columns:
        mask_dates = df_base["Date de Fin de formation"] < df_base["Date de début de formation"]
        anomalies["Dates Incoherentes"] = df_base[mask_dates]
    else:
        anomalies["Dates Incoherentes"] = pd.DataFrame()

    total_rows = max(len(df_base), 1)
    lignes_en_anomalie = set()
    for df_anom in anomalies.values():
        lignes_en_anomalie.update(df_anom.index.tolist())
    score_integrite = round(max(0.0, (1 - len(lignes_en_anomalie) / total_rows) * 100), 1)

    return anomalies, score_integrite, len(lignes_en_anomalie)

# --- GÉNÉRATEURS PDF ---
def generate_global_report_pdf(df_base, df_sit26, df_mouv, df_paie, anomalies, score_integrite):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 10, clean_text_pdf("RAPPORT EXECUTIF & AUDIT RH - MEDECINS RESIDENTS"), ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, clean_text_pdf(f"Date d'edition : {datetime.now().strftime('%d/%m/%Y %H:%M')}"), ln=True, align="C")
    pdf.ln(5)

    # 1. Synthèse globale
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(241, 245, 249)
    pdf.cell(0, 8, clean_text_pdf("1. SYNTHESE DES EFFECTIFS & INDICATEURS CLES"), ln=True, fill=True)
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 10)

    total = len(df_base)
    nb_cont = df_base["Statut"].astype(str).str.contains("Contrat", case=False, na=False).sum() if "Statut" in df_base.columns else 0
    nb_ben = df_base["Statut"].astype(str).str.contains("Bénévole", case=False, na=False).sum() if "Statut" in df_base.columns else 0
    nb_f = (df_base["Sexe"] == "F").sum() if "Sexe" in df_base.columns else 0
    nb_m = (df_base["Sexe"] == "M").sum() if "Sexe" in df_base.columns else 0

    lignes_kpi = [
        f"- Effectif total en base globale : {total} residents ({nb_f} Femmes / {nb_m} Hommes)",
        f"- Contractuels (MS & CHU) : {nb_cont} ({round(nb_cont/total*100,1) if total else 0}%)",
        f"- Residents Benevoles : {nb_ben} ({round(nb_ben/total*100,1) if total else 0}%)",
        f"- Score d'integrite de la base : {score_integrite}%",
        f"- Dossiers Situation 2026 : {len(df_sit26)} | Mouvements : {len(df_mouv)} | Paiements Benevoles : {len(df_paie)}",
    ]
    for l in lignes_kpi:
        pdf.cell(0, 6, clean_text_pdf(l), ln=True)
    pdf.ln(4)

    # 2. Bilan des anomalies
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, clean_text_pdf("2. AUDIT DE QUALITE & ANOMALIES DETECTEES"), ln=True, fill=True)
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 10)
    for titre_anom, df_a in anomalies.items():
        pdf.cell(140, 6, clean_text_pdf(f"  {titre_anom}"), border="B")
        pdf.cell(40, 6, clean_text_pdf(f"{len(df_a)} cas"), border="B", ln=True, align="R")
    pdf.ln(4)

    # 3. Top Spécialités
    if "Spécialité" in df_base.columns:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, clean_text_pdf("3. TOP 10 DES SPECIALITES"), ln=True, fill=True)
        pdf.ln(2)
        pdf.set_font("Helvetica", "", 10)
        top_s = df_base["Spécialité"].dropna().astype(str).str.strip().value_counts().head(10)
        for spec, count in top_s.items():
            pdf.cell(140, 6, clean_text_pdf(f"  {spec}"), border="B")
            pdf.cell(40, 6, clean_text_pdf(f"{count} residents"), border="B", ln=True, align="R")

    return bytes(pdf.output())

def generate_personal_card_pdf(row):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_fill_color(2, 132, 199)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 12, clean_text_pdf("FICHE INDIVIDUELLE DU MEDECIN RESIDENT"), ln=True, align="C", fill=True)
    pdf.set_text_color(15, 23, 42)
    pdf.ln(6)

    champs = [
        ("Nom & Prenom", f"{row.get('Nom', '')} {row.get('Prénom', '')}"),
        ("CIN", row.get("CIN", "-")),
        ("Matricule / PPR", row.get("matricule", "-")),
        ("Sexe", row.get("Sexe", "-")),
        ("Telephone", row.get("N° Telephone", "-")),
        ("Ville / Adresse", f"{row.get('المدينة', '')} - {row.get('adress', '')}"),
        ("Statut Juridique", row.get("Statut", "-")),
        ("Categorie / Option", f"{row.get('categorie', '-')} ({row.get('Option', '-')})"),
        ("Specialite", row.get("Spécialité", "-")),
        ("Service d'affectation", row.get("Service", "-")),
        ("Hopital", row.get("Hôpital", "-")),
        ("Annee de formation", row.get("Année", "-")),
        ("Date prise de service", str(row.get("Date de prise de service", "-"))[:10]),
        ("Date fin de formation", str(row.get("Date de Fin de formation", "-"))[:10]),
        ("Observation", row.get("Observation", "-")),
    ]

    for label, val in champs:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_fill_color(241, 245, 249)
        pdf.cell(65, 8, clean_text_pdf(f" {label}"), border=1, fill=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(125, 8, clean_text_pdf(f" {val}"), border=1, ln=True)

    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 9)
    pdf.cell(0, 6, clean_text_pdf(f"Document genere le {datetime.now().strftime('%d/%m/%Y')} - Direction des Ressources Humaines"), ln=True, align="R")
    return bytes(pdf.output())

if uploaded_file is None:
    st.info("👈 Importez votre fichier **`BASE DES MEDECINS RESIDENTS FINALE (1).xlsx`** dans la barre latérale.")
    st.stop()

sheets = load_and_clean_sheets(uploaded_file.getvalue())
df_base = sheets.get("base Globale résidents", pd.DataFrame())
df_sit26 = sheets.get("SITUATION   BASE  2026", pd.DataFrame())
df_mouv = sheets.get("MOUVEMENT", pd.DataFrame())
df_paie = sheets.get("Situation Paiemant Bénévole  24", pd.DataFrame())

anomalies_dict, score_integrite, nb_dossiers_anomalies = detect_anomalies(df_base, df_mouv)

# --- CALCULS DE TOUS LES INDICATEURS ---
total_res = len(df_base)
nb_cont = df_base["Statut"].astype(str).str.contains("Contrat", case=False, na=False).sum() if "Statut" in df_base.columns else 0
nb_ben = df_base["Statut"].astype(str).str.contains("Bénévole", case=False, na=False).sum() if "Statut" in df_base.columns else 0
nb_femmes = (df_base["Sexe"] == "F").sum() if "Sexe" in df_base.columns else 0
taux_fem = round(nb_femmes / total_res * 100, 1) if total_res else 0

nb_doublons_tot = (
    len(anomalies_dict["Doublons CIN"])
    + len(anomalies_dict["Noms Doubles ou Inverses FR"])
    + len(anomalies_dict["Noms Doubles Arabe"])
)
nb_actifs_mouv = len(anomalies_dict["Actifs dans MOUVEMENT"])

# Indicateurs Situation 2026 & Paiement Bénévoles
nb_sit26 = len(df_sit26)
nb_paie_tot = len(df_paie)
nb_paie_attente = (
    df_paie["Paiement"].astype(str).str.contains("pas encore|non|attente", case=False, na=False).sum()
    if (not df_paie.empty and "Paiement" in df_paie.columns)
    else 0
)

# --- BARRE LATÉRALE : EXPORTS ---
st.sidebar.divider()
st.sidebar.subheader("📥 Rapports & Exports")

pdf_rapport_bytes = generate_global_report_pdf(df_base, df_sit26, df_mouv, df_paie, anomalies_dict, score_integrite)
st.sidebar.download_button(
    label="📄 Télécharger le Rapport RH (PDF)",
    data=pdf_rapport_bytes,
    file_name=f"Rapport_RH_Residents_{datetime.now().strftime('%Y%m%d')}.pdf",
    mime="application/pdf",
    use_container_width=True,
)

output_xlsx = io.BytesIO()
with pd.ExcelWriter(output_xlsx, engine="openpyxl") as writer:
    for name, df_sheet in sheets.items():
        df_sheet.drop(columns=["Sexe_Brut"], errors="ignore").to_excel(
            writer, sheet_name=sanitize_sheet_name(name), index=False
        )

st.sidebar.download_button(
    label="📊 Exporter la Base Nettoyée (.xlsx)",
    data=output_xlsx.getvalue(),
    file_name="BASE_MEDECINS_RESIDENTS_NETTOYEE.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
)

# --- BANDEAU KPI (LIGNE 1 : EFFECTIFS & QUALITÉ) ---
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Effectif Base Globale", total_res, f"{taux_fem}% Femmes")
k2.metric("Contractuels (MS & CHU)", nb_cont, f"{round(nb_cont/total_res*100, 1) if total_res else 0}%")
k3.metric("Résidents Bénévoles", nb_ben, f"{round(nb_ben/total_res*100, 1) if total_res else 0}%")
k4.metric(
    "Score Intégrité Base",
    f"{score_integrite}%",
    f"{nb_dossiers_anomalies} dossier(s) à vérifier",
    delta_color="inverse" if nb_dossiers_anomalies > 0 else "normal",
)
k5.metric(
    "Doublons & Conflits",
    nb_doublons_tot + nb_actifs_mouv,
    f"{nb_actifs_mouv} actif(s) en Mouvement",
    delta_color="inverse" if (nb_doublons_tot + nb_actifs_mouv) > 0 else "normal",
)

# --- BANDEAU KPI (LIGNE 2 : SUIVI OPÉRATIONNEL 2026, MOUVEMENTS & PAIE) ---
s1, s2, s3, s4 = st.columns(4)
s1.metric("Dossiers Situation 2026", nb_sit26)
s2.metric("Mouvements & Cessations", len(df_mouv))
s3.metric("Dossiers Paie Bénévoles", nb_paie_tot)
s4.metric(
    "Paiements Bénévoles en attente",
    nb_paie_attente,
    f"{round((nb_paie_tot - nb_paie_attente)/nb_paie_tot*100, 1) if nb_paie_tot else 0}% traités",
    delta_color="inverse" if nb_paie_attente > 0 else "normal",
)

st.divider()

# --- ONGLETS ---
tab_dash, tab_anom, tab_carte, tab_base, tab_sit26, tab_mouv, tab_paie = st.tabs([
    "📊 Tableau de Bord Complet",
    f"🚨 Détection d'Anomalies ({nb_dossiers_anomalies})",
    "🪪 Carte Personnelle (PDF)",
    "📋 Base Globale",
    "🗂️ Situation 2026",
    "🔄 Mouvements",
    "💳 Paiement Bénévoles",
])

# 1. TABLEAU DE BORD COMPLET (TOUS LES INDICATEURS)
with tab_dash:
    c1, c2 = st.columns(2)
    with c1:
        if "Statut" in df_base.columns and "Sexe" in df_base.columns:
            fig_statut = px.histogram(
                df_base.dropna(subset=["Statut"]),
                x="Statut",
                color="Sexe",
                barmode="group",
                title="1. Répartition par Statut juridique et Sexe",
                color_discrete_map={"F": "#EC4899", "M": "#0284C7", "Non renseigné": "#94A3B8"},
            )
            fig_statut.update_layout(plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig_statut, use_container_width=True)

    with c2:
        if "Spécialité" in df_base.columns:
            top_spec = df_base["Spécialité"].dropna().astype(str).str.strip().value_counts().head(12).reset_index()
            top_spec.columns = ["Spécialité", "Effectif"]
            fig_spec = px.bar(
                top_spec,
                x="Effectif",
                y="Spécialité",
                orientation="h",
                title="2. Top 12 des Spécialités Médicales & Chirurgicales",
                color_discrete_sequence=["#0F766E"],
            )
            fig_spec.update_layout(yaxis={"categoryorder": "total ascending"}, plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig_spec, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        if "Hôpital" in df_base.columns:
            hop_df = df_base["Hôpital"].dropna().astype(str).str.strip().value_counts().reset_index()
            hop_df.columns = ["Hôpital", "Effectif"]
            fig_hop = px.pie(hop_df, names="Hôpital", values="Effectif", hole=0.45, title="3. Répartition par Établissement Hospitalier")
            st.plotly_chart(fig_hop, use_container_width=True)

    with c4:
        if "categorie" in df_base.columns:
            cat_df = df_base["categorie"].dropna().astype(str).str.strip().value_counts().reset_index()
            cat_df.columns = ["Catégorie", "Effectif"]
            fig_cat = px.bar(
                cat_df,
                x="Catégorie",
                y="Effectif",
                title="4. Répartition par Voie d'accès (Sur Concours / Sur Titre)",
                color_discrete_sequence=["#2563EB"],
            )
            fig_cat.update_layout(plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig_cat, use_container_width=True)

    c5, c6 = st.columns(2)
    with c5:
        if not df_mouv.empty and "Situation" in df_mouv.columns:
            mouv_df = df_mouv["Situation"].dropna().astype(str).str.strip().value_counts().head(8).reset_index()
            mouv_df.columns = ["Motif", "Nombre"]
            fig_mouv = px.bar(
                mouv_df,
                x="Nombre",
                y="Motif",
                orientation="h",
                title="5. Principaux Motifs de Mouvement & Cessation",
                color_discrete_sequence=["#D97706"],
            )
            fig_mouv.update_layout(yaxis={"categoryorder": "total ascending"}, plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig_mouv, use_container_width=True)

    with c6:
        if not df_paie.empty and "Paiement" in df_paie.columns:
            paie_df = df_paie["Paiement"].fillna("Non renseigné").astype(str).str.strip().value_counts().reset_index()
            paie_df.columns = ["Statut Paiement", "Dossiers"]
            fig_paie = px.pie(
                paie_df,
                names="Statut Paiement",
                values="Dossiers",
                hole=0.45,
                title="6. Avancement des Paiements Bénévoles",
                color_discrete_sequence=["#059669", "#EF4444", "#F59E0B", "#64748B"],
            )
            st.plotly_chart(fig_paie, use_container_width=True)

# 2. DÉTECTION D'ANOMALIES
with tab_anom:
    st.subheader("🚨 Centre de Détection des Anomalies & Contrôle d'Intégrité")
    st.caption("Vérification automatique des noms doubles (FR/AR), inversions Nom/Prénom, doublons CIN, résidents déjà partis dans MOUVEMENT et champs manquants.")

    cols_a = st.columns(3)
    for idx, (titre_a, df_a) in enumerate(anomalies_dict.items()):
        with cols_a[idx % 3]:
            statut_txt = "✅ Aucun cas" if len(df_a) == 0 else f"⚠️ {len(df_a)} ligne(s)"
            st.metric(titre_a, len(df_a), statut_txt, delta_color="inverse" if len(df_a) > 0 else "off")

    st.divider()

    types_avec_cas = [k for k, v in anomalies_dict.items() if len(v) > 0]
    if not types_avec_cas:
        st.success("🎉 Aucune anomalie détectée dans votre base !")
    else:
        choix_anom = st.selectbox(
            "Sélectionner la catégorie d'anomalie à inspecter :",
            types_avec_cas,
        )
        df_selected_anom = anomalies_dict[choix_anom].drop(columns=["Sexe_Brut"], errors="ignore")
        cols_affichage = [
            c for c in [
                "CIN", "matricule", "Nom", "Prénom", "الاسم و النسب",
                "Sexe", "Statut", "Spécialité", "Hôpital", "Motif_Mouvement", "Observation"
            ] if c in df_selected_anom.columns
        ]
        st.dataframe(df_selected_anom[cols_affichage], use_container_width=True, height=360)

        # Export Excel sécurisé des anomalies
        buf_anom = io.BytesIO()
        with pd.ExcelWriter(buf_anom, engine="openpyxl") as writer:
            for k, df_a in anomalies_dict.items():
                if not df_a.empty:
                    df_a.drop(columns=["Sexe_Brut"], errors="ignore").to_excel(
                        writer, sheet_name=sanitize_sheet_name(k), index=False
                    )
        st.download_button(
            label="📥 Télécharger le fichier des Anomalies à corriger (.xlsx)",
            data=buf_anom.getvalue(),
            file_name=f"Anomalies_Base_Residents_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

# 3. CARTE PERSONNELLE & FICHE BILINGUE + TÉLÉCHARGEMENT PDF
with tab_carte:
    st.subheader("🪪 Carte Personnelle du Médecin Résident & Export PDF")
    if not df_base.empty and "CIN" in df_base.columns:
        df_base["Label_Select"] = (
            df_base["CIN"].astype(str)
            + " — "
            + df_base.get("Nom", "").astype(str)
            + " "
            + df_base.get("Prénom", "").astype(str)
            + " ("
            + df_base.get("Spécialité", "").astype(str)
            + ")"
        )
        choix = st.selectbox("Rechercher un médecin résident (Nom, CIN ou Spécialité) :", df_base["Label_Select"].tolist())
        row = df_base[df_base["Label_Select"] == choix].iloc[0]

        col_fr, col_ar = st.columns([1.2, 1])
        with col_fr:
            st.markdown(
                f"""
                <div class="id-card">
                    <h3 style="margin-top:0; color:#0284C7;">Dr. {row.get('Nom', '')} {row.get('Prénom', '')}</h3>
                    <p><strong>CIN :</strong> {row.get('CIN', '-')} &nbsp;|&nbsp; <strong>Matricule :</strong> {row.get('matricule', '-')}</p>
                    <p><strong>Statut :</strong> {row.get('Statut', '-')} &nbsp;|&nbsp; <strong>Catégorie :</strong> {row.get('categorie', '-')}</p>
                    <p><strong>Spécialité :</strong> {row.get('Spécialité', '-')}</p>
                    <p><strong>Service :</strong> {row.get('Service', '-')}</p>
                    <p><strong>Hôpital :</strong> {row.get('Hôpital', '-')}</p>
                    <p><strong>Téléphone :</strong> {row.get('N° Telephone', '-')} &nbsp;|&nbsp; <strong>Année :</strong> {row.get('Année', '-')}</p>
                    <p style="margin-bottom:0;"><strong>Observation :</strong> {row.get('Observation', '-')}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col_ar:
            st.markdown(
                f"""
                <div class="rtl-box">
                    <h4 style="margin-top:0; color:#0F766E;">البطاقة الشخصية للطبيب المقيم</h4>
                    <p><strong>الاسم والنسب :</strong> {row.get('الاسم و النسب', '-')}</p>
                    <p><strong>رقم البطاقة الوطنية :</strong> {row.get('CIN', '-')}</p>
                    <p><strong>الوضع القانوني :</strong> {row.get('الوضع القانوني', '-')}</p>
                    <p><strong>التخصص :</strong> {row.get('التخصص', '-')}</p>
                    <p><strong>المصلحة :</strong> {row.get('المصلحة', '-')}</p>
                    <p style="margin-bottom:0;"><strong>المستشفى :</strong> {row.get('مستشفى', '-')}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.write("")
        card_pdf_bytes = generate_personal_card_pdf(row)
        st.download_button(
            label=f"⬇️ Télécharger la Carte Personnelle de Dr. {row.get('Nom', '')} (PDF)",
            data=card_pdf_bytes,
            file_name=f"Carte_Resident_{row.get('CIN', 'ID')}_{row.get('Nom', '')}.pdf",
            mime="application/pdf",
        )

# 4. BASE GLOBALE + EXPORT FILTRÉ
with tab_base:
    f1, f2, f3, f4 = st.columns(4)
    search_q = f1.text_input("🔍 Recherche (CIN, Nom, الاسم)")
    sel_statut = f2.selectbox("Statut", ["Tous"] + sorted(df_base["Statut"].dropna().astype(str).unique().tolist()))
    sel_hop = f3.selectbox("Hôpital", ["Tous"] + sorted(df_base["Hôpital"].dropna().astype(str).unique().tolist()))
    sel_spec = f4.selectbox("Spécialité", ["Toutes"] + sorted(df_base["Spécialité"].dropna().astype(str).unique().tolist()))

    filtered = df_base.drop(columns=["Sexe_Brut", "Label_Select"], errors="ignore").copy()
    if sel_statut != "Tous":
        filtered = filtered[filtered["Statut"].astype(str) == sel_statut]
    if sel_hop != "Tous":
        filtered = filtered[filtered["Hôpital"].astype(str) == sel_hop]
    if sel_spec != "Toutes":
        filtered = filtered[filtered["Spécialité"].astype(str) == sel_spec]
    if search_q:
        mask = filtered.astype(str).apply(lambda col: col.str.contains(search_q, case=False, na=False)).any(axis=1)
        filtered = filtered[mask]

    c_info, c_dl = st.columns([3, 1])
    c_info.write(f"**{len(filtered)}** dossier(s) affiché(s)")
    buf_filt = io.BytesIO()
    filtered.to_excel(buf_filt, index=False, engine="openpyxl")
    c_dl.download_button(
        "📥 Exporter cette sélection (.xlsx)",
        data=buf_filt.getvalue(),
        file_name="Extraction_Residents_Filtree.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    st.dataframe(filtered, use_container_width=True, height=460)

# 5. SITUATION 2026
with tab_sit26:
    if not df_sit26.empty:
        if "Observation" in df_sit26.columns:
            obs_opts = ["Toutes"] + sorted(df_sit26["Observation"].dropna().astype(str).unique().tolist())
            sel_obs26 = st.selectbox("Filtrer Situation 2026 par Observation :", obs_opts)
            df_s26_v = df_sit26 if sel_obs26 == "Toutes" else df_sit26[df_sit26["Observation"].astype(str) == sel_obs26]
        else:
            df_s26_v = df_sit26
        st.dataframe(df_s26_v, use_container_width=True, height=480)

# 6. MOUVEMENTS
with tab_mouv:
    if not df_mouv.empty:
        if "Situation" in df_mouv.columns:
            m_opts = ["Tous"] + sorted(df_mouv["Situation"].dropna().astype(str).unique().tolist())
            sel_m = st.selectbox("Filtrer Mouvements par Motif :", m_opts)
            df_mv_v = df_mouv if sel_m == "Tous" else df_mouv[df_mouv["Situation"].astype(str) == sel_m]
        else:
            df_mv_v = df_mouv
        st.dataframe(df_mv_v, use_container_width=True, height=480)

# 7. PAIEMENT BÉNÉVOLES
with tab_paie:
    if not df_paie.empty:
        if "Paiement" in df_paie.columns:
            p_opts = ["Tous"] + sorted(df_paie["Paiement"].dropna().astype(str).unique().tolist())
            sel_p = st.selectbox("Filtrer par État de Paiement :", p_opts)
            df_p_v = df_paie if sel_p == "Tous" else df_paie[df_paie["Paiement"].astype(str) == sel_p]
        else:
            df_p_v = df_paie
        st.dataframe(df_p_v, use_container_width=True, height=480)