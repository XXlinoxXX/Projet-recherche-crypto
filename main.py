"""
Démonstration : Alice prouve à Bob qu'elle connaît la solution du Sudoku
sans la lui révéler.

Usage :
    python main.py              (paramètres 512 bits pré-calculés)
    python main.py --bits 256   (génère de nouveaux paramètres)
"""

import argparse
import sys
import time

from crypto.parameters import PedersenParameters
from sudoku.constraints import get_distinct_pairs
from sudoku.representation import get_public_grid
from sudoku.solver import solve
from sudoku.sudoku_a_resoudre import grid
from zkp.protocol import Prover, Verifier


def print_grid(g, hide=False):
    for r in range(9):
        if r % 3 == 0:
            print("+-------+-------+-------+")
        line = ""
        for c in range(9):
            if c % 3 == 0:
                line += "| "
            v = g[r][c]
            line += ("?" if hide else ".") + " " if v == 0 else f"{v} "
        print(line + "|")
    print("+-------+-------+-------+")


def short(n, width=10):
    """Grand entier en hexadécimal, abrégé (début…fin)."""
    s = f"{n:x}"
    if len(s) > 2 * width:
        s = f"{s[:width]}…{s[-width:]}"
    return "0x" + s


def describe(obj):
    """Forme d'un message, sans supposer sa structure exacte."""
    if isinstance(obj, dict):
        return "{" + ", ".join(f"{k}: {describe(v)}" for k, v in obj.items()) + "}"
    if isinstance(obj, (list, tuple)):
        return f"{type(obj).__name__} de {len(obj)} éléments"
    return type(obj).__name__


def first_commitment(message):
    """Premier engagement du message, s'il a la forme attendue (sinon None)."""
    if isinstance(message, (list, tuple)) and message:
        item = message[0]
        if isinstance(item, (tuple, list)) and item:
            item = item[-1]
        if isinstance(item, int):
            return item
    return None

def choice_mode():
    print("Alice est-elle honnête ?")
    print("  0 : honnête")
    print("  1 : triche sur les engagements (un C_k envoyé à Bob est modifié)")
    while True:
        choix = input("Ton choix [0-1] : ").strip()
        if choix in ("0", "1"):
            return int(choix)
        print("Choix invalide.\n")

def main():
    mode = choice_mode()
    try:
        sys.stdout.reconfigure(encoding="utf-8") 
    except AttributeError:
        pass
    parser = argparse.ArgumentParser(description="Preuve ZK de Sudoku")
    parser.add_argument("--bits", type=int, default=None,
                        help="taille de p en bits (génère de nouveaux paramètres)")
    args = parser.parse_args()

    print("=== Paramètres publics ===")
    params = (PedersenParameters.generate_parameters(args.bits)
              if args.bits else PedersenParameters.default_parameters())
    print("Paramètres valides :", params.is_valid())

    # ajout des paramètres connue
    print(f"p : {params.p.bit_length()} bits")
    print(f"  q = (p - 1) / 2 = {short(params.q)}  (ordre du sous-groupe)")
    print(f"  g = {short(params.g)}   h = {short(params.h)}  (deux générateurs)\n")


    print("=== Grille publique (connue de Bob) ===")
    print_grid(grid, hide=True)

    solution = solve(grid)
    print("\n=== Solution (connue d'Alice seulement) ===")
    print_grid(solution)

    alice = Prover(grid, solution, params)
    bob = Verifier(grid, params)

    n_clues = len(get_public_grid(grid))
    n_pairs = len(get_distinct_pairs())
    
    # 1
    t0 = time.perf_counter()
    print("\n1. Alice envoie les 81 engagements de Pedersen\n")
    t = time.perf_counter()
    commitments = alice.commit()
    # ajout ce qu'est le message et un exemple
    print(f"   -> {describe(commitments)} ({time.perf_counter() - t:.2f} s)")
    example = first_commitment(commitments)
    if example is not None:
        print(f"   -> exemple : C = {short(example)}  (illisible sans l'aléa r)")
    bob.receive_commitments(commitments)
    
    #2
    print("\n\n2. Alice calcule et envoie les premiers messages des preuves\n"
          " (indices, intervalle 1..9, 810 paires distinctes)")
    t = time.perf_counter()
    first = alice.first_message()



    print(f"   -> {n_clues} preuves de Schnorr (indices publics),"
          f" 81 preuves OR (valeur dans 1..9), {n_pairs} preuves OR (cases différentes)"
          f" ({time.perf_counter() - t:.2f} s)")
    k, A = next(iter(first["clues"].items()))
    print(f"   -> exemple, preuve de Schnorr de la case {k} :")
    print(f"      A = h^w (premier message, sans la réponse) = {short(A)}")
    bob.receive_first_message(first)
    
    
    #3
    print("\n\n3. Bob envoie un défi aléatoire\n")
    challenge = bob.generate_challenge()
    #ajout le défi, choisi après les engagements
    print(f"   -> e = {short(challenge)}  (choisi après avoir reçu les engagements)")

    #4
    print("\n\n4. Alice calcule les réponses\n")
    t = time.perf_counter()
    proof = alice.respond(challenge)
    print(f"   -> réponses calculées ({(time.perf_counter() - t) * 1000:.1f} ms)")

    # Affichage de deux exemples (cases 0 et 8 de la liste des indices)
    items = list(proof["clues"].items())
    for n in (0, 6):
        if n < len(items):
            k, rep = items[n]
            print(f"\n   -> exemple, preuve de Schnorr de la case {k} :")
            print(f"      A (déjà envoyé à l'étape 2) = {short(rep['commitment'])}")
            print(f"      z = w + e·r mod q (nouveau) = {short(rep['response'])}")

    # Triche éventuelle, appliquée APRÈS l'affichage de la vraie preuve
    if mode == 1:
        k, rep = items[0]
        rep["response"] = (rep["response"] + 1) % params.q
        print(f"\n   (Alice triche : z modifié pour la case {k}")
        print(f"      z = {short(rep["response"])}")
    #5
    print("\n\n5. Bob vérifie\n")
    t = time.perf_counter()
    ok, message = bob.verify(proof)
    print(f"   -> équation de chaque branche + somme des défis = e ({time.perf_counter() - t:.2f} s)")
    print("   -> Schnorr : Bob accepte si h^z = A · Y^e mod p")

    print(f"\nRésultat : {message} ({'OK' if ok else 'ÉCHEC'}) "
          f"en {time.perf_counter() - t0:.1f} s") 


if __name__ == "__main__":
    main()