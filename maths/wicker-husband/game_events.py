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
