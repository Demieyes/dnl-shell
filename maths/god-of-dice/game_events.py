"""Events specific to God of Dice."""


def dice_grab_event(gamestate, positions: list, count: int, spins: int):
    """In a bonus he grabs the bonus symbols on the board. `positions`: where they lie (rows count the padding row); `count`: how many he now
    holds, `spins`: the free spins there now are in all (one more for each). The tumbleBoard event after it takes them off the board together with any winners."""
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": "diceGrab",
        "positions": [{"reel": p["reel"], "row": p["row"] + 1} for p in positions],
        "count": int(count),
        "spins": int(spins),
    })


def dice_roll_event(gamestate, dice: list, before: float, after: float, final: bool):
    """The hand rolls: 2 to 6 dice at random after a main game win, or every die he holds as a bonus ends. `total`: the faces added up, which multiplies. `final`: the one roll at the end of
    a bonus, over everything the round has won; else over this spin's win. from/to: that win before and after, x bet x 100."""
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": "diceRoll",
        "dice": [int(d) for d in dice],
        "total": int(sum(dice)),
        "final": bool(final),
        "from": int(round(before * 100)),
        "to": int(round(after * 100)),
    })
