import json,os,sys,urllib.request as u,urllib.error as e
U=os.environ.get("MAKEFUN_ENV_URL")or sys.exit()
Z=int(os.environ.get("MAKEFUN_TRIAL_SEED","0"))
def R():
 global Z;Z=(Z*1103515245+12345)&0x7fffffff;return Z
F="abcdefgh";R8="12345678"
def q(i):r=i//4;f=(i%4)*2+r%2;return F[f]+R8[r]
def n(i,d):
 r=i//4;f=(i%4)*2+r%2
 dr=[-1,-1,1,1][d];df=[-1,1,-1,1][d]
 nr=r+dr;nf=f+df
 if 0<=nr<8 and 0<=nf<8 and nr%2==nf%2:return nr*4+(nf-nr%2)//2
 return -1
def P(s):b,t,c=s.split();return list(b),t,int(c)
def G(b,p):
 m,k,o,O=('b','B','w','W')if p=='b'else('w','W','b','B');D=(2,3)if p=='b'else(0,1);C=[];Q=[]
 for i,v in enumerate(b):
  if v==m:
   for d in D:
    M=n(i,d)
    if M!=-1 and b[M]in(o,O):
     L=n(M,d)
     if L!=-1 and b[L]=='.':C.append((i,M,L))
  elif v==k:
   for d in range(4):
    M=n(i,d)
    if M!=-1 and b[M]in(o,O):
     L=n(M,d)
     if L!=-1 and b[L]=='.':C.append((i,M,L))
 if C:
  def X(b,s,P,c):
   r=[];K=b[s]in'BW';d=range(4)if K else D;f=0
   for d in d:
    M=n(P[-1],d)
    if M!=-1 and b[M]in(o,O)and M not in c:
     L=n(M,d)
     if L!=-1 and b[L]=='.':
      f=1;B=b[:];B[P[-1]]='.';B[M]='.'
      if b[s]==m and((p=='b'and L>=28)or(p=='w'and L<=3)):B[L]=k;r+=(P+[L],c+[M]),
      else:B[L]=b[s];r+=X(B,s,P+[L],c+[M])
   if not f:r+=(P,c),
   return r
  M=[]
  for s,mm,l in C:
   B=b[:];B[s]='.';B[mm]='.'
   if b[s]==m and((p=='b'and l>=28)or(p=='w'and l<=3)):B[l]=k;M+=([s,l],[mm]),
   else:B[l]=b[s];M+=X(B,s,[s,l],[mm])
  M.sort(key=lambda x:(-len(x[1]),R()))
  return[''.join(q(i)for i in p)for p,_ in M]
 for i,v in enumerate(b):
  if v==m:
   for d in D:
    t=n(i,d)
    if t!=-1 and b[t]=='.':Q.append((i,t))
  elif v==k:
   for d in range(4):
    t=n(i,d)
    if t!=-1 and b[t]=='.':Q.append((i,t))
 Q.sort(key=lambda x:(not(b[x[0]]==m and((p=='b'and x[1]//4==7)or(p=='w'and x[1]//4==0))),b[x[0]]in'BW',R()))
 return[''.join(q(i)for i in x)for x in Q]
def E(b,p):
 m,k,o,O=('b','B','w','W')if p=='b'else('w','W','b','B');s=0
 for i,v in enumerate(b):
  r=i//4;f=(i%4)*2+r%2;c=2<=r<=5 and 2<=f<=5
  if v==m:s+=100+(5 if(p=='b'and r==0)or(p=='w'and r==7)else(10 if(p=='b'and r>=5)or(p=='w'and r<=2)else 0))
  elif v==k:s+=150+(5 if c else 0)
  elif v==o:s-=100+(5 if(p=='b'and r==7)or(p=='w'and r==0)else(10 if(p=='b'and r<=2)or(p=='w'and r>=5)else 0))
  elif v==O:s-=150+(5 if c else 0)
 s+=(sum(1for v in b if v in(m,k))-sum(1for v in b if v in(o,O)))*2
 return s
N=0;L=40000
def S(b,p,d,a,B):
 global N;N+=1
 if N>=L:return E(b,p),None
 M=G(b,p)
 if not M:return-10000-d,None
 if d==0:return E(b,p),None
 bM=None;bS=-100000
 for m in M:
  b2=b[:]
  pth=[m[i:i+2]for i in range(0,len(m),2)]
  idx=[next(i for i in range(32)if q(i)==s)for s in pth]
  pc=b2[idx[0]];b2[idx[0]]='.';K='B'if p=='b'else'W';opp='wW'if p=='b'else'bB'
  for j in range(1,len(idx)):
   if len(idx)>2:
    fr,to=idx[j-1],idx[j]
    for mi in range(32):
     fr_r,fr_f=fr//4,(fr%4)*2+fr//4%2;to_r,to_f=to//4,(to%4)*2+to//4%2;mi_r,mi_f=mi//4,(mi%4)*2+mi//4%2
     if mi_r*2==fr_r+to_r and mi_f*2==fr_f+to_f:
      if b2[mi]in opp:b2[mi]='.'
      break
   if j==len(idx)-1:
    tr=idx[j]//4
    if pc in'bw'and((p=='b'and tr==7)or(p=='w'and tr==0)):b2[idx[j]]=K
    else:b2[idx[j]]=pc
  sc,_=S(b2,'w'if p=='b'else'b',d-1,-B,-a);sc=-sc
  if sc>bS:bS=sc;bM=m;a=max(a,sc)
  if a>=B:break
 return bS,bM
def C(b,p,l):
 global N
 if len(l)==1:return l[0]
 bM=l[0]
 for d in range(1,50):
  N=0;sc,m=S(b,p,d,-100000,100000)
  if m:bM=m
  if abs(sc)>9000:break
  if N>=L:break
 return bM
def H(p,b):
 try:
  with u.urlopen(u.Request(U+p,data=json.dumps(b).encode(),headers={'content-type':'application/json'}))as r:return json.load(r)
 except e.HTTPError as x:sys.exit(f"{p}: HTTP {x.code} {x.read().decode(errors='replace')}")
while 1:
 g=H("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  b,p,_=P(g["position"]);m=C(b,p,g["legal_moves"]);g=H("/move",{"game":g["game"],"move":m})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr