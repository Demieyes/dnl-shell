#!/bin/sh
# The two intro films, filmed from the game (free): run from the repo with the dev server up (DNL_GAME=gear-jammer pnpm dev).
#   sh games/gear-jammer/source/tools/make_films.sh <scratch folder>
# 1 the Big Rig hooks four loaded wilds, grows and slams x63 (no amounts of money in it); 2 Night Haul, the truck flat out at night.
set -e
T=$1; G=games/gear-jammer/assets/cards
STEP=36 node tools/film-game.mjs $T/a "Loaded Up" 14794 1.05 3.15 22 98 700 437.5
node tools/film-game.mjs $T/b "King" 28642 25.2 4.3 735 204 545 341
python3 games/gear-jammer/source/tools/make_films.py $T
