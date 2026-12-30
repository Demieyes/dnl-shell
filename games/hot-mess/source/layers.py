"""Hot Mess: the parts of each symbol that move on their own (tools/layerize.py reads this; top-most part last).
Points are in picture units: 0,0 the top left of the symbol's 512 px picture, 1,1 its bottom right. A seed is a point
inside one filled area of the part (python3 tools/layerize.py --map hot-mess SYMBOL draws the areas to pick from).
The pepper bomb (M) keeps its filmed blast and is not split.

What two rounds of blind readers taught (30 Dec 2026): a part that lies over the body and turns shows whatever was rebuilt
under it, and that reads as slivers and seams. So a loose end is cut THROUGH its own material and pinned there (a stalk
above its cap, a leaf's tip, the bolt above the head, flames above the pot), or it is drawn behind the body and continued
under it in its own colour (the feelers, the tail flame). A third round added: a pinned end LEANS from its cut (a shear),
it does not turn on it, so the cut line itself never moves; and a part that only stretches is stretched away from its
pinned edge, never scaled about its middle."""

EYES = dict(kind='decal', lid=True)  # an eye takes its outline and pupil with it and gets closed and half-closed layers for the blink

PARTS = {
    # the sauce bottle: its crown leans on the cap, the flame printed on its label flickers
    'H1': [
        dict(name='crown', kind='limb', seeds=[(0.503, 0.174)]),  # it leans and stretches from its foot on the cap, which never moves
        dict(name='flame', kind='decal', tint=(0.33, 0.55, 0.67, 0.84), tintGrow=2, reach=0),  # its tip ends three pixels under the label's top line, which must stay on the label: it takes no outline with it
    ],
    # the drumstick: the drop of sauce, cut through the sauce at its neck, stretches down from that row (the bone stays in
    # the meat: turned at its joint it showed hairlines to blind readers three times over; the whole drumstick rocks instead)
    'H2': [
        dict(name='drip', kind='decal', fill='near', tint=(0.63, 0.345, 0.815, 0.54), tintGrow=3),  # sauce and meat are one filled area: picked by its colour, its own line goes with it
    ],
    # the crawfish: his two feelers, cut through themselves above his head, lean from that row as one piece (apart they tore
    # the dark between them; his claws lie against his head and stay where they are: swung out they left ragged line behind)
    'H3': [
        dict(name='feelers', kind='limb', under=0.03, seeds=[(0.44, 0.15), (0.595, 0.15)], box=(0.28, 0.03, 0.36, 0.09), clip=(0.25, 0.0, 0.76, 0.235)),
        dict(name='eye_l', seeds=[(0.40, 0.385)], **EYES),
        dict(name='eye_r', seeds=[(0.60, 0.385)], **EYES),
    ],
    # the corn: the run of butter down the cob, cut through the butter under the pool, stretches down from that row (the
    # husk leaves cup the cob and stay: flapped, their cut edges showed in three rounds)
    'H4': [
        dict(name='drip', kind='limb', own=True, reach=0.016, under=0.04, seeds=[(0.565, 0.42)], clip=(0.50, 0.335, 0.63, 0.53)),
    ],
    # the boiling pot: the flames above the pot (cut through the fire, clear of the rim), the two letters on its iron side
    'S': [
        dict(name='fire', kind='limb', under=0.03, seeds=[(0.532, 0.160)], clip=(0.0783, 0.0, 0.9217, 0.3072)),
        dict(name='letter_f', kind='decal', seeds=[(0.301, 0.656)]),
        dict(name='letter_s', kind='decal', seeds=[(0.654, 0.661)]),
    ],
    # the chili: the flame over his tail (cut through the flame above the tail's tip), the stalk above his cap, eyes that blink
    'L1': [
        dict(name='flame', kind='limb', under=0.03, seeds=[(0.247, 0.569)], clip=(0.0, 0.0, 0.45, 0.655), skip=[(0.405, 0.393, 0.02)]),  # skip: the tip of his brow
        dict(name='stem', kind='limb', under=0.03, seeds=[(0.663, 0.204)], clip=(0.60, 0.0, 0.95, 0.16)),  # above the cap's leaves: at 0.185 the cut took the top of a leaf with it
        dict(name='eye_l', seeds=[(0.477, 0.466)], **EYES),
        dict(name='eye_r', seeds=[(0.679, 0.425)], **EYES),
    ],
    # the frozen pepper
    'L2': [
        dict(name='stem', kind='limb', under=0.03, seeds=[(0.571, 0.150)], clip=(0.47, 0.0, 0.83, 0.165)),
        dict(name='eye_l', seeds=[(0.360, 0.552)], **EYES),
        dict(name='eye_r', seeds=[(0.595, 0.524)], **EYES),
    ],
    # the green pepper: the bolt above his head (its foot stays in the head)
    'L3': [
        dict(name='bolt', kind='limb', under=0.03, seeds=[(0.515, 0.135)], clip=(0.35, 0.0, 0.78, 0.235)),
        dict(name='eye_l', seeds=[(0.335, 0.507)], **EYES),
        dict(name='eye_r', seeds=[(0.568, 0.503)], **EYES),
    ],
    # the ghost pepper (his tongue stays put: wagged, it nicked the edge of his mouth for three sets of blind readers)
    'L4': [
        dict(name='stem', kind='limb', under=0.03, seeds=[(0.548, 0.194)], clip=(0.50, 0.0, 0.83, 0.14)),
        dict(name='eye_l', seeds=[(0.368, 0.421)], **EYES),
        dict(name='eye_r', seeds=[(0.560, 0.427)], **EYES),
    ],
    # the scorpion pepper
    'L5': [
        dict(name='stem', kind='limb', under=0.03, seeds=[(0.526, 0.241)], clip=(0.41, 0.0, 0.81, 0.205)),
        dict(name='eye_l', seeds=[(0.350, 0.503)], **EYES),
        dict(name='eye_r', seeds=[(0.632, 0.456)], **EYES),
    ],
}
