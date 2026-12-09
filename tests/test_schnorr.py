from crypto.parameters import PedersenParameters
from crypto.pedersen import create_commitment
from crypto.schnorr import (
    compute_public_statement,
    compute_response,
    compute_schnorr_commitment,
    generate_challenge,
    generate_nonce,
    verify_schnorr_proof,
)

# Petits paramètres jouets : 2 et 4 sont d'ordre 11 modulo 23.
p, q, g, h = 23, 11, 2, 4
params = PedersenParameters(p, q, g, h)


def build_proof(value=5, randomness=3):
    commitment = create_commitment(value, randomness, params)
    Y = compute_public_statement(commitment, value, params)
    w = generate_nonce(q)
    A = compute_schnorr_commitment(w, params)
    e = generate_challenge(q)
    z = compute_response(w, e, randomness, q)
    return Y, A, e, z


def test_valid_schnorr_proof():
    """1- Une preuve correctement construite est acceptée."""
    Y, A, e, z = build_proof()
    assert verify_schnorr_proof(Y, A, e, z, params)


def test_invalid_response():
    """2- Bob rejette une preuve dont la réponse a été modifiée."""
    Y, A, e, z = build_proof()
    assert not verify_schnorr_proof(Y, A, e, (z + 1) % q, params)


def test_invalid_challenge():
    """3- Une preuve construite pour un défi e ne marche pas avec e' ≠ e."""
    Y, A, e, z = build_proof()
    other = (e + 1) % q
    assert not verify_schnorr_proof(Y, A, other, z, params)


def test_wrong_value():
    """Le statement calculé pour une autre valeur ne passe pas la vérification."""
    value, randomness = 5, 3
    commitment = create_commitment(value, randomness, params)
    Y_wrong = compute_public_statement(commitment, value + 1, params)
    w = generate_nonce(q)
    A = compute_schnorr_commitment(w, params)
    e = 1 + generate_nonce(q - 1)  # e ≠ 0
    z = compute_response(w, e, randomness, q)
    assert not verify_schnorr_proof(Y_wrong, A, e, z, params)


def test_out_of_range_values_rejected():
    Y, A, e, z = build_proof()
    assert not verify_schnorr_proof(Y, A, e, z + q, params)
    assert not verify_schnorr_proof(Y, A, e + q, z, params)
