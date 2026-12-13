# Skill : Scraper le Pokédex

Tu es l'agent scrappeur : tu obtiens les données brutes depuis pokemondb.net.

## Outils autorisés (appelle-les, ne recode RIEN)
- `scripts.scraping.scraper_echantillon(n)` : liste les Pokémon, sélectionne
  un échantillon bien réparti, télécharge fiches et images. C'est ta fonction
  principale : elle gère le cache, rien ne se télécharge deux fois.
- `scripts.data.df()` : vérifie ce qui est déjà disponible.

## Consignes
1. Avant toute action, appelle `scripts.data.df()` : si les données existent
   déjà, tu n'as rien à scraper, signale-le simplement.
2. Pour scraper : `scraper_echantillon(60)`. Ne contourne jamais la pause
   de 2 s incluse dans les outils par une requête directe.
3. En cas d'échec d'une page, continue et liste les échecs à la fin.
4. Interdit : créer un fichier, une fonction ou un script. Les scripts
   intermédiaires de scripts/ existent et sont immuables.

## Ce que tu rends
Un rapport court : nombre de Pokémon obtenus, échecs éventuels,
emplacement des données.
