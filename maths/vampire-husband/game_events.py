"""Events specific to Vampire Husband."""

BAT_SWARM = "batSwarm"


def bat_swarm_event(gamestate, new_bats: list) -> None:
    """Sent before a reveal: where every bat is on this spin. `isNew` marks bats that just landed;
    the rest stepped one reel left. The reveal that follows already has them on the board as wilds."""
    pad = 1 if gamestate.config.include_padding else 0
    new_keys = {(b["reel"], b["row"]) for b in new_bats}
    bats = [
        {"reel": b["reel"], "row": b["row"] + pad, "multiplier": b["mult"], "isNew": (b["reel"], b["row"]) in new_keys}
        for b in gamestate.bats
    ]
    gamestate.book.add_event({"index": len(gamestate.book.events), "type": BAT_SWARM, "bats": bats})
