"""Events specific to Seven Dead Husbands. Rows are counted with the padding row, as in reveal."""


def _out(gs, husbands):
    pad = 1 if gs.config.include_padding else 0
    return [{"reel": h["reel"], "row": h["row"] + pad, "multiplier": h["mult"], "who": h["who"]} for h in husbands]


def husbands_event(gs, new: list, family: bool = False) -> None:
    """Sent before a reveal that already holds them: every husband on the board this spin. `isNew` marks those who have just landed.
    `family`: sent once more, after the reveal, when the seventh is seated: every multiplier on the board has just been doubled."""
    fresh = {h["who"] for h in new}
    gs.book.add_event({"index": len(gs.book.events), "type": "stickyWilds",
                       "wilds": [{**o, "isNew": o["who"] in fresh} for o in _out(gs, gs.husbands)], **({"family": True} if family else {})})


def toast_event(gs, made: list) -> None:
    """Sent after the reveal, before the wins: she raises her glass and these symbols die: each is now a husband."""
    wilds = _out(gs, made)
    gs.book.add_event({"index": len(gs.book.events), "type": "move", "move": "M1",
                       "from": {"reel": wilds[0]["reel"], "row": wilds[0]["row"]}, "wilds": wilds, "changes": []})
