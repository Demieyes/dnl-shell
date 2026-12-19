"""Events specific to Cauldron Queen. Rows include the padding row when the board has one, as the reveal does."""

CAULDRON_SYNC = "cauldronSync"
BREW_SPIN = "brewSpin"
BREW_END = "brewEnd"


def _pad(gamestate) -> int:
    return 1 if gamestate.config.include_padding else 0


def cauldron_sync_event(gamestate, cauldron: tuple, value: int, potions: list) -> None:
    """After a reveal with the Cauldron on it: every potion on the board becomes `value` (the highest one)."""
    pad = _pad(gamestate)
    gamestate.book.add_event(
        {
            "index": len(gamestate.book.events),
            "type": CAULDRON_SYNC,
            "cauldron": {"reel": cauldron[0], "row": cauldron[1] + pad},
            "multiplier": value,
            "potions": [{"reel": r, "row": c + pad} for r, c in potions],
        }
    )


def brew_spin_event(gamestate, spin: int, total: int, potions: dict, new: set, ingredients: list, cauldron, pour: int) -> None:
    """One Brewing spin: the shelf after it (every potion and its multiplier, `isNew` for ones that landed now), the
    ingredients that landed (which potions each one boosted and by how much, or that it added a Pouring spin), the
    Cauldron if one landed (it brought every potion up to the highest), and the Pouring spins earned so far."""
    pad = _pad(gamestate)
    gamestate.book.add_event(
        {
            "index": len(gamestate.book.events),
            "type": BREW_SPIN,
            "spin": spin,
            "total": total,
            "potions": [{"reel": r, "row": c + pad, "multiplier": m, "isNew": (r, c) in new} for (r, c), m in sorted(potions.items())],
            "ingredients": [
                {
                    "reel": i["reel"],
                    "row": i["row"] + pad,
                    "boost": i["boost"],
                    "boosted": [{"reel": r, "row": c + pad} for r, c in i["boosted"]],
                    "extraSpin": i["extraSpin"],
                }
                for i in ingredients
            ],
            "cauldron": None if cauldron is None else {"reel": cauldron[0], "row": cauldron[1] + pad},
            "pourSpins": pour,
        }
    )


def brew_end_event(gamestate, pour: int, potions: dict) -> None:
    """Brewing is over: the potions stay where they are as wilds for every Pouring spin."""
    pad = _pad(gamestate)
    gamestate.book.add_event(
        {
            "index": len(gamestate.book.events),
            "type": BREW_END,
            "totalFs": pour,
            "potions": [{"reel": r, "row": c + pad, "multiplier": m} for (r, c), m in sorted(potions.items())],
        }
    )
