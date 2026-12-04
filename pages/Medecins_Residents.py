import io
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Gestion RH - Médecins Résidents",
    page_icon="🩺",
    layout="wide",
)

# Style clair épuré aligné avec votre portail décisionnel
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
    .rtl-box {
        direction: rtl;
        text-align: right;
        font-family: 'Segoe UI', Tahoma, sans-serif;
        background-color: #F1F5F9;
        padding: 12px 16px;
        border-radius: 8px;
        border-right: 4px solid #0284C7;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🩺 Gestion RH — Médecins Résidents")
st.caption("Suivi des effectifs, situations administratives 2026, mouvements et paiements des bénévoles")

# --- CHARGEMENT DU FICHIER EXCEL ---
uploaded_file = st.sidebar.file_uploader(
    "📂 Importer le fichier Excel Résidents (.xlsx)",
    type=["xlsx", "xls"],
)

@st.cache_data
def load_excel_sheets(file_bytes):
    xls = pd.ExcelFile(io.BytesIO(file_bytes))
    data = {}
    for sheet in xls.sheet_names:
        if "Paiemant" in sheet or "Paiement" in sheet:
            # L'en-tête réel est à la ligne index 1 (ligne 2 sur Excel)
            df_raw = pd.read_excel(xls, sheet_name=sheet, header=1)
        else:
            df_raw = pd.read_excel(xls, sheet_name=sheet)
        df_raw.columns = [str(c).strip() for c in df_raw.columns]
        data[sheet] = df_raw
    return data

if uploaded_file is None:
    st.info(
        "👈 Importez votre classeur **`BASE DES MEDECINS RESIDENTS FINALE (1).xlsx`** "
        "dans la barre latérale pour charger automatiquement vos 4 onglets métiers."
    )
    st.stop()

sheets = load_excel_sheets(uploaded_file.getvalue())

df_base = sheets.get("base Globale résidents", pd.DataFrame())
df_sit26 = sheets.get("SITUATION   BASE  2026", pd.DataFrame())
df_mouv = sheets.get("MOUVEMENT", pd.DataFrame())
df_paie = sheets.get("Situation Paiemant Bénévole  24", pd.DataFrame())

# --- INDICATEURS CLÉS (KPI) ---
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Effectif Base Globale", f"{len(df_base):,}".replace(",", " "))
with col2:
    nb_contractuels = df_base["Statut"].astype(str).str.contains("Contrat", case=False, na=False).sum() if not df_base.empty else 0
    st.metric("Contractuels (MS & CHU)", nb_contractuels)
with col3:
    nb_benevoles = df_base["Statut"].astype(str).str.contains("Bénévole", case=False, na=False).sum() if not df_base.empty else 0
    st.metric("Résidents Bénévoles", nb_benevoles)
with col4:
    st.metric("Mouvements / Cessations", len(df_mouv))

st.divider()

# --- ONGLETS MÉTIERS ---
tab_dash, tab_base, tab_sit26, tab_mouv, tab_paie, tab_fiche = st.tabs([
    "📊 Tableau de bord",
    "📋 Base Globale",
    "🗂️ Situation 2026",
    "🔄 Mouvements",
    "💳 Paiement Bénévoles",
    "🪪 Fiche Bilingue FR/AR",
])

# 1. TABLEAU DE BORD
with tab_dash:
    if not df_base.empty:
        c1, c2 = st.columns(2)
        with c1:
            if "Statut" in df_base.columns and "Sexe" in df_base.columns:
                fig_statut = px.histogram(
                    df_base.dropna(subset=["Statut"]),
                    x="Statut",
                    color="Sexe",
                    barmode="group",
                    title="Répartition par Statut juridique et Sexe",
                    color_discrete_sequence=["#0284C7", "#EC4899", "#64748B"],
                )
                fig_statut.update_layout(plot_bgcolor="white", paper_bgcolor="white")
                st.plotly_chart(fig_statut, use_container_width=True)

        with c2:
            if "Spécialité" in df_base.columns:
                top_spec = (
                    df_base["Spécialité"]
                    .dropna()
                    .astype(str)
                    .str.strip()
                    .value_counts()
                    .head(10)
                    .reset_index()
                )
                top_spec.columns = ["Spécialité", "Effectif"]
                fig_spec = px.bar(
                    top_spec,
                    x="Effectif",
                    y="Spécialité",
                    orientation="h",
                    title="Top 10 des Spécialités",
                    color_discrete_sequence=["#0F766E"],
                )
                fig_spec.update_layout(
                    yaxis={"categoryorder": "total ascending"},
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                )
                st.plotly_chart(fig_spec, use_container_width=True)

        if "Hôpital" in df_base.columns:
            hop_counts = df_base["Hôpital"].dropna().value_counts().reset_index()
            hop_counts.columns = ["Hôpital", "Effectif"]
            fig_hop = px.pie(
                hop_counts,
                names="Hôpital",
                values="Effectif",
                hole=0.45,
                title="Répartition par Établissement Hospitalier",
            )
            st.plotly_chart(fig_hop, use_container_width=True)

# 2. BASE GLOBALE
with tab_base:
    if not df_base.empty:
        f1, f2, f3, f4 = st.columns(4)
        search_q = f1.text_input("🔍 Recherche (CIN, Nom, Prénom, الاسم)")
        statuts = ["Tous"] + sorted(df_base["Statut"].dropna().unique().tolist()) if "Statut" in df_base.columns else ["Tous"]
        sel_statut = f2.selectbox("Statut", statuts)
        hopitaux = ["Tous"] + sorted(df_base["Hôpital"].dropna().unique().tolist()) if "Hôpital" in df_base.columns else ["Tous"]
        sel_hop = f3.selectbox("Hôpital", hopitaux)
        specs = ["Toutes"] + sorted(df_base["Spécialité"].dropna().unique().tolist()) if "Spécialité" in df_base.columns else ["Toutes"]
        sel_spec = f4.selectbox("Spécialité", specs)

        filtered = df_base.copy()
        if sel_statut != "Tous":
            filtered = filtered[filtered["Statut"] == sel_statut]
        if sel_hop != "Tous":
            filtered = filtered[filtered["Hôpital"] == sel_hop]
        if sel_spec != "Toutes":
            filtered = filtered[filtered["Spécialité"] == sel_spec]
        if search_q:
            mask = filtered.astype(str).apply(lambda col: col.str.contains(search_q, case=False, na=False)).any(axis=1)
            filtered = filtered[mask]

        st.write(f"**{len(filtered)}** dossier(s) affiché(s)")
        st.dataframe(filtered, use_container_width=True, height=480)

# 3. SITUATION 2026
with tab_sit26:
    if not df_sit26.empty:
        st.subheader("Suivi administratif — Promotion / Situation 2026")
        if "Observation" in df_sit26.columns:
            obs_list = ["Toutes"] + sorted(df_sit26["Observation"].dropna().astype(str).unique().tolist())
            sel_obs = st.selectbox("Filtrer par Observation / Pièce", obs_list)
            df_s26_view = df_sit26 if sel_obs == "Toutes" else df_sit26[df_sit26["Observation"].astype(str) == sel_obs]
        else:
            df_s26_view = df_sit26
        st.dataframe(df_s26_view, use_container_width=True, height=480)

# 4. MOUVEMENTS
with tab_mouv:
    if not df_mouv.empty:
        st.subheader("Historique des Mouvements et Cessations de service")
        if "Situation" in df_mouv.columns:
            motifs = ["Tous"] + sorted(df_mouv["Situation"].dropna().astype(str).unique().tolist())
            sel_motif = st.selectbox("Motif du mouvement", motifs)
            df_mouv_view = df_mouv if sel_motif == "Tous" else df_mouv[df_mouv["Situation"].astype(str) == sel_motif]
        else:
            df_mouv_view = df_mouv
        st.dataframe(df_mouv_view, use_container_width=True, height=480)

# 5. PAIEMENT BÉNÉVOLES
with tab_paie:
    if not df_paie.empty:
        st.subheader("Situation de Paiement — Médecins Résidents Bénévoles")
        if "Paiement" in df_paie.columns:
            etats_paie = ["Tous"] + sorted(df_paie["Paiement"].dropna().astype(str).unique().tolist())
            sel_paie = st.selectbox("État du paiement", etats_paie)
            df_paie_view = df_paie if sel_paie == "Tous" else df_paie[df_paie["Paiement"].astype(str) == sel_paie]
        else:
            df_paie_view = df_paie
        st.dataframe(df_paie_view, use_container_width=True, height=480)

# 6. FICHE INDIVIDUELLE BILINGUE FR / AR
with tab_fiche:
    if not df_base.empty and "CIN" in df_base.columns:
        df_base["Label_Select"] = (
            df_base["CIN"].astype(str)
            + " — "
            + df_base.get("Nom", "").astype(str)
            + " "
            + df_base.get("Prénom", "").astype(str)
        )
        choix = st.selectbox("Sélectionner un médecin résident", df_base["Label_Select"].tolist())
        row = df_base[df_base["Label_Select"] == choix].iloc[0]

        col_fr, col_ar = st.columns(2)
        with col_fr:
            st.markdown("### 🇫🇷 Fiche Administrative (FR)")
            st.markdown(f"""
            - **Nom & Prénom :** {row.get('Nom', '')} {row.get('Prénom', '')}
            - **CIN / Matricule :** `{row.get('CIN', '')}` / `{row.get('matricule', '')}`
            - **Statut :** {row.get('Statut', '')} ({row.get('categorie', '')})
            - **Spécialité :** {row.get('Spécialité', '')}
            - **Service :** {row.get('Service', '')}
            - **Hôpital :** {row.get('Hôpital', '')}
            - **Téléphone :** {row.get('N° Telephone', '')}
            """)

        with col_ar:
            st.markdown("### 🇲🇦 البطاقة الإدارية (AR)")
            st.markdown(
                f"""
                <div class="rtl-box">
                    <p><strong>الاسم والنسب :</strong> {row.get('الاسم و النسب', '')}</p>
                    <p><strong>رقم البطاقة الوطنية :</strong> {row.get('CIN', '')}</p>
                    <p><strong>الوضع القانوني :</strong> {row.get('الوضع القانوني', '')}</p>
                    <p><strong>التخصص :</strong> {row.get('التخصص', '')}</p>
                    <p><strong>المصلحة :</strong> {row.get('المصلحة', '')}</p>
                    <p><strong>المستشفى :</strong> {row.get('مستشفى', '')}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

# --- EXPORT EXCEL ---
st.sidebar.divider()
output = io.BytesIO()
with pd.ExcelWriter(output, engine="openpyxl") as writer:
    for name, df_sheet in sheets.items():
        df_sheet.to_excel(writer, sheet_name=name[:31], index=False)

st.sidebar.download_button(
    label="💾 Télécharger le classeur consolidé (.xlsx)",
    data=output.getvalue(),
    file_name="BASE_MEDECINS_RESIDENTS_CONSOLIDEE.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)