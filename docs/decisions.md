# Journal des décisions

Chaque choix qui change le périmètre, les données ou la méthode est noté ici avec sa date et sa justification (cahier des charges, §11). La date est celle où le choix a été écrit dans le dépôt.

Pour ajouter une décision : une nouvelle entrée, avec le numéro suivant. Une décision annulée n'est pas effacée : on ajoute une entrée qui la remplace.

## Périmètre

### D1. Étudier le département des Hauts-de-Seine (92)

- **Date** : 14/12/2026
- **Décision** : l'analyse porte sur les 36 communes du 92.
- **Justification** : le sujet A.1 conseille un seul département. Les prix y varient fortement d'une commune à l'autre, ce qui permet de répondre à la question « où acheter ? ».

### D2. Retenir cinq années complètes, de juillet à juin

- **Date** : 14/12/2026
- **Décision** : ventes du 1er juillet 2021 au 30 juin 2026.
- **Justification** : le sujet demande cinq années complètes. Découper de juillet à juin donne cinq périodes de même durée, comparables entre elles.

### D3. Fixer le budget d'un jeune actif à 200 000 €

- **Date** : 14/12/2026
- **Décision** : budget de référence de 200 000 €, hors frais de notaire.
- **Justification** : « abordable » doit être traduit en un montant mesurable. DVF donne des prix hors frais de notaire, le budget est donc exprimé de la même façon. Ce montant est une hypothèse de l'équipe, pas une donnée du commanditaire.

### D4. Ajouter Paris comme point de comparaison

- **Date** : 14/12/2026
- **Statut** : en attente de la validation du commanditaire (issue #4)
- **Décision** : comparer les prix du 92 à ceux de Paris (question 4), avec les mêmes dates et le même nettoyage, arrondissements regroupés.
- **Justification** : le prix parisien aide les élus à situer leur territoire. C'est une extension de périmètre, soumise à un accord écrit (cahier des charges, §3).

## Données

### D5. Compter une vente par mutation

- **Date** : 14/12/2026
- **Décision** : regrouper les lignes par `id_mutation` avant tout calcul de prix au m².
- **Justification** : une vente occupe souvent plusieurs lignes (logement, cave, parking) et le prix total est répété sur chacune. Un calcul ligne à ligne serait faux.

### D6. Exclure les logements neufs (VEFA)

- **Date** : 14/12/2026
- **Décision** : retirer les ventes en l'état futur d'achèvement.
- **Justification** : le prix du neuf n'est pas comparable à celui de l'ancien.
- **Effet** : 18 650 mutations retirées sur 137 283 dans le 92.

### D7. Garder les ventes d'un seul logement

- **Date** : 22/12/2026
- **Décision** : garder les ventes qui contiennent exactement une maison ou un appartement, sans local commercial.
- **Justification** : avec plusieurs biens pour un seul prix, on ne peut pas attribuer un prix au m² à chacun.
- **Effet** : 4 105 ventes de plusieurs logements et 965 ventes avec local commercial retirées dans le 92.

### D8. Retirer les prix au m² aberrants par l'écart interquartile

- **Date** : 14/12/2026
- **Décision** : retirer les prix au m² situés à plus de 1,5 fois l'écart interquartile sous le premier quartile ou au-dessus du troisième, séparément pour les appartements et les maisons.
- **Justification** : la règle est connue, reproductible et citée dans le cahier des charges. Le calcul par type évite de juger une maison sur les prix des appartements.
- **Effet** : 3 128 ventes retirées dans le 92. Bornes : 1 134 à 12 494 €/m² pour les appartements, 824 à 15 115 €/m² pour les maisons.
- **Limite** : quelques ventes de luxe réelles peuvent être retirées.

## Méthode

### D9. Utiliser la médiane plutôt que la moyenne

- **Date** : 14/12/2026
- **Décision** : les prix sont résumés par leur médiane.
- **Justification** : quelques ventes très chères tirent la moyenne vers le haut. La médiane décrit mieux la vente ordinaire.

### D10. Ne rien publier sous 20 ventes

- **Date** : 14/12/2026
- **Décision** : aucun indicateur pour une commune qui compte moins de 20 ventes sur la sélection.
- **Justification** : une médiane calculée sur très peu de ventes est instable et peut tromper le lecteur. Le seuil de 20 est un choix de l'équipe.

### D11. Définir les petits logements

- **Date** : 14/12/2026
- **Décision** : T1 = 0 ou 1 pièce principale ; petite surface = moins de 40 m².
- **Justification** : DVF code certains studios avec 0 pièce principale. Le seuil de 40 m² est un choix de l'équipe.

## Questions au commanditaire

| N° | Question | Envoyée le | Réponse | Reçue le |
| --- | --- | --- | --- | --- |
| Q1 | Peut-on ajouter Paris comme point de comparaison des prix du 92 ? (issue #4, décision D4) | À compléter | En attente | |
