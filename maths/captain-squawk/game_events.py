"""Events specific to Captain Squawk."""

GRAB = "squawkGrab"
COINS = "coinsHeld"


def coins_held_event(gamestate, new_cells: set) -> None:
    """Sent before a free spin's reveal: every gold coin held on the board and its value (x bet).
    `isNew` marks coins that landed on this spin; the rest stayed where they were. The reveal that
    follows has them all on the board as C symbols with their prize."""
    pad = 1 if gamestate.config.include_padding else 0
    coins = [
        {"reel": reel, "row": row + pad, "prize": prize, "isNew": (reel, row) in new_cells}
        for (reel, row), prize in sorted(gamestate.coins.items())
    ]
    gamestate.book.add_event({"index": len(gamestate.book.events), "type": COINS, "coins": coins})


def grab_event(gamestate, grabs: list, level_from: int, level_to: int, amount: float) -> None:
    """Sent after a reveal when Squawk the parrot lands with gold coins on the board: each parrot in
    turn grabs every coin, times the grab multiplier it lands on. `grabs` lists the parrots in order
    with the multiplier each one used and what it took; `coins` the coins it took. The grab level may
    go up part-way (every few parrots in the free spins). `amount` is the total, x bet x 100."""
    pad = 1 if gamestate.config.include_padding else 0
    gamestate.book.add_event(
        {
            "index": len(gamestate.book.events),
            "type": GRAB,
            "parrots": [
                {"reel": g["reel"], "row": g["row"] + pad, "multiplier": g["mult"], "amount": int(round(g["amount"] * 100))}
                for g in grabs
            ],
            "coins": [{"reel": reel, "row": row + pad, "prize": prize} for (reel, row), prize in sorted(gamestate.grab_coins.items())],
            "levelFrom": level_from,
            "levelTo": level_to,
            "amount": int(round(amount * 100)),
        }
    )
