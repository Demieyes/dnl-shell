import glob,json
from PIL import Image
rows=[]
for n in ['H1','H2','H3','H4','L1','L2','L3','L4','L5','S']:
    J=json.load(open(f'out/{n}/layers.json'))['layers']; r=Image.new('RGBA',(1500,300),'#7a5cff'); st=Image.new('RGBA',(512,512))
    for l in J:
        if 'rest' not in l: st.alpha_composite(Image.open(f"out/{n}/{l['file']}"))
    sh=st.copy(); [sh.alpha_composite(Image.open(f"out/{n}/{l['file']}")) for l in J if 'rest' in l]
    for k,im in enumerate(([sh] if sh!=st else [st])+[Image.open(f"out/{n}/{l['file']}") for l in J]): q=im.resize((300,300)); r.alpha_composite(q,(k*300,0))
    rows.append(r)
o=Image.new('RGBA',(3000,1500))
for k,r in enumerate(rows): o.paste(r,(k//5*1500,k%5*300))
o.convert('RGB').save('/tmp/lay.png')
