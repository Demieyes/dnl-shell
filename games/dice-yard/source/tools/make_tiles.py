"""The 3:4 and 16:9 tile pieces for Engine's tile editor, from the game's own art (run from the repo root)."""
src=open('games/dice-yard/source/tools/make_art.py').read(); exec(src[:src.index('# ---- scenes')])
M='release/dice-yard/media/'; day=op(R+'scene_cel.png'); dad=tight(op(R+'dad_cel.png')); print(day.size,dad.size)
W,H=day.size; cw=int(H*.75); x0=int(W*.05)
day.crop((x0,0,x0+cw,H)).resize((1200,1600),Image.LANCZOS).convert('RGB').save(M+'DiceYard-Tile-BG.jpg',quality=94)
day.resize((1920,1080),Image.LANCZOS).convert('RGB').save(M+'DiceYard-Wide-BG.jpg',quality=94)
c=Image.new('RGBA',(1200,1600)); put(c,fit(dad,w=1160),600,int(fit(dad,w=1160).height/2)+60,0); c.save(M+'DiceYard-Tile-FG.png')
c=Image.new('RGBA',(1920,1080)); put(c,fit(dad,h=1040),960,540,0); c.save(M+'DiceYard-Wide-FG.png')
