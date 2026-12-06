import json,os,sys,urllib.request,urllib.error as E
U=os.environ.get("MAKEFUN_ENV_URL")or sys.exit()
F="abcdefgh"
S={};I=[]
for r in range(8):
 for f in range(8):
  if(r+f)%2:i=len(I);s=F[f]+str(r+1);S[s]=i;I.append(s)
D=[(-1,1),(1,1),(-1,-1),(1,-1)]
T=[[],[],[]];J=[[],[],[]]
for i,s in enumerate(I):
 f=F.index(s[0]);r=int(s[1])-1
 for d in D[:2]:
  nf,nr=f+d[0],r+d[1]
  if 0<=nf<8 and 0<=nr<8 and(nf+nr)%2:t=S[F[nf]+str(nr+1)];T[0]+=[(i,t)];jf,jr=f+2*d[0],r+2*d[1]
  if 0<=jf<8 and 0<=jr<8 and(jf+jr)%2:J[0]+=[(i,S[F[jf]+str(jr+1)],t)]
 for d in D[2:]:
  nf,nr=f+d[0],r+d[1]
  if 0<=nf<8 and 0<=nr<8 and(nf+nr)%2:t=S[F[nf]+str(nr+1)];T[1]+=[(i,t)];jf,jr=f+2*d[0],r+2*d[1]
  if 0<=jf<8 and 0<=jr<8 and(jf+jr)%2:J[1]+=[(i,S[F[jf]+str(jr+1)],t)]
 for d in D:
  nf,nr=f+d[0],r+d[1]
  if 0<=nf<8 and 0<=nr<8 and(nf+nr)%2:t=S[F[nf]+str(nr+1)];T[2]+=[(i,t)];jf,jr=f+2*d[0],r+2*d[1]
  if 0<=jf<8 and 0<=jr<8 and(jf+jr)%2:J[2]+=[(i,S[F[jf]+str(jr+1)],t)]
def p(x):
 b=x.split()[0];o={}
 for i,c in enumerate(b):
  if c=='.':o[i]=0
  elif c=='b':o[i]=1
  elif c=='B':o[i]=2
  elif c=='w':o[i]=-1
  else:o[i]=-2
 return o,x.split()[1],int(x.split()[2])
def g(b,s):
 m=1 if s=='b'else-1;M=2 if s=='b'else-2;o=-m;O=-M;C=[];Q=[]
 for i,v in b.items():
  if v not in(m,M):continue
  t=0 if v==m else 2
  for f,t_,c in J[t]:
   if f!=i:continue
   if b.get(c,0)not in(o,O):continue
   if b.get(t_,0)!=0:continue
   def d(b,p,pa):
    for f2,t2,c2 in J[t]:
     if f2!=p:continue
     if b.get(c2,0)not in(o,O):continue
     if b.get(t2,0)!=0:continue
     nb=b.copy();nb[f2]=0;nb[c2]=0;pr=0
     if t==0:tr=int(I[t2][1])-1;pr=(s=='b'and tr==7)or(s!='b'and tr==0)
     if pr:nb[t2]=M;C.append((''.join([I[x[0]]for x in pa]+[I[t2]]),[x[2]for x in pa]+[c2]))
     else:nb[t2]=v;d(nb,t2,pa+[(f2,t2,c2)])
   d(b.copy(),t_,[(f,t_,c)])
 if C:return C
 for i,v in b.items():
  if v not in(m,M):continue
  t=0 if v==m else 2
  for f,t_ in T[t]:
   if f!=i:continue
   if b.get(t_,0)!=0:continue
   Q.append((I[f]+I[t_],[]))
 return Q
def M(b,mv,s):
 p=[mv[i:i+2]for i in range(0,len(mv),2)];f=S[p[0]];v=b[f];nb=b.copy();nb[f]=0;c=0
 for j in range(1,len(p)):
  t=S[p[j]]
  if abs(int(p[j][1])-int(p[j-1][1]))==2:mf=(F.index(p[j-1][0])+F.index(p[j][0]))//2;mr=(int(p[j-1][1])+int(p[j][1]))//2;nb[S[F[mf]+str(mr)]]=0;c+=1
  if j==len(p)-1 and abs(v)==1:tr=int(p[j][1])-1
  if(s=='b'and tr==7)or(s!='b'and tr==0):v=M
  nb[t]=v
 return nb,'w'if s=='b'else'b',c
def e(b,s):
 B=1 if s=='b'else-1;sc=0
 for i,v in b.items():
  if v==1:sc+=100+i//4*4
  elif v==2:sc+=130
  elif v==-1:sc-=100+(31-i)//4*4
  elif v==-2:sc-=130
 sc+=(len(g(b,s))-len(g(b,'w'if s=='b'else'b')))*2
 return sc if B==1 else -sc
N=0;L=9999;Kl={};H={}
def S_(b,s,d,a,be,pl=0):
 global N;N+=1
 if N>L:return e(b,s)
 M_=g(b,s)
 if not M_:return-10000+pl
 M_.sort(key=lambda x:(len(x[1])>0,H.get(x[0],0)),reverse=True);bs=-10000
 for mv,cp in M_:
  nb,ns,_=M(b,mv,s);sc=-S_(nb,ns,d-1,-be,-a,pl+1)
  if sc>bs:bs=sc
  if sc>a:a=sc
  if a>=be:
   if d not in Kl:Kl[d]=[]
   if mv not in Kl[d]:Kl[d].insert(0,mv)
   if len(Kl[d])>2:Kl[d].pop()
   H[mv]=H.get(mv,0)+d*d;break
 return bs
def C(b,s,Lm):
 global N,L,Kl,H;N=0;Kl={};H={};Le=set(Lm)
 if len(Lm)==1:return Lm[0]
 bm=Lm[0]
 for d in range(1,20):
  if N>=L:break
  a,be=-10000,10000
  for mv,cp in g(b,s):
   if mv not in Le:continue
   nb,ns,_=M(b,mv,s);sc=-S_(nb,ns,d-1,-be,-a)
   if sc>a:a=sc;bm=mv
   if a>=be:break
 return bm
def P_(p,b):
 r=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r)as x:return json.load(x)
 except E.HTTPError as x:sys.exit(f"{p}: HTTP {x.code} {x.read().decode(errors='replace')}")
while 1:
 g=P_("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":b,s,pl=p(g["position"]);mv=C(b,s,g["legal_moves"]);g=P_("/move",{"game":g["game"],"move":mv})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)