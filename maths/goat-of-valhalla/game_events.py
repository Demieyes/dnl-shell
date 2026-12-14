"""Events specific to Goat of Valhalla."""

THUNDER = "thunder"


def thunder_event(gamestate, new_hammers: list) -> None:
    """Sent before a reveal: where every thunder hammer is on this spin and its charge.
    `isNew` marks hammers that landed for this spin; the rest stayed where they were and charged up.
    The reveal that follows already has them all on the board as wilds."""
    pad = 1 if gamestate.config.include_padding else 0
    new = {(h["reel"], h["row"]) for h in new_hammers}
    hammers = [
        {"reel": h["reel"], "row": h["row"] + pad, "multiplier": h["mult"], "isNew": (h["reel"], h["row"]) in new}
        for h in gamestate.hammers
    ]
    gamestate.book.add_event({"index": len(gamestate.book.events), "type": THUNDER, "hammers": hammers})
