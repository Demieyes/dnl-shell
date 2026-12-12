"""Events specific to Zombie Bride."""

BITE = "bite"


def bite_event(gamestate, new_zombies: list) -> None:
    """Sent before a reveal: where every zombie is on this spin. `isNew` marks zombies that
    appeared for this spin; one that was bitten into being also carries `from`, the cell of the
    zombie that bit it. The reveal that follows already has them all on the board as wilds."""
    pad = 1 if gamestate.config.include_padding else 0
    new = {(z["reel"], z["row"]): z for z in new_zombies}
    zombies = []
    for z in gamestate.zombies:
        entry = {"reel": z["reel"], "row": z["row"] + pad, "multiplier": z["mult"], "isNew": (z["reel"], z["row"]) in new}
        source = new.get((z["reel"], z["row"]), {}).get("from")
        if source:
            entry["from"] = {"reel": source["reel"], "row": source["row"] + pad}
        zombies.append(entry)
    gamestate.book.add_event({"index": len(gamestate.book.events), "type": BITE, "zombies": zombies})
