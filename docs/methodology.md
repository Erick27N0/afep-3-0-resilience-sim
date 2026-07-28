# Méthodologie du modèle

## Vue d'ensemble

Le modèle simule, semaine par semaine sur 156 semaines (3 ans), un **fonds de crédit
rotatif** alimenté par le capital propre d'AFEP-3.0, avec une **caisse d'épargne
strictement séparée**.

## Boucle hebdomadaire

À chaque semaine `w` :

1. **Entrées de membres** selon un calendrier étalé (`entry_schedule`), qui déterminent
   le nombre de groupes (`members_per_group`) et donc le nombre de créneaux de prêt
   simultanés (`slots_per_group`).
2. **Remboursements** : chaque prêt actif rend sa part de principal au fonds de crédit
   et verse sa part d'intérêt à la **réserve** (marge).
3. **Pertes de défaut** : appliquées de façon **déterministe** comme une perte espérée
   étalée sur la durée du prêt — `default_frac × lgd × loan_size / term_weeks` par
   semaine et par prêt actif. Cela évite le bruit d'un tirage aléatoire et rend les
   résultats reproductibles.
4. **Épargne** : chaque membre actif épargne `weekly_saving` FCFA (issus des revenus du
   projet) dans un pool **séparé** ; l'intérêt d'épargne (≤ 2 %) est payé par la réserve.
5. **Décaissements** : de nouveaux prêts sont accordés aux membres en attente, dans la
   limite des créneaux libres.

## Grandeurs produites

- **`working_capital`** — pic de l'encours de principal. C'est le capital de travail que
  le fonds rotatif immobilise réellement. Grâce au roulement, il est **très inférieur**
  au total prêté sur la période.
- **`default_provision`** — pertes cumulées sur 3 ans ; montant qu'AFEP doit être prêt à
  absorber puisqu'il endosse le risque.
- **`peak_savings`** — épargne maximale atteinte ; montant à garder 100 % liquide pour
  honorer un retrait total instantané.
- **`coverage_ratio`** — `interest_income / default_provision`. Au-dessus de 1, la marge
  d'intérêt couvre les pertes et la réserve est auto-soutenable. En dessous, un apport
  (top-up) d'AFEP est nécessaire.
- **`lending_envelope`** — `working_capital + default_provision + peak_savings +
  coussin de croissance`.

## Pourquoi le retrait total est survivable « par construction »

`holds_after_total_withdrawal` est **toujours vrai**, non parce que la réserve serait
assez grosse pour rembourser tout le monde, mais parce que l'épargne n'entre **jamais**
dans le fonds de crédit. La caisse d'épargne est un pool distinct, intégralement
provisionné. Un retrait total vide ce pool vers ses propriétaires sans toucher au crédit.

C'est la différence radicale avec le modèle historique (FAAZ), où l'épargne « chaude »
était mêlée au crédit : un retrait massif y était une panique bancaire classique, parce
que l'argent était « ailleurs », prêté et pas encore revenu.

## Ce que le modèle ne fait pas (limites)

- **Saisonnalité** : les remboursements sont supposés uniformes. Or les projets ruraux
  remboursent de façon saisonnière (EVAL-2006 le documente). Un coussin de trésorerie de
  saison n'est pas modélisé finement — à ajouter.
- **Graduation des prêts** : la taille de prêt est constante sur la période ; en réalité
  les activités grossissent d'un cycle à l'autre.
- **Recouvrement** : `lgd` (perte en cas de défaut) est constant ; pas de recouvrement
  partiel dans le temps.
- **Corrélation crise ↔ défaut** : le modèle traite le taux de défaut comme exogène. En
  réalité, une crise de confiance augmente **simultanément** les retraits et les défauts.
  C'est pourquoi la provision doit être calibrée au **stress**, pas à l'espérance.
- **Opérations** : plateforme, formation, recensement, juridique, terrain ne sont pas
  dans le modèle. Ils dominent le budget et se chiffrent à part.

## Calibrage

Les valeurs par défaut sont des **ordres de grandeur** inspirés de l'évaluation EVAL-2006
(prêt d'embouche ~50 000 FCFA ; « 500 FCFA/mois d'épargne est un effort considérable » ;
défauts chroniques) et du dossier AFEP-3.0. Le calibrage empirique viendra de la
**Phase 0** — recensement des anciens groupes et de la confiance résiduelle.
