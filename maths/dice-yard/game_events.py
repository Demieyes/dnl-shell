"""Events of the egg hold and win. Rows count the padding row, like every other position in a book."""


def _cells(gamestate, cells):
    return [{"reel": r, "row": w + 1, "mult": gamestate.tile_value(gamestate.steps[r][w])} for r, w in cells]


def _add(gamestate, kind, **data):
    gamestate.book.add_event({"index": len(gamestate.book.events), "type": kind, **data})


def yard_start(gamestate, cells, spins, tier):
    """The bonus opens: the triggering eggs and the multiplier each starts its tile on."""
    _add(gamestate, "yardStart", tier=tier, spins=spins, tiles=_cells(gamestate, cells))


def yard_spin(gamestate, cells, added):
    """One spin: where eggs landed and what those tiles now show. `added`: spins won by 3 or more eggs."""
    _add(gamestate, "yardSpin", eggs=_cells(gamestate, cells), addedSpins=added, spinsLeft=gamestate.tot_fs - gamestate.fs)


def yard_wheel(gamestate, prize, cells):
    """The wagon wheel: prize is spins, eggs or double. The tiles it changed show their new multipliers."""
    _add(gamestate, "yardWheel", prize=prize, tiles=_cells(gamestate, cells), spinsLeft=gamestate.tot_fs - gamestate.fs)


def yard_coins(gamestate, coins):
    """The coins, in the order they flip (smallest pay first). coin and win are x bet x 100."""
    _add(gamestate, "yardCoins", coins=coins)


def yard_max(gamestate, field, offset, win):
    """Max or Nothing: the field (0-9, clockwise from the top; 0 and 5 are golden) the wheel stops on, and where in it (0-99)."""
    _add(gamestate, "yardMax", field=field, offset=offset, win=win)
