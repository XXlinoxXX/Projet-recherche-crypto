"""
Engagements de Pedersen : C = g^m * h^r mod p.

- Masquant (hiding) : C ne révèle rien sur m tant que r est secret.
- Liant (binding) : impossible d'ouvrir C sur une autre valeur sans
  connaître log_g(h).
"""


def create_commitment(m, r, params):
    """Calcule C = g^m * h^r mod p."""
    value_commitment = pow(params.g, m % params.q, params.p)
    randomness_commitment = pow(params.h, r % params.q, params.p)
    return (value_commitment * randomness_commitment) % params.p


def verify_opening(commitment, m, r, params):
    """Vérifie qu'un engagement s'ouvre bien sur (m, r)."""
    return commitment == create_commitment(m, r, params)


def create_all_commitments(cells, params):
    """Calcule l'engagement de chaque cellule (l'aléa doit déjà être généré)."""
    for cell in cells:
        if cell.randomness is None:
            raise ValueError(f"aléa non généré pour la cellule {cell.index}")
        cell.commitment = create_commitment(cell.value, cell.randomness, params)
    return cells


def get_all_commitments(cells):
    """Liste des 81 engagements, dans l'ordre des indices."""
    return [cell.commitment for cell in sorted(cells, key=lambda c: c.index)]


def get_indexed_commitments(cells):
    return [(cell.index, cell.commitment) for cell in cells]


def get_commitment_by_index(indexed_commitments, index):
    for cell_index, commitment in indexed_commitments:
        if cell_index == index:
            return commitment
    return None
