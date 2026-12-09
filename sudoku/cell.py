import secrets


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


class Cell:
    """
    Représente une case du Sudoku dans le protocole ZKP.

    Chaque case possède :
    - un indice unique entre 0 et 80 ;
    - une valeur secrète entre 1 et 9 ;
    - une valeur aléatoire utilisée pour créer son engagement de Pedersen ;
    - un engagement cryptographique destiné à être communiqué au vérificateur.
    """

    def __init__(self, index, value):
        # Le test de type doit être fait AVANT les comparaisons
        if not _is_int(index) or not _is_int(value):
            raise TypeError("index et value doivent être des entiers")
        if not 0 <= index <= 80 or not 1 <= value <= 9:
            raise ValueError("valeur ou indice invalide")

        self.index = index
        self.value = value
        self.randomness = None
        self.commitment = None

    @property
    def row(self):
        return self.index // 9

    @property
    def column(self):
        return self.index % 9

    @property
    def block(self):
        return 3 * (self.row // 3) + self.column // 3

    def generate_randomness(self, q):
        """
        Génère un aléa uniforme dans {0, ..., q-1}, utilisé comme exposant
        dans l'engagement de Pedersen : C = g^value * h^randomness mod p.
        """
        if not _is_int(q) or q <= 1:
            raise ValueError("q doit être un entier > 1")
        self.randomness = secrets.randbelow(q)
        return self.randomness

    def __repr__(self):
        return f"Cell(index={self.index}, value=?)"
