"""
Preuve que deux cellules engagées contiennent des valeurs différentes.

C_i / C_j = g^(m_i - m_j) * h^(r_i - r_j) est un engagement de la
différence d = m_i - m_j. Comme m_i, m_j ∈ {1..9}, on a d ∈ {-8..8} ;
prouver par une preuve OR que d ∈ {-8..-1, 1..8} montre que d ≠ 0,
donc que m_i ≠ m_j.
"""

from crypto.or_proof import finalize_or_proof, generate_or_proof, verify_or_proof


def compute_difference_commitment(commitment_i, commitment_j, params):
    inverse = pow(commitment_j, -1, params.p)
    return (commitment_i * inverse) % params.p


def compute_difference_randomness(randomness_i, randomness_j, params):
    return (randomness_i - randomness_j) % params.q


def get_possible_differences():
    return list(range(-8, 0)) + list(range(1, 9))


def generate_distinctness_proof(commitment_i, commitment_j, value_i, value_j,
                                randomness_i, randomness_j, params):
    difference = value_i - value_j
    if difference == 0:
        raise ValueError("les deux cellules ont la même valeur")

    difference_commitment = compute_difference_commitment(commitment_i, commitment_j, params)
    difference_randomness = compute_difference_randomness(randomness_i, randomness_j, params)

    return generate_or_proof(difference_commitment, difference, difference_randomness,
                             get_possible_differences(), params)


def finalize_distinctness_proof(public_data, private_data, global_challenge, params):
    return finalize_or_proof(public_data, private_data, global_challenge, params)


def verify_distinctness_proof(commitment_i, commitment_j, proof, global_challenge, params):
    difference_commitment = compute_difference_commitment(commitment_i, commitment_j, params)
    return verify_or_proof(difference_commitment, get_possible_differences(),
                           proof, global_challenge, params)
