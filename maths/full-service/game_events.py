"""Events specific to Full Service."""

WASH = "pressureWash"


def wash_event(gamestate, washes: list, start: bool = False) -> None:
    """She hoses the reels a washer landed on, left to right. `washes`: reel, the washer's row (counted with the padding row,
    as in reveal) and the multiplier under the foam; from now to the end of the spin every cell of that reel is wild.
    `gauge`: the least multiplier a wash gives from here on (bonus only, 0 in the main game), after these washes;
    `level`: its step, 0 to 12. `start`: sent once as a bonus begins, before its first spin, with no washes."""
    bonus = gamestate.gauge_level is not None
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": WASH,
        "washes": washes,
        "gauge": gamestate.config.gauge[gamestate.gauge_level] if bonus else 0,
        "level": gamestate.gauge_level if bonus else 0,
        "start": start,
    })
