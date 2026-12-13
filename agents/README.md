# La structure agentique du Fusiondex

Ce dossier contient les agents du projet : des LLM guidés par des
consignes, appelés autour des scripts métier. Ce document décrit la
structure et justifie l'existence de chaque agent.

## Le principe : un agent = un LLM + un skill

Il n'y a qu'un seul programme ici, `agent.py`. Ce qui différencie les
agents entre eux n'est pas du code mais leur **skill** : un fichier de
consignes Markdown (`skills/skill-*.md`) chargé comme prompt système.
Appeler un agent, c'est donc charger un skill :

    from agents.agent import agent
    agent("rédacteur", "Propose un nom pour ce Pokémon fusionné.", contexte="...")

Le registre des agents (nom métier -> skill) vit dans `AGENTS`, en tête
de `agent.py`. Ajouter un agent = écrire un nouveau skill, sans toucher
au code : c'est la même philosophie que tout le projet, un mécanisme
unique, zéro duplication.

## Qui fait quoi

| Agent | Skill | Pourquoi un LLM ici ? |
|---|---|---|
| Scrappeur | `skill-scraping.md` | Interpréter les échecs de scraping, décider quoi relancer, rendre compte en langage naturel. |
| Analyste | `skill-analyse.md` | Traduire une question libre (« quel type est le plus lourd ? ») en calcul pandas, puis interpréter le résultat. |
| Illustrateur | `skill-illustration.md` | Choisir le traitement visuel d'une fusion (palette ou blend) selon la silhouette des parents : un choix esthétique, pas un calcul. |
| Fusionneur | `skill-fusion.md` | Point d'entrée des demandes de fusion : vérifier les parents, exécuter la méthode choisie, transmettre la fiche. |
| Rédacteur | `skill-redaction.md | Inventer le mot-valisé et la description du Pokémon fusionné : de la création de texte, impossible en script. |

Chaque skill comporte une section « Outils autorisés » (les fonctions
de `scripts/` que l'agent peut appeler) et des interdits explicites :
aucun agent ne crée de fichier, de fonction ou de script. Les
intermédiaires existent déjà (`scripts/`), et c'est le moyen de
garantir que le boulot algorithmique ne repose pas sur le LLM.

## Le LLM ne fait pas le boulot

La répartition est nette :

- **les scripts calculent** : scraping, extraction de couleurs,
  fusion d'images et de fiches, statistiques. Rien de tout cela ne
  passe par une IA ;
- **les agents orchestrent et habillent** : décider, expliquer,
  nommer.

Concrètement, dans l'application (`fusiondex.py`), un seul agent est
appelé dans le flux principal : le **rédacteur**, et uniquement pour
le nom et la description, à partir d'une fiche déjà entièrement
calculée. Sans clé API, l'application fonctionne intégralement ; le
Pokémon fusionné garde simplement le nom du premier parent. Les autres
agents (scrappeur, analyste, illustrateur, fusionneur) servent en
conversation : ils savent appeler les bons outils de `scripts/` pour
répondre à une demande libre.

## Fichiers de ce dossier

    agent.py        le moteur commun : lit le skill, appelle l'API Mistral
    skills/         les consignes, un fichier par agent
    README.md       ce document

La clé API est lue dans la variable d'environnement `MISTRAL_API_KEY`
(fichier `.env` à la racine du projet, jamais versionné).
