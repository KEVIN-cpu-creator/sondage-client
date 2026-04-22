import streamlit as st
import pandas as pd
from datetime import datetime
import os
import plotly.express as px

# --- Configuration de la page ---
st.set_page_config(page_title="Sondage Satisfaction Client", layout="wide")
st.title("📊 Sondage de Satisfaction Client")

# --- Chargement / initialisation de la base de données CSV ---
DATA_FILE = "data/reponses.csv"

if not os.path.exists(DATA_FILE):
    os.makedirs("data", exist_ok=True)
    df_empty = pd.DataFrame(columns=[
        "timestamp", "note", "recommandation", "categorie_probleme", "commentaire"
    ])
    df_empty.to_csv(DATA_FILE, index=False)

# --- Ajout de données d'exemple si le fichier est vide ---
df_test = pd.read_csv(DATA_FILE)
if len(df_test) == 0:
    exemples = pd.DataFrame([
        ["2025-01-01 10:00:00", 5, "Oui", "Aucun problème", "Excellent service !"],
        ["2025-01-02 14:30:00", 2, "Non", "Livraison", "Colis endommagé"],
        ["2025-01-03 09:15:00", 4, "Oui", "Aucun problème", "Très bon rapport qualité prix"],
        ["2025-01-04 16:45:00", 3, "Non", "Service client", "Délai de réponse trop long"],
        ["2025-01-05 11:20:00", 5, "Oui", "Aucun problème", "Je recommande vivement !"],
    ], columns=df_test.columns)
    exemples.to_csv(DATA_FILE, index=False)

# --- Fonction pour sauvegarder une réponse ---
def sauvegarder_reponse(note, recommandation, categorie, commentaire):
    nouvelle_ligne = pd.DataFrame([{
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "note": note,
        "recommandation": recommandation,
        "categorie_probleme": categorie,
        "commentaire": commentaire
    }])
    df_existant = pd.read_csv(DATA_FILE)
    df_actualise = pd.concat([df_existant, nouvelle_ligne], ignore_index=True)
    df_actualise.to_csv(DATA_FILE, index=False)

# --- PARTIE 1 : FORMULAIRE DE SAISIE ---
with st.form("sondage_form"):
    st.subheader("📝 Donnez votre avis")
    
    note = st.slider("Note globale (1 = insatisfait, 5 = très satisfait)", 1, 5, 3)
    recommandation = st.radio("Recommanderiez-vous notre service ?", ["Oui", "Non"])
    categorie = st.selectbox(
        "Catégorie du problème (si applicable)",
        ["Aucun problème", "Livraison", "Qualité produit", "Service client", "Prix", "Autre"]
    )
    commentaire = st.text_area("Votre commentaire (optionnel)")
    
    soumis = st.form_submit_button("Envoyer mon avis")
    
    if soumis:
        sauvegarder_reponse(note, recommandation, categorie, commentaire)
        st.success("✅ Merci pour votre participation !")
        st.balloons()

# --- PARTIE 2 : ANALYSE DESCRIPTIVE (accessible à tous) ---
st.markdown("---")
st.header("📈 Analyse descriptive des avis")

df = pd.read_csv(DATA_FILE)

if len(df) == 0:
    st.info("Aucune réponse pour le moment. Soyez le premier à donner votre avis !")
else:
    col1, col2, col3 = st.columns(3)
    
    with col1:
        note_moyenne = df["note"].mean()
        st.metric("⭐ Note moyenne", f"{note_moyenne:.2f} / 5")
    
    with col2:
        nb_reponses = len(df)
        st.metric("📝 Nombre de réponses", nb_reponses)
    
    with col3:
        taux_reco = (df["recommandation"] == "Oui").mean() * 100
        st.metric("👍 Taux de recommandation", f"{taux_reco:.1f}%")
    
    # Histogramme des notes
    st.subheader("Distribution des notes")
    fig_notes = px.histogram(df, x="note", nbins=5, title="Répartition des notes")
    st.plotly_chart(fig_notes, use_container_width=True)
    
    # Répartition des catégories de problème
    st.subheader("Catégories de problèmes rencontrés")
    fig_cat = px.bar(df["categorie_probleme"].value_counts().reset_index(),
                     x="categorie_probleme", y="count", title="Fréquence des catégories")
    st.plotly_chart(fig_cat, use_container_width=True)
    
    # Derniers commentaires
    st.subheader("💬 Derniers commentaires")
    commentaires_recents = df[df["commentaire"].str.strip() != ""][["timestamp", "commentaire"]].tail(5)
    if len(commentaires_recents) > 0:
        for _, row in commentaires_recents.iterrows():
            st.write(f"📌 **{row['timestamp']}** : {row['commentaire']}")
    else:
        st.write("Aucun commentaire pour l'instant.")
    
    # Bouton d'export
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("📥 Télécharger les données (CSV)", csv, "sondage_reponses.csv", "text/csv")



