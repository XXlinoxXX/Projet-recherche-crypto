"""Vérifications « en clair » des règles du Sudoku."""


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def Is_grid(grid) -> bool:
    """Vrai si grid est une liste de 9 lignes de 9 entiers compris entre 0 et 9."""
    if not isinstance(grid, list) or len(grid) != 9:
        return False
    for line in grid:
        if not isinstance(line, list) or len(line) != 9:
            return False
        for val in line:
            if not _is_int(val) or not 0 <= val <= 9:
                return False
    return True


def Is_complete(grid) -> bool:
    """Vrai si toutes les cases contiennent une valeur entre 1 et 9."""
    return Is_grid(grid) and all(1 <= v <= 9 for line in grid for v in line)


def _no_duplicates(values) -> bool:
    numbers = [v for v in values if v != 0]
    return all(1 <= v <= 9 for v in numbers) and len(numbers) == len(set(numbers))


def get_row(grid, row_index):
    """Retourne les neuf valeurs d'une ligne donnée."""
    return list(grid[row_index])


def get_column(grid, column_index):
    """Retourne les neuf valeurs d'une colonne donnée."""
    return [grid[l][column_index] for l in range(9)]


def get_block(grid, block_index):
    """Retourne les neuf valeurs d'un bloc 3×3 donné."""
    l, c = block_index // 3, block_index % 3
    return [grid[3 * l + i][3 * c + j] for i in range(3) for j in range(3)]


def Check_rows(grid) -> bool:
    return all(_no_duplicates(get_row(grid, i)) for i in range(9))


def Check_columns(grid) -> bool:
    return all(_no_duplicates(get_column(grid, i)) for i in range(9))


def Check_blocs(grid) -> bool:
    return all(_no_duplicates(get_block(grid, i)) for i in range(9))


def Check_initial_values(grid, solution) -> bool:
    """Vérifie que la solution conserve toutes les valeurs initialement données."""
    if not Is_grid(grid) or not Is_grid(solution):
        return False
    for i in range(9):
        for j in range(9):
            if grid[i][j] != 0 and grid[i][j] != solution[i][j]:
                return False
    return True


def get_all_constraints(grid):
    """Récupère l'ensemble des 27 contraintes (9 lignes, 9 colonnes, 9 blocs)."""
    return ([get_row(grid, i) for i in range(9)]
            + [get_column(grid, i) for i in range(9)]
            + [get_block(grid, i) for i in range(9)])


def get_constraint_indices():
    """Les 27 contraintes exprimées en indices de cellules (0 à 80)."""
    rows = [[9 * r + c for c in range(9)] for r in range(9)]
    columns = [[9 * r + c for r in range(9)] for c in range(9)]
    blocks = [[9 * (3 * (b // 3) + i) + 3 * (b % 3) + j
               for i in range(3) for j in range(3)] for b in range(9)]
    return rows + columns + blocks


def get_distinct_pairs():
    """
    Toutes les paires (i, j), i < j, de cellules qui doivent être différentes
    (même ligne, même colonne ou même bloc). Il y en a 810.
    """
    pairs = set()
    for group in get_constraint_indices():
        for a in range(9):
            for b in range(a + 1, 9):
                i, j = sorted((group[a], group[b]))
                pairs.add((i, j))
    return sorted(pairs)
