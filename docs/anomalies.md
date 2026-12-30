# Journal des anomalies

Anomalies repérées dans les données DVF des Hauts-de-Seine, avec leur traitement (cahier des charges, §8).

**Données** : ventes de juillet 2021 à juin 2026, téléchargées le 30/12/2026, soit 339 857 lignes et 137 283 mutations. Une mutation est une vente, identifiée par `id_mutation`. Les traitements sont dans `src/clean.py` (#10) et `src/outliers.py` (#11).

## Doublons

### ANO-01. Prix total répété sur plusieurs lignes

- **Colonne** : `id_mutation`, `valeur_fonciere`
- **Description** : une vente occupe une ligne par bien (logement, cave, parking) et le prix total est répété sur chacune.
- **Ampleur** : 80 896 ventes sur 117 865 (69 %) occupent plusieurs lignes.
- **Cause** : structure du fichier DVF, qui décrit des biens et non des ventes.
- **Traitement** : regroupement par `id_mutation`, seule la ligne du logement est gardée.
- **Impact** : sans regroupement, les ventes seraient comptées plusieurs fois et les prix au m² faussés.

### ANO-02. Maisons répétées par nature de terrain

- **Colonne** : `type_local`
- **Description** : une même maison apparaît sur plusieurs lignes, une par nature de terrain (sol, jardin, terrain d'agrément).
- **Ampleur** : 507 lignes répétées sur 339 857 (0,1 %).
- **Cause** : le terrain d'une parcelle est découpé par nature de culture.
- **Traitement** : lignes identiques d'une maison dédoublonnées avant de compter les logements.
- **Impact** : sans ce traitement, environ 370 ventes de maison seraient prises pour des ventes de plusieurs logements et retirées à tort.
- **Limite** : les appartements identiques ne sont pas dédoublonnés. Sans numéro de lot, ce sont surtout des logements distincts d'un immeuble vendu en bloc.

## Manquants et manquants déguisés

### ANO-03. Prix manquant

- **Colonne** : `valeur_fonciere`
- **Description** : le prix de la vente est vide.
- **Ampleur** : 1 193 lignes sur 339 857 (0,4 %), une par mutation.
- **Cause** : non précisée par la source.
- **Traitement** : ventes retirées. Après les autres filtres, il en restait 134.
- **Impact** : négligeable sur les médianes.

### ANO-04. Prix symboliques

- **Colonne** : `valeur_fonciere`
- **Description** : des logements sont vendus à un prix sans rapport avec le marché, par exemple 1 €.
- **Ampleur** : 153 ventes sur 91 621 (0,2 %) à 1 000 € ou moins, dont 31 à 1 €.
- **Cause** : probable cession symbolique ou erreur de saisie, non vérifiable dans DVF.
- **Traitement** : retirées par la règle de l'écart interquartile (ANO-08).
- **Impact** : faible sur la médiane, fort sur une moyenne ou un minimum.

### ANO-05. Logements à 0 pièce

- **Colonne** : `nombre_pieces_principales`
- **Description** : la valeur 0 est renseignée pour des logements.
- **Ampleur** : 50 ventes sur 91 621 (0,1 %).
- **Cause** : probablement des studios codés 0, ou une valeur non renseignée.
- **Traitement** : ventes gardées et classées en T1 (décision D11).
- **Impact** : négligeable.

### ANO-06. Coordonnées manquantes

- **Colonne** : `longitude`, `latitude`
- **Description** : la vente n'est pas géolocalisée.
- **Ampleur** : 134 ventes sur 91 621 (0,1 %).
- **Cause** : probablement une parcelle non retrouvée lors du géocodage.
- **Traitement** : ventes gardées, `code_commune` étant toujours renseigné.
- **Impact** : aucun sur les prix. La position d'une commune est une médiane, calculée sans ces ventes.

## Types incohérents

### ANO-07. Codes lus comme des nombres

- **Colonne** : `code_postal`, `code_commune`, `code_departement`, `id_parcelle`, numéros de lot
- **Description** : ces identifiants sont composés de chiffres et peuvent être lus comme des nombres. Par ailleurs, `code_postal` est vide sur 6 802 lignes, presque toutes des terrains.
- **Ampleur** : toutes les lignes.
- **Cause** : le format CSV ne porte pas le type des colonnes.
- **Traitement** : lecture forcée en texte dans `src/download.py`, dates converties. Les jointures utilisent `code_commune`, jamais vide, et non `code_postal`.
- **Impact** : évite des jointures ratées avec les données Insee.

### ANO-14. Noms de commune écrits de plusieurs façons

- **Colonne** : `nom_commune`
- **Description** : une même commune peut porter deux noms, avec ou sans tirets (« Bois Colombes », « Bois-Colombes »). Des accents manquent (« Asnieres-sur-Seine »). Une vente porte le code d'Antony (92002) et le nom de Châtenay-Malabry.
- **Ampleur** : 50 noms pour 36 codes dans les données brutes. Après nettoyage, il reste 36 noms et la vente mal nommée.
- **Cause** : saisie non uniforme dans la source.
- **Traitement** : identifier une commune par `code_commune`. Corrigé dans `src/classement.py` (PR #50), qui regroupait aussi par nom.
- **Impact** : sans ce traitement, le classement affichait une 37e ligne et Antony perdait une vente sur environ 3 300.

## Valeurs aberrantes

### ANO-08. Prix au m² extrêmes

- **Colonne** : `prix_m2` (calculée)
- **Description** : le prix au m² va de moins de 1 € à 415 000 €. Certaines surfaces sont aussi douteuses : 49 logements font moins de 9 m².
- **Ampleur** : 3 145 ventes sur 91 621 (3,4 %), dont 2 643 appartements et 502 maisons.
- **Cause** : prix symboliques, erreurs de surface ou de prix, quelques biens de luxe.
- **Traitement** : règle 1,5 × l'écart interquartile par type de bien (décision D8). Bornes : 1 134 à 12 494 €/m² pour les appartements, 796 à 15 184 €/m² pour les maisons.
- **Impact** : 88 476 ventes gardées. De vraies ventes de luxe peuvent être retirées.

### ANO-09. Un seul prix pour plusieurs biens

- **Colonne** : `type_local`, `valeur_fonciere`
- **Description** : une vente réunit plusieurs logements, ou un logement et un local commercial, pour un prix global.
- **Ampleur** : sur 96 452 ventes avec logement, 3 718 en comptent plusieurs (3,9 %) et 978 autres ont un local commercial (1,0 %).
- **Cause** : immeubles vendus en bloc, ventes groupées.
- **Traitement** : ventes retirées (décision D7). Les biens sont comptés sur la vente entière avant de filtrer.
- **Impact** : évite d'attribuer tout le prix à un seul logement. Le prix des caves et parkings reste inclus dans celui du logement.

## Ruptures de série

### ANO-10. Baisse du nombre de ventes jusqu'en 2023-2024

- **Colonne** : `date_mutation`
- **Description** : le nombre de ventes gardées, par période de juillet à juin, passe de 22 302 en 2021-2022 à 19 727 en 2022-2023 et 14 712 en 2023-2024, puis remonte à 16 488 et 18 392.
- **Ampleur** : −34 % entre 2021-2022 et 2023-2024.
- **Cause** : non établie par DVF. La baisse existe dès les données brutes, elle ne vient pas du nettoyage.
- **Traitement** : aucun, toutes les périodes sont gardées.
- **Impact** : comparer des médianes plutôt que des totaux, et rappeler l'effectif de chaque période.

## Couverture

### ANO-11. Ancienne livraison des fichiers

- **Colonne** : `date_mutation`
- **Description** : l'adresse `files.data.gouv.fr/geo-dvf/latest`, utilisée au départ, mène à une ancienne livraison qui s'arrête au 31 décembre 2025.
- **Ampleur** : 6 mois manquants sur 60.
- **Cause** : adresse archivée par la source.
- **Traitement** : corrigé dans `src/download.py` (PR #39), qui lit les fichiers récents.
- **Impact** : aucun désormais. Les données couvrent toute la période de la décision D2.

### ANO-12. Logements neufs vendus sur plan

- **Colonne** : `nature_mutation`
- **Description** : les ventes en l'état futur d'achèvement (VEFA) sont mêlées aux ventes de l'ancien.
- **Ampleur** : 18 650 mutations sur 137 283 (14 %).
- **Cause** : DVF recense toutes les mutations à titre onéreux.
- **Traitement** : retirées (décision D6).
- **Impact** : les résultats portent sur le marché de l'ancien seulement.

### ANO-13. Effectifs très inégaux entre communes

- **Colonne** : `code_commune`
- **Description** : les 36 communes sont présentes, mais Marnes-la-Coquette ne compte que 68 ventes sur 5 ans, contre au moins 499 pour les autres.
- **Ampleur** : 1 commune.
- **Cause** : petite commune.
- **Traitement** : aucun indicateur sous 20 ventes sur la sélection (décision D10).
- **Impact** : son prix médian peut disparaître dès que l'on filtre par période ou par type de bien.
