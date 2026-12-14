"""Events specific to Goat of Valhalla."""

THUNDER = "thunder"
GOAT_ZAP = "goatZap"


def thunder_event(gamestate, new_hammers: list) -> None:
    """Sent before a reveal: where every thunder hammer is on this spin and its charge.
    `isNew` marks hammers that landed for this spin; the rest stayed where they were and charged up.
    The reveal that follows already has them all on the board as wilds."""
    pad = 1 if gamestate.config.include_padding else 0
    new = {(h["reel"], h["row"]) for h in new_hammers}
    hammers = [
        {"reel": h["reel"], "row": h["row"] + pad, "multiplier": h["mult"], "isNew": (h["reel"], h["row"]) in new, "zapped": bool(h.get("zapped")) and (h["reel"], h["row"]) in new}
        for h in gamestate.hammers
    ]
    gamestate.book.add_event({"index": len(gamestate.book.events), "type": THUNDER, "hammers": hammers})


def goat_zap_event(gamestate, wilds: list, multiplier: int) -> None:
    """Sent before a regular spin's reveal: the goat zaps wilds onto these cells. Their multipliers multiply
    together into `multiplier` (a win running through more than one is multiplied by each). The reveal already has them as wilds."""
    pad = 1 if gamestate.config.include_padding else 0
    gamestate.book.add_event(
        {
            "index": len(gamestate.book.events),
            "type": GOAT_ZAP,
            "wilds": [{"reel": w["reel"], "row": w["row"] + pad, "multiplier": w["mult"]} for w in wilds],
            "multiplier": multiplier,
        }
    )
