# AFEP-3.0 — Simulateur de résilience du fonds de crédit

Outil de dimensionnement du **plan triennal de reprise** d'AFEP-3.0, la refondation
numérique d'une institution de microfinance participative rurale au Cameroun (le
*Progrès Global et Participé*), qui a fonctionné de 1991 à 2012 avant une mise en
sommeil d'origine **institutionnelle, non économique**.

> La leçon de l'évaluation EVAL-2006 (2006) : *la confiance reposait sur des personnes,
> pas sur des règles.* Ce dépôt encode une de ces règles — l'étanchéité entre épargne
> et crédit — et permet d'en chiffrer les conséquences.

## La question à laquelle il répond

**Combien de capital AFEP-3.0 doit-il apporter pour que l'infrastructure de crédit
tienne complètement même si tous les membres retiraient leur épargne le même jour ?**

La réponse tient dans un principe de conception, pas dans un pari :

- L'**épargne n'est jamais prêtée**. Elle est ségréguée, 100 % liquide, et provient des
  revenus des projets. Un retrait total est donc **survivable par construction**.
- Le **crédit** est porté par le capital propre d'AFEP-3.0.
- Pendant **3 ans**, AFEP-3.0 **endosse tout le risque** de non-remboursement.
- Le **fonds rotatif** : le remboursement d'un prêt finance le suivant ; plusieurs
  projets démarrent en parallèle pour lisser les remboursements hebdomadaires.

## Contenu

```
.
├── index.html              Simulateur interactif (GitHub Pages, sans dépendance)
├── simulation/
│   ├── model.py            Modèle déterministe — SOURCE DE VÉRITÉ
│   └── scenarios.py        Scénarios A/B/C + enveloppe triennale (CLI)
├── docs/
│   ├── methodology.md      Comment le modèle fonctionne, ses hypothèses, ses limites
│   └── evaluation-to-rules.md  Constats EVAL-2006 → 12 règles → traduction technique
├── tests/test_model.py     Tests de non-régression
├── CLAUDE.md               Guide pour faire évoluer le projet avec Claude Code
├── requirements.txt        (aucune dépendance obligatoire ; numpy optionnel)
└── LICENSE                 MIT
```

## Démarrage

### Le simulateur (aucune installation)

Ouvre `index.html` dans un navigateur, ou publie le dépôt via **GitHub Pages**
(Settings → Pages → Branch: `main`, dossier `/root`). L'URL publique servira
directement le simulateur.

### Le modèle en ligne de commande

```bash
python3 simulation/model.py        # cas de base
python3 -m simulation.scenarios     # les trois scénarios + enveloppe triennale
python3 -m simulation.scenarios --json > out.json
```

Aucune dépendance n'est requise pour le modèle (Python 3.9+). `numpy` n'est utilisé
que si tu ajoutes des variantes stochastiques.

## Comment lire les résultats

| Indicateur | Sens |
|---|---|
| **Fonds rotatif (cœur)** | Encours de crédit au pic — le capital de travail réellement immobilisé grâce au roulement. |
| **Provision de défaut** | Pertes cumulées sur 3 ans à pré-capitaliser, puisqu'AFEP endosse le risque. |
| **Backing épargne** | Montant à garder 100 % liquide pour honorer un retrait total instantané. |
| **Couverture marge/pertes** | Intérêts encaissés ÷ pertes. `< 1` = la marge ne suffit pas, top-up requis. |
| **Enveloppe crédit** | Somme des postes financiers ci-dessus + coussin de croissance. |

⚠️ L'enveloppe **crédit** ne comprend pas les **opérations** (plateforme, formation,
recensement Phase 0, structure juridique de la coopérative, terrain), qui dominent le
budget réel et doivent être chiffrées séparément (voir `scenarios.py`).

## Statut

Prototype de calibrage. Les hypothèses (taille de prêt, taux de défaut, épargne hebdo)
sont des ordres de grandeur inspirés de l'évaluation EVAL-2006 et du dossier AFEP-3.0 ;
le **calibrage réel viendra de la Phase 0** (recensement des anciens groupes).

## Licence

MIT — publié comme bien public, conformément à l'esprit du projet AFEP-3.0.
