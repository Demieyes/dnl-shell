import subprocess,numpy as np
W,H=768,1344
raw=subprocess.run(['ffmpeg','-v','error','-i','new/idle3.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE).stdout
f=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3); print(len(f))
order=list(range(0,51))+[50]*7+[50,48,47,45,44,42,41,40,39,38,37,36]+[26,26,25,24,23,22,20,18,16,14,12,10,8,6,4,3,2,1,0]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','10','-pix_fmt','yuv444p','clips/idle3.mp4'],stdin=subprocess.PIPE)
for k in order: p.stdin.write(f[k].tobytes())
p.stdin.close(); p.wait(); print('frames',len(order))
