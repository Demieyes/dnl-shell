import csv
L='/home/claude/vendor/math-sdk/games/dnl_gear_jammer/library/publish_files/'
for m,c in dict(base=1,boost=3,attack=100,spins=1000,swarm=100,super=300,ultra=500).items():
    T=[(int(w),int(p)/100) for _,w,p in csv.reader(open(L+f'lookUpTable_{m}_0.csv'))]
    n=sum(w for w,_ in T); f=lambda t:n/max(1,sum(w for w,p in T if t(p)))
    print(m,f'rtp {sum(w*p for w,p in T)/n/c:.4f} win 1 in {f(lambda p:p>0):.2f} profit {100/f(lambda p:p>c):.1f}%',{k:round(f(lambda p:p>=k)) for k in(10,50,100,500,1000,5000,10000)})
