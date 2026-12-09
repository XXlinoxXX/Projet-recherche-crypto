"""Solveur par retour arrière, utilisé par Alice (le Prover) pour trouver la solution."""

from sudoku.validator import Validate_partial_grid


def _candidates(grid, r, c):
    used = set(grid[r])
    used |= {grid[i][c] for i in range(9)}
    br, bc = 3 * (r // 3), 3 * (c // 3)
    used |= {grid[br + i][bc + j] for i in range(3) for j in range(3)}
    return [v for v in range(1, 10) if v not in used]


def solve(grid):
    """Retourne une solution de la grille (copie), ou None s'il n'y en a pas."""
    if not Validate_partial_grid(grid):
        return None
    work = [line[:] for line in grid]

    def backtrack():
        best = None
        for r in range(9):
            for c in range(9):
                if work[r][c] == 0:
                    cand = _candidates(work, r, c)
                    if best is None or len(cand) < len(best[2]):
                        best = (r, c, cand)
                        if not cand:
                            return False
        if best is None:
            return True
        r, c, cand = best
        for v in cand:
            work[r][c] = v
            if backtrack():
                return True
        work[r][c] = 0
        return False

    return work if backtrack() else None
