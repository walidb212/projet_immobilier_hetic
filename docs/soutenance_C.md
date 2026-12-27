# Soutenance : partie C (5 minutes)

## 1. Pourquoi ces données (30 s)
- La question de l'agence : le territoire reste-t-il abordable pour les jeunes actifs ?
- Deux sources : les ventes DVF, et la population Insee pour comparer des communes de tailles différentes.

## 2. Ce que j'ai construit (2 min)
- Téléchargement reproductible des ventes du 92, une seule commande.
- Parquet pour que le tableau de bord se lance vite.
- Jointure avec l'Insee sur le code commune, gardé en texte pour ne pas perdre le zéro initial.
- Contrôle : 36 communes sur 36 trouvées, aucune sans correspondance.
- Ventes pour 1 000 habitants, pour ne pas comparer des volumes bruts.

## 3. Ce que montre la carte (1 min 30)
- [À compléter avec les chiffres définitifs, après le nettoyage]
- Une commune sous 20 ventes n'affiche pas de prix.
- Aucune vente individuelle : tout est agrégé à la commune.

## 4. Les limites (1 min)
- Prix hors frais de notaire, neuf exclu, une seule population pour toute la période.
- Analyse descriptive : on ne parle pas de cause.

## Questions probables en revue de code
- Pourquoi `dtype=str` sur le code commune ?
- Pourquoi `nunique()` sur `id_mutation` ?
- Que se passe-t-il pour une commune sans correspondance Insee ?
- Pourquoi la médiane des coordonnées et non les points de vente ?
- Pourquoi 20 ventes comme seuil ? (décision D10)