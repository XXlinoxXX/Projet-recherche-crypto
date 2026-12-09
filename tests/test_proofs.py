import secrets

import pytest

from crypto.distinctness_proof import (
    finalize_distinctness_proof,
    generate_distinctness_proof,
    verify_distinctness_proof,
)
from crypto.or_proof import finalize_or_proof, generate_or_proof, verify_or_proof
from crypto.parameters import PedersenParameters
from crypto.pedersen import create_commitment, verify_opening

params = PedersenParameters.default_parameters()
CANDIDATES = list(range(1, 10))


def test_parameters_valid():
    assert params.is_valid()
    assert params.p == 2 * params.q + 1


def test_generate_parameters():
    small = PedersenParameters.generate_parameters(64)
    assert small.is_valid()


def test_pedersen_opening_and_homomorphism():
    r1, r2 = secrets.randbelow(params.q), secrets.randbelow(params.q)
    c1, c2 = create_commitment(4, r1, params), create_commitment(7, r2, params)
    assert verify_opening(c1, 4, r1, params)
    assert not verify_opening(c1, 5, r1, params)
    assert (c1 * c2) % params.p == create_commitment(11, r1 + r2, params)


def make_or_proof(value):
    r = secrets.randbelow(params.q)
    C = create_commitment(value, r, params)
    pub, priv = generate_or_proof(C, value, r, CANDIDATES, params)
    e = secrets.randbelow(params.q)
    return C, finalize_or_proof(pub, priv, e, params), e


@pytest.mark.parametrize("value", CANDIDATES)
def test_or_proof_valid(value):
    C, proof, e = make_or_proof(value)
    assert verify_or_proof(C, CANDIDATES, proof, e, params)


def test_or_proof_wrong_challenge():
    C, proof, e = make_or_proof(3)
    assert not verify_or_proof(C, CANDIDATES, proof, (e + 1) % params.q, params)


def test_or_proof_tampered_response():
    C, proof, e = make_or_proof(3)
    proof["branch_responses"][0] = (proof["branch_responses"][0] + 1) % params.q
    assert not verify_or_proof(C, CANDIDATES, proof, e, params)


def test_or_proof_other_commitment():
    _, proof, e = make_or_proof(3)
    other = create_commitment(3, secrets.randbelow(params.q), params)
    assert not verify_or_proof(other, CANDIDATES, proof, e, params)


def test_or_proof_value_out_of_range():
    with pytest.raises(ValueError):
        generate_or_proof(create_commitment(10, 1, params), 10, 1, CANDIDATES, params)


def test_or_proof_malformed():
    C, proof, e = make_or_proof(3)
    proof["branch_challenges"] = proof["branch_challenges"][:-1]
    assert not verify_or_proof(C, CANDIDATES, proof, e, params)


def make_distinct(vi, vj):
    ri, rj = secrets.randbelow(params.q), secrets.randbelow(params.q)
    Ci, Cj = create_commitment(vi, ri, params), create_commitment(vj, rj, params)
    pub, priv = generate_distinctness_proof(Ci, Cj, vi, vj, ri, rj, params)
    e = secrets.randbelow(params.q)
    return Ci, Cj, finalize_distinctness_proof(pub, priv, e, params), e


def test_distinctness_valid():
    for vi, vj in [(1, 9), (9, 1), (4, 5), (7, 2)]:
        Ci, Cj, proof, e = make_distinct(vi, vj)
        assert verify_distinctness_proof(Ci, Cj, proof, e, params)


def test_distinctness_equal_values_refused():
    with pytest.raises(ValueError):
        make_distinct(5, 5)


def test_distinctness_wrong_commitments():
    Ci, Cj, proof, e = make_distinct(2, 8)
    Ck = create_commitment(2, secrets.randbelow(params.q), params)
    assert not verify_distinctness_proof(Ci, Ck, proof, e, params)
