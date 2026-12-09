# SAE – Preuve à divulgation nulle de connaissance pour le Sudoku

Alice (Prover) prouve à Bob (Verifier) qu'elle connaît la solution d'une grille
de Sudoku **sans la révéler**, à l'aide d'engagements de Pedersen, de preuves de
Schnorr et de preuves OR.

## Lancer

```bash
python main.py              # paramètres 512 bits pré-calculés
python main.py --bits 256   # génère de nouveaux paramètres 
python -m pytest            # 48 tests
```

## Organisation

| Dossier / fichier | Rôle |
|---|---|
| `crypto/parameters.py` | Paramètres (p, q, g, h) : p = 2q+1 premier sûr, h dérivé d'un hachage |
| `crypto/pedersen.py` | Engagements C = g^m h^r |
| `crypto/schnorr.py` | Preuve de Schnorr (indices publics de la grille) |
| `crypto/or_proof.py` | Preuve OR : la case contient une valeur de 1 à 9 |
| `crypto/distinctness_proof.py` | Preuve OR : deux cases ont des valeurs différentes |
| `sudoku/` | Cellules, contraintes, validation, solveur, grille à résoudre |
| `zkp/protocol.py` | Protocole complet : classes `Prover` et `Verifier` |
| `main.py` | Démonstration |
| `tests/` | Tests pytest |

## Protocole

1. Alice s'engage sur les 81 cases.
2. Elle envoie les premiers messages de chaque preuve :
   Schnorr pour chaque indice public, preuve OR « valeur ∈ {1..9} » pour chaque case,
   preuve OR « différence ≠ 0 » pour les 810 paires d'une même ligne, colonne ou bloc.
3. Bob envoie un défi aléatoire e.
4. Alice répond, puis Bob vérifie tout.

Comme chaque case est dans {1..9} et que les cases d'un même groupe sont deux à deux
distinctes, chaque ligne, colonne et bloc est une permutation de 1..9.

## Corrections apportées au code d'origine

- **parameters.py** : `generate_parameters` était vide et mal indentée (erreur de syntaxe).
  J'ai écrit Miller-Rabin, la génération d'un premier sûr, h obtenu par hachage
  (donc log_g(h) inconnu), ainsi que `is_valid`, `is_group_element` et des paramètres par défaut.
- **or_proof.py** : import `from schnorr` cassé, corrigé en `from crypto.schnorr` ;
  `generate_real_branch` était appelée avec 3 arguments au lieu de 2 ;
  `verify_or_proof` utilisait `global_challenge` sans l'avoir en paramètre.
- **distinctness_proof.py** : il manquait les imports, et le cas « valeurs égales » est maintenant refusé.
- **schnorr.py** : contrôle des bornes de e et z, et suppression des imports inutiles.
- **cell.py** : le type était testé *après* les comparaisons (un `TypeError` arrivait trop tard) ;
  les booléens sont refusés et un aléa invalide lève une exception.
- **constraints.py / validator.py** : `from constraints import *` était cassé ;
  une grille incomplète (avec des 0) était acceptée comme solution, ce qui est corrigé.
  Ajout de `Validate_solution` (respect des indices) et de `get_distinct_pairs`.
- **pedersen.py / representation.py** : nettoyage, le code de test commenté est retiré
  et les messages d'erreur sont plus clairs.
- **Ajouts** : solveur, protocole complet `zkp/protocol.py`, `main.py` et tests complets
  (Schnorr, preuves OR, distinction, validation et protocole avec des preuves falsifiées).
