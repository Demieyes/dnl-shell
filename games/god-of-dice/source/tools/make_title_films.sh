#!/bin/bash
# The two films on the title screen, from real rounds (dev server on 3001), whole 1280x720 frames; money is kept out of both:
#   WAIT_FOR=.roll.on SKIP=4 NO_MONEY=1 node tools/film-game.mjs <dir1> "Olympus Rolls" 47098 0 8 0 0 1280 720
#   WAIT_FOR=.roll.on SKIP=4 NO_MONEY=1 node tools/film-game.mjs <dir2> "Hand of God" 23016 0 6 0 0 1280 720
# then: make_title_films.sh <dir1> <dir2>
C=games/god-of-dice/assets/cards
# (the end melts into the beginning, so the loop has no cut)
cut(){ D=$(python3 -c "print(($4-$3)/24+0.9-0.5-0.5)"); ffmpeg -v error -y -framerate 24 -i $1/%04d.png -filter_complex "trim=start_frame=$3:end_frame=$4,setpts=PTS-STARTPTS,crop=$2,scale=800:640:flags=lanczos,tpad=stop_mode=clone:stop_duration=0.9,fps=24,split[a][b];[a]trim=start=0.5,setpts=PTS-STARTPTS[m];[b]trim=end=0.5,setpts=PTS-STARTPTS[h];[m][h]xfade=transition=fade:duration=0.5:offset=$D,format=yuv420p" -an -c:v libx264 -preset veryfast -crf 23 -movflags +faststart $5; }
cut $1 940:752:413:0 26 136 $C/intro-1.mp4; cut $2 1200:960:335:0 0 112 $C/intro-2.mp4
ffmpeg -v error -y -sseof -0.8 -i $C/intro-1.mp4 -frames:v 1 -q:v 3 $C/callout-1.jpg
ffmpeg -v error -y -sseof -0.8 -i $C/intro-2.mp4 -frames:v 1 -q:v 3 $C/callout-2.jpg
node tools/make-mobile.mjs god-of-dice
