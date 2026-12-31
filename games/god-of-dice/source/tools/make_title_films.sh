#!/bin/bash
# The two films on the title screen, from real rounds (dev server on 3001), 5.5 s of 900x720 each, no money in them:
#   WAIT_FOR=.roll.on SKIP=3 node tools/film-game.mjs <dir1> "Olympus Rolls" 2825 0 5.5 187 0 900 720
#   WAIT_FOR=.roll.on SKIP=3 node tools/film-game.mjs <dir2> "Hand of God" 13811 0 5.5 0 0 1280 720
# then: make_title_films.sh <dir1> <dir2>
C=games/god-of-dice/assets/cards
cut(){ ffmpeg -v error -y -framerate 24 -i $1/%04d.png -vf "trim=end_frame=$3,setpts=PTS-STARTPTS,crop=1200:960:$2:0,scale=800:640:flags=lanczos,tpad=stop_mode=clone:stop_duration=0.9,fps=24,format=yuv420p" -an -c:v libx264 -preset veryfast -crf 23 -movflags +faststart $4; }
cut $1 60 72 $C/intro-1.mp4; cut $2 335 75 $C/intro-2.mp4
ffmpeg -v error -y -sseof -0.3 -i $C/intro-1.mp4 -frames:v 1 -q:v 3 $C/callout-1.jpg
ffmpeg -v error -y -sseof -0.3 -i $C/intro-2.mp4 -frames:v 1 -q:v 3 $C/callout-2.jpg
node tools/make-mobile.mjs god-of-dice
