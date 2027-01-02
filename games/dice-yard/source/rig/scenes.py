"""Dice Yard's calm scenes, drawn flat with no ink, so the dice and Dice Dad stand out. python3 scenes.py <out folder of svg>"""
import sys,math
O=sys.argv[1]+'/'
import random
rnd=random.Random(5)
SK=lambda c,w=7: f' stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"'
def strokes(n,x0,x1,y0,y1,c,l=46,w=6,bend=6):
    return ''.join((lambda x,y,k: f'<path d="M{x:.0f},{y:.0f} q{k/2:.0f},{-bend} {k:.0f},0" fill="none"{SK(c,w)}/>')(rnd.uniform(x0,x1),rnd.uniform(y0,y1),rnd.uniform(l*.5,l*1.5)) for _ in range(n))
def blades(n,x0,x1,y0,y1,c,s=1): return ''.join(f'<path d="M{x:.0f},{y:.0f} l-7,-20 M{x:.0f},{y:.0f} l2,-26 M{x:.0f},{y:.0f} l11,-18" fill="none"{SK(c,6)}/>' for x,y in ((rnd.uniform(x0,x1),rnd.uniform(y0,y1)) for _ in range(n)))
def bale(x,y,s): return f'<g transform="translate({x},{y}) scale({s})"><path d="M0,0 V-96 Q0,-112 20,-112 H150 Q196,-104 196,-56 Q196,-6 150,0Z" fill="#e6c36a"{SK("#b48a3a")}/><ellipse cx="150" cy="-56" rx="46" ry="56" fill="#f0d486"{SK("#b48a3a")}/><path d="M150,-56 m-26,0 a26,32 0 1 1 26,32 a14,18 0 1 1 -2,-36 M20,-84 H84 M30,-54 H92 M16,-26 H80" fill="none"{SK("#c9a04c",6)}/></g>'
def tree(x,y,s,c,d): return f'<g transform="translate({x},{y}) scale({s})"><rect x="-9" y="-40" width="18" height="60" fill="#8a6a48"/><path d="M-70,-50 C-96,-96 -58,-140 -24,-132 C-10,-176 58,-170 62,-124 C104,-112 104,-50 62,-40 C30,-26 -40,-26 -70,-50Z" fill="{c}"{SK("#4d8a58")}/><path d="M-70,-50 C-30,-60 40,-62 82,-88 C88,-60 70,-44 62,-40 C30,-26 -40,-26 -70,-50Z" fill="{d}"/><path d="M-40,-96 q14,-20 30,-14 M12,-132 q20,-12 32,4 M30,-88 q18,-10 30,2" fill="none"{SK("#4d8a58",6)}/></g>'
def barn(x,y,s): return f'''<g transform="translate({x},{y}) scale({s})"><rect x="300" y="-250" width="74" height="250" fill="#cfc6b4"{SK("#8f856f",8)}/><path d="M304,-180 H370 M304,-110 H370" fill="none"{SK("#b0a68f",5)}/><path d="M300,-250 C300,-300 374,-300 374,-250Z" fill="#b6a890"{SK("#8f856f",8)}/><path d="M-20,0 V-190 L30,-290 L140,-350 L250,-290 L300,-190 V0Z" fill="#cf7a5e"{SK("#7e3f30",9)}/><path d="M20,-4 V-250 M56,-4 V-160 M232,-4 V-160" fill="none"{SK("#b9654c",5)}/><path d="M220,0 V-306 L250,-290 L300,-190 V0Z" fill="#b9654c"/><path d="M-44,-180 L14,-304 L140,-374 L266,-304 L324,-180 L300,-172 L250,-284 L140,-346 L30,-284 L-20,-172Z" fill="#9a6656"{SK("#6a3a30",8)}/><rect x="80" y="-130" width="120" height="130" fill="#a8553f"/><path d="M80,-130 H200 V0 H80Z M90,-120 L190,-8 M190,-120 L90,-8" fill="none" stroke="#f0dcc0" stroke-width="9"/><rect x="112" y="-262" width="56" height="56" rx="4" fill="#7e4636" stroke="#f0dcc0" stroke-width="8"/></g>'''
def fence(x0,x1,y,s,c): 
    o=f'<path d="M{x0},{y-58*s} H{x1} M{x0},{y-26*s} H{x1}" stroke="{c}" stroke-width="{10*s}"/>'; x=x0
    while x<=x1: o+=f'<rect x="{x}" y="{y-80*s}" width="{15*s}" height="{86*s}" rx="{5*s}" fill="{c}"{SK("#a8895a",5)}/>'; x+=130*s
    return o
def tuft(x,y,s,c): return f'<path d="M{x},{y} q{-10*s},{-26*s} {-26*s},{-34*s} q{18*s},{6*s} {24*s},{18*s} q{-2*s},{-26*s} {4*s},{-42*s} q{8*s},{18*s} {8*s},{40*s} q{8*s},{-16*s} {24*s},{-20*s} q{-16*s},{14*s} {-20*s},{38*s}Z" fill="{c}"/>'
def day(w,h,hz,tall):
    o=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#a9dbe6"/>'
    sx=w*(.5 if tall else .8); sy=hz-(430 if tall else 330)
    for r,c in ((900,'#b6e0e6'),(660,'#c6e6e2'),(440,'#daecd8'),(250,'#f0efc6')): o+=f'<circle cx="{sx}" cy="{sy+120}" r="{r}" fill="{c}"/>'
    o+=f'<circle cx="{sx}" cy="{sy+120}" r="118" fill="#fff6d0"/>'
    o+=f'<path d="M0,{hz-70} C{w*.16},{hz-190} {w*.34},{hz-150} {w*.5},{hz-60} S{w*.84},{hz-210} {w},{hz-110} V{h} H0Z" fill="#a6d3b0"{SK("#86bb97",8)}/>'
    o+=f'<path d="M0,{hz+10} C{w*.2},{hz-80} {w*.42},{hz+30} {w*.62},{hz-10} S{w*.9},{hz-90} {w},{hz-30} V{h} H0Z" fill="#93c78a"{SK("#72ab6c",8)}/>'+strokes(14,40,w-40,hz-20,hz+30,"#7db676",70)+f''
    if tall: o+=tree(150,hz+26,1.1,'#78b276','#68a268')+barn(960,hz+20,.95)+tree(820,hz+34,.8,'#78b276','#68a268')
    else: o+=tree(90,hz+10,1.3,'#78b276','#68a268')+tree(w*.17,hz+20,.9,'#78b276','#68a268')+barn(2040,hz+14,1.12)+tree(1980,hz+22,1.0,'#78b276','#68a268')+tree(2500,hz+10,1.3,'#78b276','#68a268')
    o+=f'<path d="M0,{hz+70} C{w*.3},{hz+6} {w*.66},{hz+90} {w},{hz+34} V{h} H0Z" fill="#86bd74"/>'+strokes(16,0,w,hz+70,hz+110,'#6fa75f',60)+(bale(w*.3,hz+120,.8)+bale(w*.3+190,hz+134,1) if not tall else bale(120,hz+150,.9))+fence(-30,w+40,hz+122,1.25,'#e2c899')
    o+=f'<path d="M0,{hz+150} C{w*.3},{hz+120} {w*.7},{hz+170} {w},{hz+130} V{h} H0Z" fill="#79b066"{SK("#5d9350",8)}/>'+blades(70 if tall else 60,0,w,hz+210,h-(620 if tall else 240),"#659c56")+strokes(26,0,w,hz+220,h-(620 if tall else 240),"#6aa25a",80)
    g=h-(560 if tall else 210); o+=f'<path d="M0,{g+30} C{w*.25},{g-34} {w*.6},{g+50} {w},{g-10} V{h} H0Z" fill="#d8b27a"{SK("#a87f4a",8)}/><path d="M0,{g+130} C{w*.3},{g+70} {w*.7},{g+150} {w},{g+90} V{h} H0Z" fill="#c99f66"/>'+strokes(40 if tall else 26,0,w,g+60,h-20,"#a87f4a",60)
    for i in range(9): o+=tuft(w*((i*.137+.04)%1),g+(26 if i%2 else 4)+(i*37%40),1.5,'#79b066')
    return o+'</svg>'
def night(w,h,tall):
    o=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#3b2a5c"/>'
    n=14 if tall else 9
    for i in range(1,n): o+=f'<rect y="{i*h/n}" width="{w}" height="7" fill="#2e2049"/>'
    o+=strokes(60,0,w,80,h-200,'#33254f',110,6,4)+''.join(f'<path d="M{rnd.uniform(0,w):.0f},{h/n*(rnd.randrange(n))+4:.0f} v{h/n-4:.0f}"{SK("#2e2049",7)}/>' for i in range(26))
    cx,cy,r=(w*.5,430,230) if tall else (w*.875,360,210)
    o+=f'<circle cx="{cx}" cy="{cy}" r="{r+34}" fill="#7a5560"{SK("#452c3e",9)}/><circle cx="{cx}" cy="{cy}" r="{r}" fill="#243a7a"/><path d="M{cx+112},{cy-150} a66,66 0 1 0 44,110 a56,56 0 0 1 -44,-110Z" fill="#f5ecc8"/>'
    for a,b in ((-110,60),(-60,-110),(-130,-40),(20,110),(110,90)): o+=f'<circle cx="{cx+a}" cy="{cy+b}" r="6" fill="#d8dcf4"/>'
    o+=f'<path d="M{cx-r},{cy} H{cx+r} M{cx},{cy-r} V{cy+r}" stroke="#6b4a56" stroke-width="20"/>'
    o+=f'<rect width="{w}" height="64" fill="#6b4858"{SK("#452c3e",9)}/><path d="M0,64 L300,64 L0,360Z" fill="#6b4858"{SK("#452c3e",9)}/><path d="M{w},64 L{w-300},64 L{w},360Z" fill="#6b4858"{SK("#452c3e",9)}/>' if not tall else f'<rect width="{w}" height="64" fill="#6b4858"{SK("#452c3e",9)}/>'
    def nests(x,y,s): return f'<g transform="translate({x},{y}) scale({s})"><rect width="380" height="26" fill="#7a5560"{SK("#452c3e")}/><path d="M40,0 C40,-52 340,-52 340,0Z" fill="#a98a4e"/><ellipse cx="130" cy="-44" rx="34" ry="42" fill="#d9cfdc"{SK("#8d7f98",6)}/><ellipse cx="196" cy="-54" rx="34" ry="42" fill="#e6dde6"{SK("#8d7f98",6)}/><ellipse cx="258" cy="-44" rx="34" ry="42" fill="#d9cfdc"{SK("#8d7f98",6)}/><path d="M20,0 C50,-44 120,-26 190,-30 C260,-26 330,-44 360,0Z" fill="#c9a65c"{SK("#806227")}/><path d="M60,-12 l40,-8 M130,-10 l44,-6 M220,-16 l46,8 M290,-14 l34,-6" fill="none"{SK("#a08040",5)}/></g>'
    if tall: pass
    else: o+=nests(20,620,1.0)+nests(20,880,1.0)+nests(2170,900,1.0)+nests(2170,1130,1.0)+nests(20,1130,1.0)
    g=h-(620 if tall else 150)
    o+=f'<path d="M0,{g+20} C{w*.2},{g-34} {w*.5},{g+34} {w},{g-10} V{h} H0Z" fill="#b39353"{SK("#6f5526",8)}/><path d="M0,{g+80} C{w*.3},{g+30} {w*.7},{g+110} {w},{g+50} V{h} H0Z" fill="#9a7b42"/>'+strokes(70 if tall else 50,0,w,g+20,h-10,"#7a6030",56,6,10)
    return o+'</svg>'
open(O+'base.svg','w').write(day(2560,1440,800,False)); open(O+'base.portrait.svg','w').write(day(1440,2560,760,True)); open(O+'bonus.svg','w').write(night(2560,1440,False)); open(O+'bonus.portrait.svg','w').write(night(1440,2560,True))
# the board: one plain dark panel, its five columns only just told apart
b='<svg xmlns="http://www.w3.org/2000/svg" width="WW" height="HH"><rect width="100%" height="100%" fill="#33201f"/>'+''.join(f'<rect x="{i*20}%" width="20%" height="100%" fill="#392523"/>' for i in (1,3))+'</svg>'
open(O+'backing.svg','w').write(b)
