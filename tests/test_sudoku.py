import pytest

from sudoku.cell import Cell
from sudoku.constraints import get_distinct_pairs
from sudoku.representation import (
    coord_to_index,
    create_cells,
    flatten_grid,
    get_solution_as_grid,
    index_to_coord,
)
from sudoku.solver import solve
from sudoku.sudoku_a_resoudre import grid
from sudoku.validator import Validate_solution, Validate_sudoku
from tests.solutions_de_test import (
    solution_dimensions_invalides,
    solution_doublon_bloc,
    solution_doublon_colonne,
    solution_doublon_ligne,
    solution_incompatible_avec_grille,
    solution_incomplete,
    solution_type_invalide,
    solution_valeur_hors_limites,
    solution_valide,
)


def test_solution_valide():
    assert Validate_sudoku(solution_valide)
    assert Validate_solution(grid, solution_valide)


@pytest.mark.parametrize("solution", [
    solution_doublon_ligne,
    solution_doublon_colonne,
    solution_doublon_bloc,
    solution_valeur_hors_limites,
    solution_incomplete,
    solution_dimensions_invalides,
    solution_type_invalide,
])
def test_solutions_invalides(solution):
    assert not Validate_sudoku(solution)
    assert not Validate_solution(grid, solution)


def test_solution_incompatible_avec_grille():
    assert Validate_sudoku(solution_incompatible_avec_grille)
    assert not Validate_solution(grid, solution_incompatible_avec_grille)


def test_solver():
    assert solve(grid) == solution_valide


def test_coordinates():
    for k in range(81):
        assert coord_to_index(*index_to_coord(k)) == k
    assert coord_to_index(9, 0) == -1
    assert index_to_coord(81) == -1


def test_cells_roundtrip():
    cells = create_cells(flatten_grid(solution_valide))
    assert get_solution_as_grid(cells) == solution_valide


def test_cell_validation():
    with pytest.raises(TypeError):
        Cell("0", 1)
    with pytest.raises(TypeError):
        Cell(0, True)
    with pytest.raises(ValueError):
        Cell(81, 1)
    with pytest.raises(ValueError):
        Cell(0, 10)


def test_distinct_pairs():
    pairs = get_distinct_pairs()
    assert len(pairs) == 810
    assert all(i < j for i, j in pairs)
