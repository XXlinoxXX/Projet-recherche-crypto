"""
Paramètres publics du schéma d'engagement de Pedersen.

On travaille dans le sous-groupe d'ordre q de (Z/pZ)*, avec p = 2q + 1
un « nombre premier sûr ». Les deux générateurs g et h sont des éléments
non triviaux de ce sous-groupe et personne ne connaît log_g(h) :
h est obtenu à partir d'un hachage (« nothing up my sleeve »), ce qui
garantit la propriété de liaison (binding) des engagements.
"""

import hashlib
import secrets

# Petits nombres premiers utilisés pour éliminer rapidement les candidats.
_SMALL_PRIMES = [
    3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,
    71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139,
    149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223,
    227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293,
]


def is_probable_prime(n, rounds=40):
    """Test de primalité de Miller-Rabin."""
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False
    for sp in _SMALL_PRIMES:
        if n == sp:
            return True
        if n % sp == 0:
            return False

    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1

    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def generate_safe_prime(bits):
    """Retourne (p, q) avec p = 2q + 1, p et q premiers, p de `bits` bits."""
    if bits < 16:
        raise ValueError("bits doit être au moins 16")
    while True:
        q = secrets.randbits(bits - 1) | (1 << (bits - 2)) | 1
        # q ≡ 2 mod 3 est nécessaire pour que 2q + 1 ne soit pas divisible par 3
        if q % 3 != 2:
            continue
        p = 2 * q + 1
        if any(q % sp == 0 or p % sp == 0 for sp in _SMALL_PRIMES if sp < q):
            continue
        if is_probable_prime(q, 20) and is_probable_prime(p, 20):
            return p, q


def hash_to_subgroup(seed, p, q):
    """
    Dérive de façon déterministe un élément non trivial du sous-groupe
    d'ordre q à partir d'une graine publique. Élever au carré envoie
    n'importe quel élément de (Z/pZ)* dans le sous-groupe des résidus
    quadratiques, qui est exactement le sous-groupe d'ordre q.
    """
    counter = 0
    while True:
        data = f"{seed}|{p}|{counter}".encode()
        x = int.from_bytes(hashlib.sha256(data).digest() * 4, "big") % p
        y = pow(x, 2, p)
        if y not in (0, 1) and pow(y, q, p) == 1:
            return y
        counter += 1


class PedersenParameters:
    """Paramètres publics (p, q, g, h)."""

    def __init__(self, p, q, g, h):
        self.p = p
        self.q = q
        self.g = g
        self.h = h

    def display_public_parameters(self):
        """Affiche les paramètres publics p, q, g et h."""
        print("p =", self.p, "(grand nombre premier sûr, p = 2q + 1)")
        print("q =", self.q, "(ordre du sous-groupe utilisé)")
        print("g =", self.g, "(premier générateur)")
        print("h =", self.h, "(deuxième générateur)")

    def is_valid(self):
        """Vérifie que les paramètres respectent toutes les contraintes."""
        p, q, g, h = self.p, self.q, self.g, self.h
        return (
            is_probable_prime(p)
            and is_probable_prime(q)
            and (p - 1) % q == 0
            and 1 < g < p and 1 < h < p
            and g != h
            and pow(g, q, p) == 1
            and pow(h, q, p) == 1
        )

    def is_group_element(self, x):
        """Vrai si x appartient au sous-groupe d'ordre q modulo p."""
        return isinstance(x, int) and 0 < x < self.p and pow(x, self.q, self.p) == 1

    @classmethod
    def generate_parameters(cls, bits=512):
        """
        Génère un ensemble de paramètres cryptographiques adaptés :
        - p et q premiers, q divise p - 1 (p = 2q + 1) ;
        - g et h appartiennent au sous-groupe d'ordre q et sont non triviaux ;
        - le logarithme discret de h en base g est inconnu (h vient d'un hachage).
        """
        p, q = generate_safe_prime(bits)
        g = hash_to_subgroup("SAE-Sudoku-ZKP generateur g", p, q)
        h = hash_to_subgroup("SAE-Sudoku-ZKP generateur h", p, q)
        return cls(p, q, g, h)

    @classmethod
    def default_parameters(cls):
        """Paramètres de 512 bits pré-calculés (évite d'attendre la génération)."""
        p = DEFAULT_P
        q = (p - 1) // 2
        g = hash_to_subgroup("SAE-Sudoku-ZKP generateur g", p, q)
        h = hash_to_subgroup("SAE-Sudoku-ZKP generateur h", p, q)
        return cls(p, q, g, h)


# Nombre premier sûr de 512 bits généré avec generate_safe_prime(512).
DEFAULT_P = int(
    "b9843f431f8bd67e236633396b30e72bfa07fb4b6fced78ba5b34f0447997ad2"
    "42d4897d91dafaefd1b8751d95b34ed5ef4df0fb623abfd13da3362693803ec7",
    16,
)
