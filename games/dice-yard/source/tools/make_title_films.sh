#!/bin/bash
# The two films on the title screen: only the square of nests, whole squares inside the wooden frame, no hand or lantern at the edge.
# (the border is one plain colour: smearing the edge drew eggs that fall in as long streaks, 30 Dec 2026)
# Frames first (dev server on 3001), then this: make_title_films.sh <frames of film 1> <frames of film 2>
#   WAIT_FOR=.yard node tools/film-game.mjs <dir1> "Egg Bonus" 22551 5.2 6 291 74 621 497
#   ALONE=1 WAIT_FOR=.wheelbox node tools/film-game.mjs <dir2> "Egg Bonus" 27864 0 6 291 74 621 497
C=games/dice-yard/assets/cards
loop(){ ffmpeg -v error -y -framerate 24 -i $1/%04d.png -filter_complex "[0:v]format=yuv444p,crop=iw:740:0:6:exact=1,pad=1024:820:46:46:color=0x1b0b0b,drawbox=0:0:50:820:0x1b0b0b:fill,drawbox=972:0:52:820:0x1b0b0b:fill,scale=800:640:flags=lanczos,fps=24,split[a][b];[a]trim=start=1,setpts=PTS-STARTPTS[m];[b]trim=end=1,setpts=PTS-STARTPTS[h];[m][h]xfade=transition=fade:duration=1:offset=$2,format=yuv420p[v]" -map "[v]" -an -c:v libx264 -preset veryfast -b:v 1100k -maxrate 2000k -bufsize 3000k -movflags +faststart $3; }
loop $1 4 $C/intro-1.mp4; loop $2 3.95 $C/intro-2.mp4
ffmpeg -v error -y -ss 2.2 -i $C/intro-1.mp4 -frames:v 1 -q:v 3 $C/callout-1.jpg
ffmpeg -v error -y -ss 2.9 -i $C/intro-2.mp4 -frames:v 1 -q:v 3 $C/callout-2.jpg
node tools/make-mobile.mjs dice-yard
