"""The one event of Ribbit Ronin's own."""

SLASH = "slash"


def slash_event(gamestate, cuts: list, symbol: str, multis: list = (), total: int = 1, bonus: int = 0) -> None:
    """Sent after a reveal, before its wins: he cuts the board, one line after another. `cuts`: for each line, where it meets the board's
    left and right edge (`left`, `right`: height in rows from the top of the window, 0.5 is the middle of the top row) and the `cells` it turns
    (row counted with the padding row, as in reveal). Every one of them becomes `symbol`, the same for every cut of the spin.
    A golden cut is marked `gold` (always the last one), with the `multis` its symbols carry and their `total`, which multiplies the spin's wins; in the
    free spins `bonus` is what the bonus's multiplier has grown to with it, and that multiplies the wins."""
    pad = 1 if gamestate.config.include_padding else 0
    event = {
        "index": len(gamestate.book.events),
        "type": SLASH,
        "symbol": symbol,
        "cuts": [{"left": c["left"], "right": c["right"], "cells": [{"reel": x, "row": y + pad} for x, y in c["cells"]], **({"gold": True} if c.get("gold") else {})} for c in cuts],
    }
    if multis:
        event["multis"] = [{"reel": x, "row": y + pad, "multiplier": m} for x, y, m in multis]
        event["total"] = total
        if bonus:
            event["bonus"] = bonus
    gamestate.book.add_event(event)
