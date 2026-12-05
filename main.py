import json,os,sys,urllib.request,urllib.error as E
U=os.getenv("MAKEFUN_ENV_URL")or sys.exit()
F="abcdefgh"
S=[(c,r)for r in range(8)for c in range(8)if not(r+c)%2]
I={f"{F[f]}{r+1}":i for i,(f,r)in enumerate(S)}
A=[f"{F[f]}{r+1}"for f,r in S]
D=[(-1,1),(1,1),(-1,-1),(1,-1)]
T=[[-1]*4 for _ in range(32)]
J=[[-1]*4 for _ in range(32)]
for i,(f,r)in enumerate(S):
 for d,(df,dr)in enumerate(D):
  nf,nr=f+df,r+dr;jf,jr=f+2*df,r+2*dr
  if 0<=nf<8 and 0<=nr<8 and not(nf+nr)%2:T[i][d]=I[f"{F[nf]}{nr+1}"]
  if 0<=jf<8 and 0<=jr<8 and not(jf+jr)%2:J[i][d]=I[f"{F[jf]}{jr+1}"]
PB={i for i,(_,r)in enumerate(S)if r==7}
PW={i for i,(_,r)in enumerate(S)if r==0}
H=100;K=300;V=[0]*32;W=[0]*32;NB=40000;N=0;KL=[["",""]for _ in range(20)];HI=[0]*32
for i,(f,r)in enumerate(S):a=r if r<4 else 7-r;V[i]=a;W[i]=6-abs(f*2-7)-abs(r*2-7)
def P(p):b,s,n=p.split();return list(b),s,int(n)
def G(b,s,d):
 m='b'if s=='b'else'w';Y=m.upper();o='w'if s=='b'else'b';O=o.upper();L=[];C=[]
 for i,p in enumerate(b):
  if p not in(m,Y):continue
  k=p==Y;R=range(4)if k else(0,1)if s=='b'else(2,3)
  for x in R:
   j=J[i][x]
   if j>=0 and b[j]=='.':
    t=T[i][x]
    if t>=0 and b[t]in(o,O):
     def f(q,P,c,B):
      z=0
      for y in(R if k else(0,1)if s=='b'else(2,3)):
       u=J[q][y]
       if u>=0 and B[u]=='.':
        v=T[q][y]
        if v>=0 and B[v]in(o,O):
         z=1;N=B[:];N[q]='.';N[v]='.';N[u]=p;f(u,P+[A[u]],c+1,N)
      if not z:
       P2=B[:]
       if(s=='b'and q in PB)or(s=='w'and q in PW):P2[q]=Y
       C.append(("".join(P),P2,c))
     B=b[:];B[i]='.';B[t]='.';B[j]=p;f(j,[A[i],A[j]],1,B)
 if C:C.sort(key=lambda x:(-x[2],x[0]));return[(x,y,o,0)for x,y,_ in C]
 M=[]
 for i,p in enumerate(b):
  if p not in(m,Y):continue
  k=p==Y;R=range(4)if k else(0,1)if s=='b'else(2,3)
  for x in R:
   t=T[i][x]
   if t>=0 and b[t]=='.':
    B=b[:];B[i]='.';pr=(s=='b'and t in PB)or(s=='w'and t in PW)
    if pr:B[t]=Y
    else:B[t]=p
    mv=A[i]+A[t];sc=HI[i]+(1000 if mv in KL[d]else 0)+(50 if pr else 0)
    M.append((mv,B,o,1,sc))
 M.sort(key=lambda x:-x[4])
 return[(x,y,z,w)for x,y,z,w,_ in M]+[(x,y,z,w)for x,y,z,w in C]
def E(b,s):
 m='b'if s=='b'else'w';Y=m.upper();o='w'if s=='b'else'b';O=o.upper();v=0;bk=0
 for i,p in enumerate(b):
  if p=='.':continue
  if p in(m,Y):
   if p==Y:x=K+W[i]
   else:x=H+V[i]*5+(i in PW)*20;bk+=i in PW
   v+=x
  else:
   if p==O:x=K+W[i]
   else:x=H+V[i]*5+(i in PB)*20;bk-=i in PB
   v-=x
 return v+bk*10
def S(b,s,d,a,be,n,pt=""):
 global N
 N+=1
 if N>NB or d==0 or n>=40:return E(b,s),0
 L=G(b,s,d)
 if not L:return-10000-d,0
 bm=L[0][0]
 for i,(mv,nb,ns,nn)in enumerate(L):
  if i==0:sc,_=S(nb,ns,d-1,-be,-a,nn,mv)
  else:
   sc,_=S(nb,ns,d-1,-a-1,-a,nn,"")
   if sc>a:sc,_=S(nb,ns,d-1,-be,-a,nn,mv)
  sc=-sc
  if sc>a:a=sc;bm=mv
  if a>=be:
   HI[I[mv[:2]]]+=d*d
   break
 if bm!=pt and pt:KL[d][1]=KL[d][0];KL[d][0]=bm
 return a,bm
def C(b,s,n,L):
 global N
 if len(L)==1:return L[0]
 ls=set(L);bm=L[0];pt=""
 for d in range(1,20):
  N=0;sc,m=S(b,s,d,-20000,20000,n,pt)
  if m in ls:bm=m;pt=m
  if N>=NB:break
 return bm
def R(p,b):
 r=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r)as x:return json.load(x)
 except E.HTTPError as e:sys.exit(f"{p}: HTTP {e.code} {e.read().decode()}")
while 1:
 g=R("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  b,s,n=P(g["position"]);m=C(b,s,n,g["legal_moves"]);g=R("/move",{"game":g["game"],"move":m})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)