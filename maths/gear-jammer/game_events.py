"""Events only Gear Jammer sends. Rows count the padding row, as every SDK event does."""


def _add(gamestate, **event):
    gamestate.book.add_event({"index": len(gamestate.book.events), **event})


def _at(gamestate, cells):
    pad = 1 if gamestate.config.include_padding else 0
    return [{"reel": r, "row": w + pad} for r, w in cells]


def _loads(gamestate, cells):
    return [{**at, "value": gamestate.board[r][w].multiplier} for at, (r, w) in zip(_at(gamestate, cells), cells)]


def special_event(gamestate, kinds):
    """Sent before the reveal when a spin turns special: what the trucker is about to do ("convoy" is all four)."""
    _add(gamestate, type="roadSpecial", kind="convoy" if len(kinds) > 1 else kinds[0])


def load_event(gamestate, name, cells):
    """FULL LOAD: these cells all become one symbol."""
    _add(gamestate, type="fullLoad", symbol=name, positions=_at(gamestate, cells))


def hook_event(gamestate, cells):
    """TOW HOOK: these cells become loaded wilds, each with its number."""
    _add(gamestate, type="towHook", positions=_loads(gamestate, cells))


def horn_event(gamestate, names, cells):
    """AIR HORN: every symbol of these kinds is blown off; a tumbleBoard event follows."""
    _add(gamestate, type="airHorn", symbols=names, positions=_at(gamestate, cells))


def hitch_event(gamestate, cells, rig, start, nitro):
    """The Big Rig chains up these loaded wilds and adds their numbers to its own; NITRO then doubles it. They stay as plain wilds (P)."""
    _add(gamestate, type="hitch", loads=_loads(gamestate, cells), rig=_at(gamestate, rig), start=start, total=gamestate.rig, nitro=nitro)
