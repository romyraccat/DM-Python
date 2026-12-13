"""La Fusiondex : fusionner des Pokémon depuis pokemondb.net.

Interface Streamlit : l'utilisateur choisit deux Pokémon comme dans un
jeu vidéo, l'application les fusionne (image + fiche, calculés par les
scripts de scripts/), l'agent rédacteur invente leur nom et leur
description, et le résultat peut être sauvegardé en CSV.
"""

from dotenv import load_dotenv

load_dotenv()  # lit le .env et remplit l'environnement (MISTRAL_API_KEY)

import os

import streamlit as st

from scripts import data
from scripts.fusion import fusionner
from scripts.couleurs import image_palette


# ---------------------------------------------------------------- réglages

st.set_page_config(page_title="Fusiondex", page_icon="⚡", layout="centered")
st.markdown(
    "<h1 style='text-align:center'>⚡ Fusiondex ⚡</h1>"
    "<p style='text-align:center; color:gray'>"
    "Fusionne deux Pokémon : la silhouette de l'un, les couleurs de l'autre.</p>",
    unsafe_allow_html=True,
)


@st.cache_data
def charger():
    """Le DataFrame, chargé une fois par session Streamlit."""
    return data.df()


@st.cache_data
def fusion_image(nom_a, nom_b, methode):
    """La fusion de deux Pokémon, mise en cache par Streamlit."""
    a = data.pokemon(nom_a)
    b = data.pokemon(nom_b)
    return fusionner(a, b, methode=methode)


# ---------------------------------------------------------------- choix

df = charger()
noms = data.noms()

col1, _, col2 = st.columns([2, 1, 2])
with col1:
    nom_a = st.selectbox("Premier Pokémon (silhouette)", noms, index=0)
with col2:
    nom_b = st.selectbox("Second Pokémon (couleurs)", noms, index=1)

methode = st.radio(
    "Traitement visuel",
    ["palette", "blend"],
    format_func=lambda m: "Échange de palettes" if m == "palette" else "Superposition 50/50",
    horizontal=True,
    help="Palette : le corps du premier prend les couleurs du second. "
         "Blend : les deux illustrations sont superposées.",
)

fusionner_bouton = st.button("⚡ Fusionner !", use_container_width=True, type="primary")


# ---------------------------------------------------------------- résultat

if fusionner_bouton:
    if nom_a == nom_b:
        st.warning("Choisis deux Pokémon différents pour une vraie fusion !")
    else:
        fiche = fusion_image(nom_a, nom_b, methode)

        # l'identité : le seul rôle du LLM dans toute l'application
        nom, description = nom_a, ""
        if os.environ.get("MISTRAL_API_KEY"):
            try:
                from agents.agent import agent
                contexte = (f"Parents : {nom_a} et {nom_b} ; "
                            f"types : {'/'.join(fiche['types'])} ; "
                            f"{fiche['poids_kg']} kg ; {fiche['taille_m']} m")
                identite = agent("rédacteur",
                                 "Propose un nom et une description pour ce Pokémon fusionné.",
                                 contexte=contexte)
                nom, description = identite.split("\n", 1)
                nom, description = nom.strip(), description.strip()
            except Exception as erreur:
                st.info(f"Agent rédacteur indisponible ({erreur}) : nom par défaut.")
        else:
            st.info("Sans MISTRAL_API_KEY, le rédacteur ne tourne pas : nom par défaut.")

        # la mise en page : les deux parents en retrait, la fusion au centre
        st.divider()
        colA, colF, colB = st.columns([1, 2, 1])
        with colA:
            st.image(data.pokemon(nom_a)["image"], caption=nom_a)
        with colF:
            st.image(fiche["image"], caption=f"**{nom}**", use_container_width=True)
        with colB:
            st.image(data.pokemon(nom_b)["image"], caption=nom_b)
        if description:
            st.markdown(f"*{description}*")

        # la fiche
        c1, c2, c3 = st.columns(3)
        c1.metric("Types", " / ".join(fiche["types"]))
        c2.metric("Taille", f"{fiche['taille_m']} m")
        c3.metric("Poids", f"{fiche['poids_kg']} kg")

        # la sauvegarde : format contraint, pas de fichier fantaisiste
        st.download_button(
            "Sauvegarder la fiche en CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="fusiondex_export.csv",
            mime="text/csv",
            use_container_width=True,
        )

        # les palettes des deux parents, l'esprit du DM à l'honneur
        st.caption("Palettes des parents :")
        p1, _, p2 = st.columns([2, 1, 2])
        p1.image(image_palette(data.pokemon(nom_a)["couleurs"]),
                 caption=f"Couleurs de {nom_a}")
        p2.image(image_palette(data.pokemon(nom_b)["couleurs"]),
                 caption=f"Couleurs de {nom_b}")
