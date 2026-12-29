"""Events specific to Bad Ink."""

COVER_UP = "coverUp"


def cover_up_event(gamestate, new: list, changes: list, start: bool = False) -> None:
    """The artist covers up bottle colours. `covered`: every colour covered so far (they land as wilds on reels 2-5
    and as the tiger on reel 1). `new`: the colours covered by this event. `changes`: the cells of the board just
    revealed that turn over now (row counted with the padding row, as in reveal). `multiplier`: the bonus's win
    multiplier (above 1 once all five are covered and the needle lands again, or on a feature spin).
    `start`: sent once as a bonus begins, before its first spin."""
    gamestate.book.add_event(
        {
            "index": len(gamestate.book.events),
            "type": COVER_UP,
            "covered": list(gamestate.config.cover_order[: gamestate.covered]),
            "new": list(new),
            "changes": changes,
            "multiplier": gamestate.ink_mult,
            "start": start,
        }
    )
