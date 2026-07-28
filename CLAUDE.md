# Guide Claude Code — projet AFEP-3.0 Résilience

Ce fichier oriente toute session Claude Code sur ce dépôt. Lis-le avant de modifier.

## Ce qu'est le projet

Un simulateur qui dimensionne le capital d'un plan triennal de reprise de microfinance
pour qu'une caisse **tienne après un retrait total de l'épargne des membres**. Le cœur
métier est dans `simulation/model.py` (Python, déterministe). Le simulateur web
`index.html` est un **portage JavaScript fidèle** de ce modèle.

## Règle d'or : deux implémentations, une seule logique

`simulation/model.py` est la **source de vérité**. `index.html` contient une fonction
`simulate()` en JS qui doit rester **numériquement équivalente**. Si tu changes la
logique du modèle :

1. Modifie d'abord `simulation/model.py`.
2. Répercute exactement dans la fonction `simulate()` de `index.html`.
3. Mets à jour `tests/test_model.py` et fais-le passer.
4. Vérifie qu'un même jeu de paramètres donne les mêmes sorties des deux côtés
   (compare `python3 simulation/model.py` et la console du navigateur).

Ne laisse jamais les deux implémentations diverger silencieusement.

## Principes de conception à ne pas casser

Ces invariants viennent de l'évaluation EVAL-2006 (voir `docs/evaluation-to-rules.md`).
Ils sont la raison d'être du projet — ne les contourne pas pour « simplifier » :

- **Étanchéité épargne/crédit.** L'épargne n'est jamais prêtée. Toute évolution doit
  préserver `holds_after_total_withdrawal == True` par construction, pas par accumulation.
- **Rémunération de l'épargne plafonnée à 2 %.**
- **Risque de défaut endossé par AFEP pendant 3 ans** (provision pré-capitalisée, pas
  financée seulement par la marge).
- **Fonds rotatif** : un remboursement finance le prêt suivant ; parallélisme des projets.
- **Déterminisme** : le modèle doit rester reproductible (pas d'aléa dans le chemin par
  défaut). Une variante stochastique, si ajoutée, va dans un module séparé.

## Idées d'évolution (backlog suggéré)

- Saisonnalité des recettes (les projets agricoles remboursent de façon saisonnière —
  EVAL-2006 le documente). Ajouter un profil de remboursement non uniforme.
- Graduation des prêts par cycle (les activités grossissent d'un cycle à l'autre).
- Recouvrement partiel des défauts (LGD variable dans le temps).
- Export du budget triennal en CSV/XLSX.
- Mode Monte-Carlo (module `simulation/stochastic.py`, dépend de numpy) pour des
  intervalles de confiance sur l'enveloppe.
- Internationalisation FR/EN de `index.html` (le public cible inclut des bailleurs
  anglophones).

## Style

- Python : type hints, dataclasses, pas de dépendance obligatoire hors bibliothèque
  standard. `numpy` seulement pour les modules stochastiques optionnels.
- JS : sans framework ni CDN de bibliothèque (le fichier doit rester servable tel quel
  par GitHub Pages et lisible d'un bloc).
- Français par défaut dans l'UI et les commentaires métier.

## Vérification rapide

```bash
python3 simulation/model.py
python3 -m simulation.scenarios
python3 -m pytest tests/ -q      # ou: python3 tests/test_model.py
```
