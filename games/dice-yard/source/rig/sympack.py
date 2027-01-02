import json,os; from PIL import Image
m=json.load(open('symsvg/meta.json')); O='/home/claude/llm2d/subjects/yard/layers'
for s,ls in m.items():
    os.makedirs(f'{O}/{s}',exist_ok=True); out=[]
    for l in ls:
        i=Image.open(f'sympng/{s}/{l["name"]}.png').convert('RGBa').resize((600,600),Image.LANCZOS).convert('RGBA'); b=i.getchannel('A').point(lambda v:255 if v>2 else 0).getbbox(); b=(max(b[0]-3,0),max(b[1]-3,0),min(b[2]+3,600),min(b[3]+3,600)); i.crop(b).save(f'{O}/{s}/{l["name"]}.png')
        out.append(dict(file=l['name']+'.png',name=l['name'],x=b[0],y=b[1],**({'hidden':True} if l['hidden'] else {})))
    json.dump(dict(width=600,height=600,layers=out),open(f'{O}/{s}/layers.json','w'))
