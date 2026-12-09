from sudoku.constraints import (
    Check_blocs,
    Check_columns,
    Check_initial_values,
    Check_rows,
    Is_complete,
    Is_grid,
)


def Validate_sudoku(grid) -> bool:
    """Vrai si grid est une solution complète et correcte d'un Sudoku."""
    return (Is_grid(grid)
            and Is_complete(grid)
            and Check_rows(grid)
            and Check_columns(grid)
            and Check_blocs(grid))


def Validate_partial_grid(grid) -> bool:
    """Vrai si grid est une grille (éventuellement incomplète) sans conflit."""
    return Is_grid(grid) and Check_rows(grid) and Check_columns(grid) and Check_blocs(grid)


def Validate_solution(grid, solution) -> bool:
    """Vrai si solution est une solution valide de la grille de départ grid."""
    return Validate_sudoku(solution) and Check_initial_values(grid, solution)
