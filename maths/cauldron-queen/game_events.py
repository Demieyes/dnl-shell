"""Events specific to Cauldron Queen."""


def move_event(gamestate, name: str, origin: tuple, wilds: list, changes: list, power: int, cells: list) -> None:
    """Sent after the reveal, before the wins: she casts a spell. `from` is the spell symbol that set it off (it turns
    wild); `power` is how strong it is, 1 to 5; `wilds` are the wilds it made or raised, with the multiplier each now
    has; `changes` are symbols turned into others (Oops!); `cells` are the whole rows or reels it swept."""
    pad = 1 if gamestate.config.include_padding else 0
    gamestate.book.add_event({
        "index": len(gamestate.book.events), "type": "move", "move": name, "power": power,
        "from": {"reel": origin[0], "row": origin[1] + pad},
        "wilds": [{"reel": w["reel"], "row": w["row"] + pad, "multiplier": w["mult"]} for w in wilds],
        "changes": [{"reel": r, "row": row + pad, "name": sym} for r, row, sym in changes],
        "swept": cells,
    })


def power_event(gamestate, power: int, was: int) -> None:
    """The bonus: how strong her next spell is. Sent as the bonus opens and after every spell cast in it."""
    gamestate.book.add_event({"index": len(gamestate.book.events), "type": "power", "power": power, "was": was})


def spots_event(gamestate, spots: dict) -> None:
    """The bonus: the multiplier every spot remembers, sent after a spin that had a wild. The next wild there adds to it."""
    pad = 1 if gamestate.config.include_padding else 0
    gamestate.book.add_event({
        "index": len(gamestate.book.events), "type": "spots",
        "spots": [{"reel": r, "row": row + pad, "multiplier": m} for (r, row), m in sorted(spots.items())],
    })
