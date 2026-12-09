"""
Protocole à divulgation nulle de connaissance pour le Sudoku.

Alice (Prover) veut convaincre Bob (Verifier) qu'elle connaît une solution
de la grille publique, sans rien révéler de cette solution.

Étapes :
  1. Alice s'engage sur les 81 cases :  C_k = g^(m_k) h^(r_k)
  2. Alice envoie les premiers messages de trois familles de preuves :
       a. indices publics : preuve de Schnorr que C_k contient la valeur donnée ;
       b. intervalle : preuve OR que chaque m_k ∈ {1, ..., 9} ;
       c. distinction : preuve OR que m_i - m_j ≠ 0 pour les 810 paires
          de cases d'une même ligne, colonne ou bloc.
  3. Bob envoie un défi aléatoire e ∈ Z_q.
  4. Alice calcule les réponses.
  5. Bob vérifie tout.

Les preuves (b) et (c) impliquent que chaque ligne, colonne et bloc contient
9 valeurs de {1..9} deux à deux distinctes, c'est-à-dire une permutation de 1..9.
"""

import secrets

from crypto.distinctness_proof import (
    finalize_distinctness_proof,
    generate_distinctness_proof,
    verify_distinctness_proof,
)
from crypto.or_proof import finalize_or_proof, generate_or_proof, verify_or_proof
from crypto.pedersen import create_all_commitments, get_all_commitments
from crypto.schnorr import (
    compute_public_statement,
    compute_response,
    compute_schnorr_commitment,
    generate_nonce,
    verify_schnorr_proof,
)
from sudoku.constraints import Is_grid, get_distinct_pairs
from sudoku.representation import create_cells, flatten_grid, generate_all_randomness
from sudoku.validator import Validate_solution

CELL_CANDIDATES = list(range(1, 10))


class Prover:
    """Alice : connaît la solution."""

    def __init__(self, grid, solution, params):
        if not Validate_solution(grid, solution):
            raise ValueError("la solution n'est pas valide pour cette grille")
        self.grid = grid
        self.params = params
        self.cells = create_cells(flatten_grid(solution))
        self._private = None
        self._public = None

    # Étape 1
    def commit(self):
        generate_all_randomness(self.cells, self.params.q)
        create_all_commitments(self.cells, self.params)
        return get_all_commitments(self.cells)

    # Étape 2
    def first_message(self):
        if self.cells[0].commitment is None:
            raise RuntimeError("appeler commit() d'abord")
        p = self.params
        cells = self.cells
        flat_grid = flatten_grid(self.grid)

        clues_pub, clues_priv = {}, {}
        for k, given in enumerate(flat_grid):
            if given != 0:
                w = generate_nonce(p.q)
                clues_priv[k] = w
                clues_pub[k] = compute_schnorr_commitment(w, p)

        range_pub, range_priv = [], []
        for cell in cells:
            pub, priv = generate_or_proof(cell.commitment, cell.value,
                                          cell.randomness, CELL_CANDIDATES, p)
            range_pub.append(pub)
            range_priv.append(priv)

        dist_pub, dist_priv = {}, {}
        for i, j in get_distinct_pairs():
            ci, cj = cells[i], cells[j]
            pub, priv = generate_distinctness_proof(
                ci.commitment, cj.commitment, ci.value, cj.value,
                ci.randomness, cj.randomness, p)
            dist_pub[(i, j)] = pub
            dist_priv[(i, j)] = priv

        self._public = {"clues": clues_pub, "range": range_pub, "distinct": dist_pub}
        self._private = {"clues": clues_priv, "range": range_priv, "distinct": dist_priv}
        return self._public

    # Étape 4
    def respond(self, challenge):
        if self._private is None:
            raise RuntimeError("appeler first_message() d'abord")
        p = self.params
        pub, priv = self._public, self._private

        clues = {
            k: {"commitment": pub["clues"][k],
                "response": compute_response(w, challenge, self.cells[k].randomness, p.q)}
            for k, w in priv["clues"].items()
        }
        ranges = [finalize_or_proof(pub["range"][k], priv["range"][k], challenge, p)
                  for k in range(81)]
        distinct = {pair: finalize_distinctness_proof(pub["distinct"][pair],
                                                      priv["distinct"][pair], challenge, p)
                    for pair in priv["distinct"]}

        # Les nonces ne doivent jamais servir deux fois.
        self._private = None
        return {"clues": clues, "range": ranges, "distinct": distinct}


class Verifier:
    """Bob : connaît uniquement la grille publique et les paramètres."""

    def __init__(self, grid, params):
        if not Is_grid(grid):
            raise ValueError("grille publique invalide")
        self.grid = grid
        self.params = params
        self.commitments = None
        self.first = None
        self.challenge = None

    def receive_commitments(self, commitments):
        self.commitments = list(commitments)

    def receive_first_message(self, first):
        self.first = first

    # Étape 3
    def generate_challenge(self):
        self.challenge = secrets.randbelow(self.params.q)
        return self.challenge

    # Étape 5
    def verify(self, proof):
        """Retourne (bool, message)."""
        p = self.params
        e = self.challenge
        C = self.commitments
        if C is None or self.first is None or e is None:
            return False, "protocole incomplet"

        try:
            if len(C) != 81 or not all(p.is_group_element(c) for c in C):
                return False, "engagements invalides"

            # a. indices publics
            flat_grid = flatten_grid(self.grid)
            expected = {k for k, v in enumerate(flat_grid) if v != 0}
            if set(proof["clues"]) != expected:
                return False, "preuves d'indices manquantes"
            for k in expected:
                A = proof["clues"][k]["commitment"]
                if A != self.first["clues"][k]:
                    return False, f"engagement Schnorr modifié (case {k})"
                Y = compute_public_statement(C[k], flat_grid[k], p)
                if not verify_schnorr_proof(Y, A, e, proof["clues"][k]["response"], p):
                    return False, f"indice public non respecté (case {k})"

            # b. chaque case contient une valeur entre 1 et 9
            if len(proof["range"]) != 81:
                return False, "preuves d'intervalle manquantes"
            for k in range(81):
                pr = proof["range"][k]
                if pr["branch_commitments"] != self.first["range"][k]["branch_commitments"]:
                    return False, f"engagements OR modifiés (case {k})"
                if not verify_or_proof(C[k], CELL_CANDIDATES, pr, e, p):
                    return False, f"preuve d'intervalle invalide (case {k})"

            # c. cases d'un même groupe distinctes
            pairs = get_distinct_pairs()
            if set(proof["distinct"]) != set(pairs):
                return False, "preuves de distinction manquantes"
            for i, j in pairs:
                pr = proof["distinct"][(i, j)]
                if pr["branch_commitments"] != self.first["distinct"][(i, j)]["branch_commitments"]:
                    return False, f"engagements modifiés (paire {i},{j})"
                if not verify_distinctness_proof(C[i], C[j], pr, e, p):
                    return False, f"cases {i} et {j} non distinctes"

        except (KeyError, TypeError, ValueError, IndexError) as exc:
            return False, f"preuve mal formée : {exc}"

        return True, "preuve acceptée"


def run_protocol(grid, solution, params):
    """Exécute le protocole complet entre Alice et Bob. Retourne (bool, message)."""
    alice = Prover(grid, solution, params)
    bob = Verifier(grid, params)

    bob.receive_commitments(alice.commit())
    bob.receive_first_message(alice.first_message())
    challenge = bob.generate_challenge()
    proof = alice.respond(challenge)
    return bob.verify(proof)
