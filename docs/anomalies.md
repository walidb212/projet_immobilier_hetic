# Journal des anomalies

Anomalies repérées dans les données DVF des Hauts-de-Seine, avec leur traitement (cahier des charges, §8).

**Données** : fichiers 2021 à 2025, téléchargés le 28/12/2026, soit 346 248 lignes et 139 098 mutations. Une mutation est une vente, identifiée par `id_mutation`. Les traitements sont dans `src/clean.py` (#10) et `src/outliers.py` (#11).

## Doublons

### ANO-01. Prix total répété sur plusieurs lignes

- **Colonne** : `id_mutation`, `valeur_fonciere`
- **Description** : une vente occupe une ligne par bien (logement, cave, parking) et le prix total est répété sur chacune.
- **Ampleur** : 81 773 ventes sur 118 302 (69 %) occupent plusieurs lignes.
- **Cause** : structure du fichier DVF, qui décrit des biens et non des ventes.
- **Traitement** : regroupement par `id_mutation`, seule la ligne du logement est gardée.
- **Impact** : sans regroupement, les ventes seraient comptées plusieurs fois et les prix au m² faussés.

### ANO-02. Maisons répétées par nature de terrain

- **Colonne** : `type_local`
- **Description** : une même maison apparaît sur plusieurs lignes, une par nature de terrain (sol, jardin, terrain d'agrément).
- **Ampleur** : 545 lignes répétées.
- **Cause** : le terrain d'une parcelle est découpé par nature de culture.
- **Traitement** : lignes identiques d'une maison dédoublonnées avant de compter les logements.
- **Impact** : sans ce traitement, environ 400 ventes de maison seraient prises pour des ventes de plusieurs logements et retirées à tort.
- **Limite** : les appartements identiques ne sont pas dédoublonnés. Sans numéro de lot, ce sont surtout des logements distincts d'un immeuble vendu en bloc.

## Manquants et manquants déguisés

### ANO-03. Prix manquant

- **Colonne** : `valeur_fonciere`
- **Description** : le prix de la vente est vide.
- **Ampleur** : 1 336 lignes, soit 221 mutations.
- **Cause** : non précisée par la source.
- **Traitement** : ventes retirées. Après les autres filtres, il en restait 32.
- **Impact** : négligeable sur les médianes.

### ANO-04. Prix symboliques

- **Colonne** : `valeur_fonciere`
- **Description** : des logements sont vendus à un prix sans rapport avec le marché, par exemple 1 €.
- **Ampleur** : 153 ventes à 1 000 € ou moins, dont 35 à 1 €.
- **Cause** : probable cession symbolique ou erreur de saisie, non vérifiable dans DVF.
- **Traitement** : retirées par la règle de l'écart interquartile (ANO-08).
- **Impact** : faible sur la médiane, fort sur une moyenne ou un minimum.

### ANO-05. Logements à 0 pièce

- **Colonne** : `nombre_pieces_principales`
- **Description** : la valeur 0 est renseignée pour des logements.
- **Ampleur** : 51 ventes sur 92 954.
- **Cause** : probablement des studios codés 0, ou une valeur non renseignée.
- **Traitement** : ventes gardées et classées en T1 (décision D11).
- **Impact** : négligeable.

### ANO-06. Coordonnées manquantes

- **Colonne** : `longitude`, `latitude`
- **Description** : la vente n'est pas géolocalisée.
- **Ampleur** : 494 ventes sur 92 954 (0,5 %).
- **Cause** : probablement une parcelle non retrouvée lors du géocodage.
- **Traitement** : ventes gardées, `code_commune` étant toujours renseigné.
- **Impact** : aucun sur les prix. La position d'une commune est une médiane, calculée sans ces ventes.

## Types incohérents

### ANO-07. Codes lus comme des nombres

- **Colonne** : `code_postal`, `code_commune`, `code_departement`, `id_parcelle`, numéros de lot
- **Description** : ces identifiants sont composés de chiffres et peuvent être lus comme des nombres. Par ailleurs, `code_postal` est vide sur 7 770 lignes, presque toutes des terrains.
- **Ampleur** : toutes les lignes.
- **Cause** : le format CSV ne porte pas le type des colonnes.
- **Traitement** : lecture forcée en texte dans `src/download.py`, dates converties. Les jointures utilisent `code_commune`, jamais vide, et non `code_postal`.
- **Impact** : évite des jointures ratées avec les données Insee.

## Valeurs aberrantes

### ANO-08. Prix au m² extrêmes

- **Colonne** : `prix_m2` (calculée)
- **Description** : le prix au m² va de moins de 1 € à 415 000 €. Certaines surfaces sont aussi douteuses : 52 logements font moins de 9 m².
- **Ampleur** : 3 177 ventes sur 92 954 (3,4 %), dont 2 672 appartements et 505 maisons.
- **Cause** : prix symboliques, erreurs de surface ou de prix, quelques biens de luxe.
- **Traitement** : règle 1,5 × l'écart interquartile par type de bien (décision D8). Bornes : 1 130 à 12 609 €/m² pour les appartements, 788 à 15 372 €/m² pour les maisons.
- **Impact** : 89 777 ventes gardées. De vraies ventes de luxe peuvent être retirées.

### ANO-09. Un seul prix pour plusieurs biens

- **Colonne** : `type_local`, `valeur_fonciere`
- **Description** : une vente réunit plusieurs logements, ou un logement et un local commercial, pour un prix global.
- **Ampleur** : 3 810 ventes de plusieurs logements et 995 ventes avec local commercial.
- **Cause** : immeubles vendus en bloc, ventes groupées.
- **Traitement** : ventes retirées (décision D7). Les biens sont comptés sur la vente entière avant de filtrer.
- **Impact** : évite d'attribuer tout le prix à un seul logement. Le prix des caves et parkings reste inclus dans celui du logement.

## Ruptures de série

### ANO-10. Baisse du nombre de ventes en 2023 et 2024

- **Colonne** : `date_mutation`
- **Description** : le nombre de ventes gardées passe de 21 684 en 2022 à 16 590 en 2023 et 14 848 en 2024, puis remonte à 18 187 en 2025.
- **Ampleur** : −32 % entre 2022 et 2024.
- **Cause** : non établie par DVF. La baisse existe dès les données brutes, elle ne vient pas du nettoyage.
- **Traitement** : aucun, toutes les années sont gardées.
- **Impact** : comparer des médianes plutôt que des totaux, et rappeler l'effectif de chaque période.

## Couverture

### ANO-11. Période disponible différente de la période annoncée

- **Colonne** : `date_mutation`
- **Description** : la décision D2 retient juillet 2021 à juin 2026, mais les fichiers téléchargés s'arrêtent au 31 décembre 2025.
- **Ampleur** : 6 mois manquants sur 60.
- **Cause** : rythme de publication de la source.
- **Traitement** : à trancher par l'équipe. Les chiffres de ce journal portent sur 2021 à 2025.
- **Impact** : la période du README, des questions et des décisions doit être alignée sur celle des données.

### ANO-12. Logements neufs vendus sur plan

- **Colonne** : `nature_mutation`
- **Description** : les ventes en l'état futur d'achèvement (VEFA) sont mêlées aux ventes de l'ancien.
- **Ampleur** : 20 027 mutations sur 139 098 (14 %).
- **Cause** : DVF recense toutes les mutations à titre onéreux.
- **Traitement** : retirées (décision D6).
- **Impact** : les résultats portent sur le marché de l'ancien seulement.

### ANO-13. Effectifs très inégaux entre communes

- **Colonne** : `code_commune`
- **Description** : les 36 communes sont présentes, mais Marnes-la-Coquette ne compte que 64 ventes sur 5 ans, contre au moins 507 pour les autres.
- **Ampleur** : 1 commune.
- **Cause** : petite commune.
- **Traitement** : aucun indicateur sous 20 ventes sur la sélection (décision D10).
- **Impact** : son prix médian peut disparaître dès que l'on filtre par année ou par type de bien.
