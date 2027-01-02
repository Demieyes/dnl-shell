import json,os,sys; from PIL import Image
K=.5; O=sys.argv[1]; os.makedirs(O,exist_ok=True); out=[]
for n in json.load(open('order.json')):
    i=Image.open(f'png/{n}.png').convert('RGBA'); r,g,b,a=i.split()
    i=i.convert('RGBa').resize((1144,1656),Image.LANCZOS).convert('RGBA'); x0,y0,x1,y1=i.getchannel('A').point(lambda v:255 if v>2 else 0).getbbox(); x0,y0,x1,y1=max(x0-3,0),max(y0-3,0),min(x1+3,1144),min(y1+3,1656)
    i.crop((x0,y0,x1,y1)).save(f'{O}/{n}.png'); out.append(dict(file=f'{n}.png',name=n,x=x0,y=y0,**({'hidden':True} if (n.startswith(('eyes_','mouth','hen_wow')) and n!='eyes_happy') else {})))
json.dump(dict(width=1144,height=1656,layers=out),open(f'{O}/layers.json','w'),indent=1); print(len(out),'layers')
