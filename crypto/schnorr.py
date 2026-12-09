"""
Preuve de Schnorr de connaissance d'un logarithme discret en base h.

Relation prouvée : Y = h^r mod p (le Prover connaît r).

Pour un engagement de Pedersen C = g^m h^r avec m public, on prend
Y = C * g^(-m) = h^r : prouver la connaissance de r montre que C
contient bien la valeur m, sans révéler r.

    Prover                         Verifier
    w aléatoire, A = h^w   ---->
                           <----   e aléatoire dans Z_q
    z = w + e*r mod q      ---->   vérifie h^z == A * Y^e mod p
"""

import secrets


def compute_public_statement(commitment, value, params):
    """Y = C * g^(-value) mod p."""
    C = commitment % params.p
    return (C * pow(params.g, -value, params.p)) % params.p


def generate_nonce(q):
    return secrets.randbelow(q)


def compute_schnorr_commitment(nonce, params):
    return pow(params.h, nonce, params.p)


def generate_challenge(q):
    return secrets.randbelow(q)


def compute_response(nonce, challenge, randomness, q):
    return (nonce + challenge * randomness) % q


def verify_schnorr_proof(public_statement, proof_commitment, challenge, response, params):
    """Vérifie h^z == A * Y^e mod p."""
    if not all(isinstance(x, int) for x in
               (public_statement, proof_commitment, challenge, response)):
        return False
    if not (0 <= challenge < params.q and 0 <= response < params.q):
        return False
    if not (0 < proof_commitment < params.p):
        return False
    left = pow(params.h, response, params.p)
    right = (proof_commitment * pow(public_statement, challenge, params.p)) % params.p
    return left == right
