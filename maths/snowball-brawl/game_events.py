"""Events specific to the DNL scatter template."""
BOMBS = "bombBlast"
SUPER = "superScatter"


def _pad(gamestate):
    return 1 if gamestate.config.include_padding else 0


def bomb_event(gamestate, bombs: list, before: float, add: int, total: int, after: float):
    """Sent when a winning tumble sequence ends with bombs on the board. Each bomb shows its value; together
    they multiply the sequence's win. In the free spins they add to the bomb total, which is what multiplies.
    `from` and `to` are the sequence's win before and after, x bet x 100."""
    pad = _pad(gamestate)
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": BOMBS,
        "bombs": [{"reel": b["reel"], "row": b["row"] + pad, "value": b["value"]} for b in bombs],
        "add": int(add),
        "total": int(total),
        "from": int(round(before * 100)),
        "to": int(round(after * 100)),
    })


def super_event(gamestate, supers: list, prize: float):
    """Sent when a bonus starts with super bonus symbols among its bonus symbols: the prize they pay at once,
    x bet x 100, before the free spins begin."""
    pad = _pad(gamestate)
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": SUPER,
        "positions": [{"reel": p["reel"], "row": p["row"] + pad} for p in supers],
        "count": len(supers),
        "amount": int(round(prize * 100)),
    })


def total_event(gamestate):
    """The bomb total the free spins start on (sent once, as the bonus begins, when it is above 0)."""
    gamestate.book.add_event({"index": len(gamestate.book.events), "type": "bombTotal", "total": int(gamestate.bomb_total)})
