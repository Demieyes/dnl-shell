import sys,os,json,hashlib,zipfile,shutil
new,old,zipf,out=sys.argv[1:5]; shutil.rmtree(new,True); zipfile.ZipFile(zipf).extractall(new)
def m(R): return {os.path.relpath(os.path.join(r,f),R):hashlib.sha256(open(os.path.join(r,f),'rb').read()).hexdigest() for r,_,fs in os.walk(R) for f in fs}
a,b=m(new),m(old); ch=sorted(k for k in a if a[k]!=b.get(k)); gone=sorted(set(b)-set(a)); shutil.rmtree(out,True); os.makedirs(out); buf=b''.join(open(new+'/'+k,'rb').read() for k in ch)
P=[]
for i in range(0,len(buf),3750000): p=f'd{i//3750000:02d}.bin'; open(f'{out}/{p}','wb').write(buf[i:i+3750000]); P.append(p)
json.dump([[k,os.path.getsize(new+'/'+k)] for k in ch],open(out+'/man.bin','w')); print(len(a),'files',len(ch),'changed',len(gone),'gone',gone,len(buf),P,hashlib.sha256(buf).hexdigest()); print([c for c in ch if not c.startswith('l2d') and not c.startswith('_app')])
