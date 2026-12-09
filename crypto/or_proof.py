"""
Module implémentant les preuves OR de Schnorr (Cramer-Damgård-Schoenmakers).

Une preuve OR permet au Prover de démontrer qu'il connaît le secret
associé à au moins une relation parmi plusieurs, sans révéler laquelle.

Dans notre projet Sudoku, elle permet notamment de prouver qu'une
cellule contient une valeur comprise entre 1 et 9, sans révéler
la valeur exacte.

Déroulement (interactif, en 3 temps) :
    1. generate_or_proof  -> engagements de toutes les branches (public)
    2. le Verifier envoie un défi global e
    3. finalize_or_proof  -> défis et réponses de chaque branche
    4. verify_or_proof    -> vérification par le Verifier
"""

import secrets

from crypto.schnorr import verify_schnorr_proof


def compute_candidate_statements(commitment, candidates, params):
    """
    Calcule les statements publics Y_d = C * g^(-d) mod p pour chaque
    valeur candidate d. Si C = g^m h^r et d = m alors Y_d = h^r.
    """
    C = commitment % params.p
    return [(C * pow(params.g, -d, params.p)) % params.p for d in candidates]


def generate_simulated_branch(statement, challenge, response, params):
    """
    Génère une branche simulée : le Prover choisit e et z, puis
    reconstruit A = h^z * Y^(-e) mod p, ce qui satisfait l'équation de
    vérification sans connaître le secret.
    """
    p1 = pow(params.h, response, params.p)
    p2 = pow(statement, -challenge, params.p)
    return (p1 * p2) % params.p


def generate_real_branch(nonce, params):
    """Engagement de la branche réelle : A = h^w mod p (w nonce secret)."""
    return pow(params.h, nonce, params.p)


def generate_branch_challenges(global_challenge, simulated_challenges, q):
    """Défi de la branche réelle : e_réel = e_global - somme(e_simulés) mod q."""
    return (global_challenge - sum(simulated_challenges)) % q


def generate_branch_responses(randomness, nonce, challenge, q):
    """Réponse de la branche réelle : z = w + e * r mod q."""
    return (nonce + challenge * randomness) % q


def generate_or_proof(commitment, value, randomness, candidates, params):
    """
    Première étape de la preuve OR.

    Returns:
        (public_data, private_data) : public_data est envoyé au Verifier,
        private_data reste chez le Prover jusqu'à la réception du défi.

    Attention : le nonce de la branche réelle est frais et ne doit jamais
    être réutilisé.
    """
    if value not in candidates:
        raise ValueError("la valeur secrète ne fait pas partie des candidats")

    real_index = candidates.index(value)
    statements = compute_candidate_statements(commitment, candidates, params)
    n = len(candidates)
    branch_commitments = [None] * n
    branch_challenges = [None] * n
    branch_responses = [None] * n
    nonce = secrets.randbelow(params.q)

    for i in range(n):
        if i == real_index:
            branch_commitments[i] = generate_real_branch(nonce, params)
        else:
            challenge = secrets.randbelow(params.q)
            response = secrets.randbelow(params.q)
            branch_challenges[i] = challenge
            branch_responses[i] = response
            branch_commitments[i] = generate_simulated_branch(
                statements[i], challenge, response, params
            )

    public_data = {"branch_commitments": branch_commitments}
    private_data = {
        "real_index": real_index,
        "nonce": nonce,
        "branch_challenges": branch_challenges,
        "branch_responses": branch_responses,
        "randomness": randomness,
    }
    return public_data, private_data


def finalize_or_proof(public_data, private_data, global_challenge, params):
    """Seconde étape : calcule la branche réelle à partir du défi global."""
    if not 0 <= global_challenge < params.q:
        raise ValueError("Défi global invalide")

    real_index = private_data["real_index"]
    branch_challenges = list(private_data["branch_challenges"])
    branch_responses = list(private_data["branch_responses"])

    simulated_challenges = [e for e in branch_challenges if e is not None]
    real_challenge = generate_branch_challenges(
        global_challenge, simulated_challenges, params.q
    )
    real_response = generate_branch_responses(
        private_data["randomness"], private_data["nonce"], real_challenge, params.q
    )

    branch_challenges[real_index] = real_challenge
    branch_responses[real_index] = real_response

    return {
        "branch_commitments": list(public_data["branch_commitments"]),
        "branch_challenges": branch_challenges,
        "branch_responses": branch_responses,
    }


def verify_or_proof(commitment, candidates, proof, global_challenge, params):
    """
    Vérifie une preuve OR :
    1. recalcule les statements publics des branches ;
    2. vérifie chaque relation de Schnorr ;
    3. vérifie que la somme des défis vaut le défi global modulo q.
    """
    try:
        branch_commitments = proof["branch_commitments"]
        branch_challenges = proof["branch_challenges"]
        branch_responses = proof["branch_responses"]

        n = len(candidates)
        if not (len(branch_commitments) == n
                and len(branch_challenges) == n
                and len(branch_responses) == n):
            return False

        if not 0 <= global_challenge < params.q:
            return False

        statements = compute_candidate_statements(commitment, candidates, params)

        for i in range(n):
            if not verify_schnorr_proof(statements[i], branch_commitments[i],
                                        branch_challenges[i], branch_responses[i],
                                        params):
                return False

        return sum(branch_challenges) % params.q == global_challenge

    except (KeyError, TypeError, ValueError):
        return False
