"""Events specific to God of Dice."""


def dice_roll_event(gamestate, dice: list, before: float, total: int, after: float, keep: bool):
    """Sent when a winning tumble sequence gets a roll. `dice`: the faces in the order they are read; `value`: read side by
    side. In the bonuses `total` is every roll so far added up, and that is what multiplies. from/to: the sequence's win
    before and after, x bet x 100."""
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": "diceRoll",
        "dice": [int(d) for d in dice],
        "value": int("".join(str(d) for d in dice)),
        "total": int(total),
        "keep": bool(keep),
        "from": int(round(before * 100)),
        "to": int(round(after * 100)),
    })
