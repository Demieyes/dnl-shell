"""Events specific to the Hot Mess."""
BOMBS = "bombBlast"


def _pad(gamestate):
    return 1 if gamestate.config.include_padding else 0


def bomb_event(gamestate, bombs: list, before: float, add: int, total: int, after: float, keep: bool = False):
    """Sent when a winning tumble sequence ends with bombs on the board. Each bomb shows its value; together
    they multiply the sequence's win. In Super and Top free spins they add to a total, which is what multiplies.
    `from` and `to` are the sequence's win before and after, x bet x 100."""
    pad = _pad(gamestate)
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": BOMBS,
        "bombs": [{"reel": b["reel"], "row": b["row"] + pad, "value": b["value"]} for b in bombs],
        "add": int(add),
        "total": int(total),
        "keep": bool(keep),
        "from": int(round(before * 100)),
        "to": int(round(after * 100)),
    })
