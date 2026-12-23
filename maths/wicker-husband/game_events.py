"""Events specific to Wicker Husband."""

STICKY_WILDS = "stickyWilds"


def sticky_wilds_event(gamestate, new_wilds: list) -> None:
    """Sent before a reveal: every sticky wild on the board this spin. `isNew` marks wilds that just landed (or just
    grew, when one landed on top of it); the rest have been held where they are. The reveal that follows already has
    them all on the board."""
    pad = 1 if gamestate.config.include_padding else 0
    new_keys = {(w["reel"], w["row"]) for w in new_wilds}
    wilds = [
        {"reel": w["reel"], "row": w["row"] + pad, "multiplier": w["mult"], "isNew": (w["reel"], w["row"]) in new_keys}
        for w in gamestate.wilds
    ]
    gamestate.book.add_event({"index": len(gamestate.book.events), "type": STICKY_WILDS, "wilds": wilds})


MOVE = "move"


def move_event(gamestate, name: str, origin: tuple, wilds: list, changes: list) -> None:
    """Sent after the reveal, before the wins: the husband plays a move. `from` is the move symbol that set it off (it
    turns wild); `wilds` are the wilds he made or raised, with the multiplier each now has; `changes` are symbols
    turned into others (Beer Burp)."""
    pad = 1 if gamestate.config.include_padding else 0
    gamestate.book.add_event({
        "index": len(gamestate.book.events), "type": MOVE, "move": name,
        "from": {"reel": origin[0], "row": origin[1] + pad},
        "wilds": [{"reel": w["reel"], "row": w["row"] + pad, "multiplier": w["mult"]} for w in wilds],
        "changes": [{"reel": r, "row": row + pad, "name": sym} for r, row, sym in changes],
    })
