"""Hot Mess: the parts of each symbol that move on their own (tools/layerize.py reads this; top-most part last).
Points are in picture units: 0,0 the top left of the symbol's 512 px picture, 1,1 its bottom right. A seed is a point
inside one filled area of the part (python3 tools/layerize.py --map hot-mess SYMBOL draws the areas to pick from).
The pepper bomb (M) keeps its filmed blast and is not split."""

EYES = dict(kind='decal', lid=True)  # an eye takes its outline and pupil with it and gets a closed-eye layer for the blink

PARTS = {
    # the sauce bottle: its crown tips on the cap, the flame printed on its label flickers
    'H1': [
        dict(name='crown', kind='limb', seeds=[(0.503, 0.174)]),
        dict(name='flame', kind='decal', tint=(0.36, 0.55, 0.64, 0.84)),
    ],
    # the drumstick: the bone waggles in the meat
    'H2': [
        dict(name='bone', kind='limb', seeds=[(0.258, 0.865)]),
    ],
    # the crawfish: feelers from behind his head, both claws on their joints, eyes that blink
    'H3': [
        dict(name='feeler_l', kind='limb', z=-1, seeds=[(0.44, 0.15)], box=(0.28, 0.03, 0.36, 0.09), clip=(0.28, 0.0, 0.53, 0.275)),  # his left feeler runs into his brow: cut at its root
        dict(name='feeler_r', kind='limb', z=-1, seeds=[(0.595, 0.15)]),
        dict(name='claw_l', kind='limb', seeds=[(0.15, 0.35)]),
        dict(name='claw_r', kind='limb', seeds=[(0.85, 0.35)]),
        dict(name='eye_l', seeds=[(0.40, 0.385)], **EYES),
        dict(name='eye_r', seeds=[(0.60, 0.385)], **EYES),
    ],
    # the corn: the two husk leaves (one filled area, cut down the middle), the butter sliding on top
    'H4': [
        dict(name='leaf_l', kind='limb', seeds=[(0.309, 0.763)], clip=(0.0, 0.45, 0.5, 1.0)),
        dict(name='leaf_r', kind='limb', seeds=[(0.309, 0.763)], clip=(0.5, 0.45, 1.0, 1.0)),
        dict(name='butter', kind='limb', seeds=[(0.546, 0.157)]),
    ],
    # the boiling pot: the fire over it, the two letters on its iron side
    'S': [
        dict(name='fire', kind='limb', z=-1, seeds=[(0.532, 0.160)], clip=(0.1, 0.0, 0.9, 0.43)),  # the iron pot is as dark as the outline: the fire ends at its rim
        dict(name='letter_f', kind='decal', seeds=[(0.301, 0.656)]),
        dict(name='letter_s', kind='decal', seeds=[(0.654, 0.661)]),
    ],
    # the chili: the flame at his tail, his stem and cap, eyes that blink
    'L1': [
        dict(name='flame', kind='limb', z=-1, seeds=[(0.247, 0.569)]),
        dict(name='stem', kind='limb', seeds=[(0.663, 0.204)]),
        dict(name='eye_l', seeds=[(0.477, 0.466)], **EYES),
        dict(name='eye_r', seeds=[(0.679, 0.425)], **EYES),
    ],
    # the frozen pepper
    'L2': [
        dict(name='stem', kind='limb', seeds=[(0.571, 0.190)]),
        dict(name='eye_l', seeds=[(0.360, 0.552)], **EYES),
        dict(name='eye_r', seeds=[(0.595, 0.524)], **EYES),
    ],
    # the green pepper: the bolt in his head
    'L3': [
        dict(name='bolt', kind='limb', seeds=[(0.515, 0.135)]),
        dict(name='eye_l', seeds=[(0.335, 0.507)], **EYES),
        dict(name='eye_r', seeds=[(0.568, 0.503)], **EYES),
    ],
    # the ghost pepper: his tongue wags
    'L4': [
        dict(name='stem', kind='limb', seeds=[(0.548, 0.194)]),
        dict(name='tongue', kind='decal', seeds=[(0.378, 0.697)]),
        dict(name='eye_l', seeds=[(0.368, 0.421)], **EYES),
        dict(name='eye_r', seeds=[(0.560, 0.427)], **EYES),
    ],
    # the scorpion pepper
    'L5': [
        dict(name='stem', kind='limb', seeds=[(0.526, 0.241)]),
        dict(name='eye_l', seeds=[(0.350, 0.503)], **EYES),
        dict(name='eye_r', seeds=[(0.632, 0.456)], **EYES),
    ],
}
