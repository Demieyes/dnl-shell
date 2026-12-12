FIRE_BOOST = "fireBoost"


def fire_boost_event(gamestate, cans: list, before: int):
    """Petrol cans that just landed add their value to the fire multiplier."""
    pad = 1 if gamestate.config.include_padding else 0
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": FIRE_BOOST,
        "cans": [{"reel": c["reel"], "row": c["row"] + pad, "value": c["value"]} for c in cans],
        "from": int(before),
        "globalMult": int(gamestate.global_multiplier),
    })
