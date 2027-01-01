"""The one event of Ribbit Ronin's own."""

SLASH = "slash"


def slash_event(gamestate, cuts: list, symbol: str) -> None:
    """Sent after a reveal, before its wins: he cuts the board, one line after another. `cuts`: for each line, where it meets the board's
    left and right edge (`left`, `right`: height in rows from the top of the window, 0.5 is the middle of the top row) and the `cells` it turns
    (row counted with the padding row, as in reveal). Every one of them becomes `symbol`, the same for every cut of the spin."""
    pad = 1 if gamestate.config.include_padding else 0
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": SLASH,
        "symbol": symbol,
        "cuts": [{"left": c["left"], "right": c["right"], "cells": [{"reel": x, "row": y + pad} for x, y in c["cells"]]} for c in cuts],
    })
