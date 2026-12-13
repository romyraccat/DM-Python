import os
from pathlib import Path

from mistralai import Mistral

SKILLS = Path(__file__).parent / "skills"

# le registre des agents : nom métier -> fichier de skill
AGENTS = {
    "scrappeur":    "scraping",
    "analyste":     "analyse",
    "illustrateur": "illustration",
    "fusionneur":   "fusion",
    "rédacteur":    "redaction",
}

_client = None


def client():
    """Le client Mistral, créé une seule fois."""
    global _client
    if _client is None:
        cle = os.environ.get("MISTRAL_API_KEY")
        if not cle:
            raise RuntimeError(
                "MISTRAL_API_KEY absente : définis-la avec "
                "`export MISTRAL_API_KEY=...` avant de lancer l'application."
            )
        _client = Mistral(api_key=cle)
    return _client


def agent(nom_dagent, demande, contexte=""):
    """Appelle un agent par son nom métier : 'illustrateur', 'rédacteur'...

    Son skill est chargé comme prompt système, la demande et le contexte
    comme message utilisateur. Renvoie la réponse texte de l'agent.
    """
    if nom_dagent not in AGENTS:
        connus = ", ".join(AGENTS)
        raise ValueError(f"Agent inconnu : {nom_dagent!r} (agents : {connus})")

    skill = (SKILLS / f"skill-{AGENTS[nom_dagent]}.md").read_text(encoding="utf-8")
    message = f"{contexte}\n\n{demande}" if contexte else demande

    reponse = client().chat.complete(
        model="mistral-small-latest",
        messages=[
            {"role": "system", "content": skill},
            {"role": "user", "content": message},
        ],
    )
    return reponse.choices[0].message.content
