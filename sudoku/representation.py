from sudoku.cell import Cell


def coord_to_index(ligne, colonne):
    if not 0 <= ligne <= 8 or not 0 <= colonne <= 8:
        return -1
    return 9 * ligne + colonne


def index_to_coord(index):
    if not 0 <= index <= 80:
        return -1
    return index // 9, index % 9


def flatten_grid(grid):
    return [grid[l][c] for l in range(9) for c in range(9)]


def create_cells(solution_aplatie):
    if len(solution_aplatie) != 81:
        raise ValueError("la solution aplatie doit contenir exactement 81 valeurs")
    return [Cell(i, v) for i, v in enumerate(solution_aplatie)]


def generate_all_randomness(cells, q):
    for cell in cells:
        cell.generate_randomness(q)
    return cells


def get_public_grid(grid):
    """Liste des indices publics sous la forme (ligne, colonne, valeur)."""
    return [(l, c, grid[l][c]) for l in range(9) for c in range(9) if grid[l][c] != 0]


def get_cell_by_index(cells, index):
    """Récupère l'objet Cell correspondant à un indice donné."""
    for cell in cells:
        if cell.index == index:
            return cell
    return None


def get_solution_as_grid(cells):
    """Reconstruit une grille 9×9 à partir de la liste des cellules."""
    by_index = {cell.index: cell.value for cell in cells}
    return [[by_index[9 * r + c] for c in range(9)] for r in range(9)]
