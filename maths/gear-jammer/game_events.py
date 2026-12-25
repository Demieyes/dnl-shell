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


def rigs_event(gamestate):
    """Before a reveal that has the Big Rig on it: every rig, its cells (one, or four at 2x2) and its number. The reveal's board has them too, as R."""
    _add(gamestate, type="rigs", rigs=[{"id": rig["id"], "cells": _at(gamestate, rig["cells"]), "value": rig["value"]} for rig in gamestate.rigs])


def hitch_event(gamestate, cells, hooked, before, nitro):
    """Every Big Rig chains up the loaded wilds nearest to it and adds their numbers to its own; NITRO then doubles it. The loads stay as plain wilds (P); `rig` says who hooked each.
    A rig that reaches 20 takes up 2x2 there and then: `cells` is where it stands afterwards."""
    _add(gamestate, type="hitch", loads=[{**load, "rig": k} for load, k in zip(_loads(gamestate, cells), hooked)], nitro=nitro, rigs=[
        {"id": rig["id"], "start": start, "total": rig["value"], "cells": _at(gamestate, rig["cells"])} for rig, start in zip(gamestate.rigs, before)])
