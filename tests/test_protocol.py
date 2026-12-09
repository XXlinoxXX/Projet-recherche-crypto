import pytest

from crypto.parameters import PedersenParameters
from sudoku.sudoku_a_resoudre import grid
from tests.solutions_de_test import (
    solution_doublon_ligne,
    solution_incompatible_avec_grille,
    solution_valide,
)
from zkp.protocol import Prover, Verifier, run_protocol

# Paramètres plus petits pour que les tests restent rapides.
params = PedersenParameters.generate_parameters(128)


def run_and_get(tamper=None):
    alice = Prover(grid, solution_valide, params)
    bob = Verifier(grid, params)
    bob.receive_commitments(alice.commit())
    bob.receive_first_message(alice.first_message())
    e = bob.generate_challenge()
    proof = alice.respond(e)
    if tamper:
        tamper(bob, proof)
    return bob.verify(proof)


def test_honest_prover_accepted():
    ok, message = run_protocol(grid, solution_valide, params)
    assert ok, message


def test_invalid_solutions_refused_by_prover():
    for bad in (solution_doublon_ligne, solution_incompatible_avec_grille):
        with pytest.raises(ValueError):
            Prover(grid, bad, params)


def test_tampered_range_proof_rejected():
    def tamper(bob, proof):
        r = proof["range"][10]["branch_responses"]
        r[0] = (r[0] + 1) % params.q
    ok, _ = run_and_get(tamper)
    assert not ok


def test_tampered_distinct_proof_rejected():
    def tamper(bob, proof):
        pair = next(iter(proof["distinct"]))
        r = proof["distinct"][pair]["branch_responses"]
        r[3] = (r[3] + 1) % params.q
    ok, _ = run_and_get(tamper)
    assert not ok


def test_missing_distinct_proof_rejected():
    def tamper(bob, proof):
        proof["distinct"].pop(next(iter(proof["distinct"])))
    ok, _ = run_and_get(tamper)
    assert not ok


def test_swapped_commitments_rejected():
    def tamper(bob, proof):
        bob.commitments[0], bob.commitments[1] = bob.commitments[1], bob.commitments[0]
    ok, _ = run_and_get(tamper)
    assert not ok


def test_wrong_clue_rejected():
    def tamper(bob, proof):
        # Bob croit que la case (0, 2) vaut 7 au lieu de 6
        bob.grid = [line[:] for line in bob.grid]
        bob.grid[0][2] = 7
    ok, _ = run_and_get(tamper)
    assert not ok


def test_changed_challenge_rejected():
    def tamper(bob, proof):
        bob.challenge = (bob.challenge + 1) % params.q
    ok, _ = run_and_get(tamper)
    assert not ok


def test_prover_cannot_respond_twice():
    alice = Prover(grid, solution_valide, params)
    alice.commit()
    alice.first_message()
    alice.respond(1)
    with pytest.raises(RuntimeError):
        alice.respond(2)
