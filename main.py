import json,os,sys,urllib.request,urllib.error
U=os.getenv("MAKEFUN_ENV_URL")or sys.exit()
F="abcdefgh"
S=[f+r for r in"12345678"for f in F if(int(f)+F.index(f))%2]
I={s:i for i,s in enumerate(S)}
D=[(-1,1),(1,1),(-1,-1),(1,-1)]
N=[[[-1]*4for _ in[0]*32]for _ in[0,1]]
J=[[[(-1,-1)]*4for _ in[0]*32]for _ in[0,1]]
P=[set(),set()]
for i,s in enumerate(S):
 f=F.index(s[0]);r=int(s[1])-1
 for p in 0,1:
  for d,(df,dr)in enumerate(D[:2]if p else D[2:]):
   nf,nr=f+df,r+dr;ns=F[nf]+str(nr+1)if 0<=nf<8and 0<=nr<8and(nf+nr)%2else 0
   N[p][i][d]=I[ns]if ns else-1
   mf,mr=f+2*df,r+2*dr;ms=F[mf]+str(mr+1)if 0<=mf<8and 0<=mr<8and(mf+mr)%2else 0
   lf,lr=f+3*df,r+3*dr;ls=F[lf]+str(lr+1)if 0<=lf<8and 0<=lr<8and(lf+lr)%2else 0
   if ms and ls:J[p][i][d]=(I[ms],I[ls])
 for d,(df,dr)in enumerate(D):
  nf,nr=f+df,r+dr;ns=F[nf]+str(nr+1)if 0<=nf<8and 0<=nr<8and(nf+nr)%2else 0
  N[2][i][d]=I[ns]if ns else-1
  mf,mr=f+2*df,r+2*dr;ms=F[mf]+str(mr+1)if 0<=mf<8and 0<=mr<8and(mf+mr)%2else 0
  lf,lr=f+3*df,r+3*dr;ls=F[lf]+str(lr+1)if 0<=lf<8and 0<=lr<8and(lf+lr)%2else 0
  if ms and ls:J[2][i][d]=(I[ms],I[ls])
 if s[1]=="8":P[0].add(i)
 if s[1]=="1":P[1].add(i)
R=[[0,2,4,6,8,10,12,0],[0,12,10,8,6,4,2,0]]
K=[max(0,6-int(abs(F.index(s[0])-3.5)+abs(int(s[1])-4.5)))for s in S]
B=[{i for i,s in enumerate(S)if s[1]=="1"},{i for i,s in enumerate(S)if s[1]=="8"}]
def G(b,s):
 M=[];C=[];p=0if s=="b"else 1;o=1-p;m,k=("b","B")if p==0else("w","W");M_,O=(m,k),("w","W")if p==0else("b","B")
 for i,c in enumerate(b):
  if c not in(m,k):continue
  K_=c==k;d=4if K_ else 2;T=N[2]if K_ else N[p]
  for x in range(d):
   t=T[i][x]
   if t!=-1and b[t]==".":nb=b[:];nb[i]=".";nb[t]=k if(i in P[p]and c==m)else c;M+=["".join(S[j]for j in(i,t)),nb,0,0]
 for i,c in enumerate(b):
  if c not in(m,k):continue
  K_=c==k;d=4if K_ else 2;T=J[2]if K_ else J[p]
  def R(cb,cs,cp,cc):
   r=[];mv=0
   for x in range(4if K_ else 2):
    u,v=T[cs][x]
    if u==-1:continue
    if cb[u]in O and cb[v]==".":
     mv=1;nb=cb[:];nb[cs]=".";nb[u]=".";pr=v in P[p]and cb[cs]==m
     if pr:nb[v]=k;r+=["".join(S[j]for j in cp+[v]),nb,1,cc+1]
     else:nb[v]=cb[cs];r+=R(nb,v,cp+[v],cc+1)
   if not mv:r+=["".join(S[j]for j in cp),cb,1,cc]
   return r
  for x in range(d):
   u,v=T[i][x]
   if u==-1:continue
   if b[u]in O and b[v]==".":
    nb=b[:];nb[i]=".";nb[u]=".";pr=v in P[p]and c==m
    if pr:nb[v]=k;C+=["".join(S[j]for j in(i,v)),nb,1,1]
    else:nb[v]=c;C+=R(nb,v,[i,v],1)
 if C:return C
 return M
def E(b,s):
 V=0;p=0if s=="b"else 1;o=1-p;m,k=("b","B")if p==0else("w","W");M_,O=(m,k),("w","W")if p==0else("b","B")
 for i,c in enumerate(b):
  if c==".":continue
  r=i//4
  if c==m:V+=100+R[p][r]+(4if i in B[p]else 0)
  elif c==k:V+=130+K[i]
  elif c==O[0]:V-=100+R[o][r]+(4if i in B[o]else 0)
  elif c==O[1]:V-=130+K[i]
 return V
def N(b,s,d,a,B_,n):
 n[0]+=1;M=G(b,s)
 if not M:return-1e4,0,n[0]
 if d==0:return E(b,s),0,n[0]
 bS=-1e9;bM=0;o="w"if s=="b"else"b"
 for m,nb,cp,cc in sorted(M,key=lambda x:(-x[3],x[2]==0)):
  v,_,_=N(nb,o,d-1,-B_,-a,n);v=-v
  if v>bS:bS=v;bM=m
  if v>a:a=v
  if a>=B_:break
 return bS,bM,n[0]
def C(b,s):
 bM=0;n=[0]
 for d in range(1,7):
  n[0]=0;_,m,_=N(b,s,d,-1e4,1e4,n);bM=m or bM
  if n[0]>=3e4:break
 return bM
def P(p,d):
 try:
  with urllib.request.urlopen(urllib.request.Request(U+p,json.dumps(d).encode(),{"content-type":"application/json"}))as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code} {e.read().decode()}")
while 1:
 g=P("/game",{})
 if g["status"]=="done":break
 pos=g["position"];b,s=pos.split()[0],pos.split()[1]
 m=C(list(b),s)
 if m not in g["legal_moves"]:m=g["legal_moves"][0]
 g=P("/move",{"game":g["game"],"move":m})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)