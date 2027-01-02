"""The client's 498 x 281 logo GIF redrawn four times as large (studios/dice-studios/brand/logo-animated-x4.mp4).

  cd <work folder with g001.png.. = the GIF's frames>; python3 upscale-dice-logo.py   (about 9 min, no credits)
Needs pip's ncnn, and the realesrgan_ncnn_py wheel unpacked into m/ (only its models are used).
Then: ffmpeg -framerate 30 -i x4/%03d.png -c:v libx264 -pix_fmt yuv444p -crf 8 logo-animated-x4.mp4
"""
import sys,time,numpy as np,cv2,ncnn
def net(n):
    x=ncnn.Net(); x.opt.num_threads=2; p=f'm/realesrgan_ncnn_py/models/{n}'; x.load_param(p+'.param'); x.load_model(p+'.bin'); return x
def up(x,im):
    src=np.ascontiguousarray(im[...,::-1].transpose(2,0,1).astype(np.float32)/255)   # held until after extract: ncnn only borrows its memory
    a=ncnn.Mat(src).clone(); e=x.create_extractor(); e.input('data',a); _,o=e.extract('output'); r=np.array(o,copy=True)
    return (np.clip(r.transpose(1,2,0)[...,::-1],0,1)*255).round().astype(np.uint8)
import cv2,os,numpy as np
A=net('realesr-animevideov3-x4'); B=net('realesrgan-x4plus-anime')
for f in range(1,142):
    out=f'x4/{f:03d}.png'
    if os.path.exists(out): continue
    im=cv2.imread(f'g{f:03d}.png'); o=np.zeros((1124,1992,3),np.uint8); g=im.max(2)>12
    if g.any():
        y,x=np.nonzero(g); y0,y1,x0,x1=max(0,y.min()-12),min(281,y.max()+13),max(0,x.min()-12),min(498,x.max()+13); c=im[y0:y1,x0:x1]
        w=np.clip((f-52)/12,0,1)          # dice still flying (blurred): the film model, steadier; standing logo: the drawing model, sharper
        r=up(A,c).astype(np.float32) if w<1 else 0
        if w>0: r=r*(1-w)+w*up(B,c)
        o[y0*4:y1*4,x0*4:x1*4]=np.clip(r,0,255)
    cv2.imwrite(out,o)
print('done')
