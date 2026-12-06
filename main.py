import json,os,sys,urllib.request,urllib.error
U=os.getenv("MAKEFUN_ENV_URL")or sys.exit()
F="abcdefgh"
def P(p,b):
 try:
  with urllib.request.urlopen(urllib.request.Request(U+p,json.dumps(b).encode(),{"content-type":"application/json"}))as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: {e.code} {e.read().decode()}")
def I(s):
 b,s,n=s.split()[0],s.split()[1],int(s.split()[2])if len(s.split())>2 else 0
 return list(b),s,n
def M(b,p):
 r=[]
 for i,c in enumerate(b):
  if c not in p:continue
  k=c=='B'or c=='W';d=1 if c in'bB'else-1
  Ds=((-1,d),(1,d))if not k else(-1,-1),(1,-1),(-1,1),(1,1)
  for D in Ds:
   f=(i%4)*2+(i//4)%2+D[0];R=i//4+D[1]
   if 0<=f<8 and 0<=R<8 and(f+R)%2==0:
    j=R*4+(f-R%2)//2
    if b[j]=='.':r.append((i,j,0))
    else:
     f2=(i%4)*2+(i//4)%2+2*D[0];R2=i//4+2*D[1]
     if 0<=f2<8 and 0<=R2<8 and(f2+R2)%2==0:
      j2=R2*4+(f2-R2%2)//2
      if b[j2]=='.'and b[j]in('wW'if c in'bB'else'bB'):r.append((i,j2,j))
 J=[m for m in r if m[2]]
 return J if J else[m for m in r if not m[2]]
def J(b,i,c):
 k=c=='B'or c=='W';d=1 if c in'bB'else-1
 Ds=((-1,-1),(1,-1),(-1,1),(1,1))if k else((-1,d),(1,d))
 r=[]
 for D in Ds:
  f=(i%4)*2+(i//4)%2+2*D[0];R=i//4+2*D[1]
  if 0<=f<8 and 0<=R<8 and(f+R)%2==0:
   j=R*4+(f-R%2)//2
   mf=(i%4)*2+(i//4)%2+D[0];mR=i//4+D[1]
   mi=mR*4+(mf-mR%2)//2
   if b[j]=='.'and b[mi]in('wW'if c in'bB'else'bB'):r.append((j,mi))
 return r
def E(b):
 v=0
 for i,c in enumerate(b):
  if c=='.':continue
  r=i//4;f=(i%4)*2+r%2
  if c=='b':v+=100+r*3+max(0,4-abs(f-3.5)-abs(r-3.5))+(10 if r==0else 0)
  elif c=='B':v+=150+max(0,4-abs(f-3.5)-abs(r-3.5))*2
  elif c=='w':v-=100+(7-r)*3+max(0,4-abs(f-3.5)-abs(r-3.5))+(10 if r==7else 0)
  else:v-=150+max(0,4-abs(f-3.5)-abs(r-3.5))*2
 return v
N=0;L=50000
def S(b,d,a,B,t):
 global N;N+=1
 if N>L:return E(b)*(1 if t else-1),None
 c=M(b,'bB'if t else'wW')
 if not c:return -1e4-d,None
 if d==0:return E(b)*(1 if t else-1),c[0]
 m=sorted(c,key=lambda x:(-x[2],-(x[1]in(0,1,2,3)if t else x[1]in(28,29,30,31)),x[0]))[:20]
 bM=None;bS=-1e9
 for i,j,k in m:
  B2=b[:];pc=B2[i];B2[j]=pc;B2[i]='.';B2[k]='.'if k else B2[k]
  if k:
   js=J(B2,j,pc)
   if js:
    bM2=None;bS2=-1e9
    for j2,k2 in js:
     B3=B2[:];B3[j2]=pc;B3[j]='.';B3[k2]='.'
     s,_=S(B3,d-1,-B,-a,t);s=-s
     if s>bS2:bS2=s;bM2=(i,j2,k2)
     if bS2>=B:break
    if bM2:bS=bS2;bM=bM2
   else:
    s,_=S(B2,d-1,-B,-a,not t);s=-s
    if s>bS:bS=s;bM=(i,j,k)
  else:
   s,_=S(B2,d-1,-B,-a,not t);s=-s
   if s>bS:bS=s;bM=(i,j,k)
  if bS>=B:break
 return bS,bM
def sq(i):return F[(i%4)*2+(i//4)%2]+str(i//4+1)
while 1:
 g=P("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  b,t,_=I(g["position"])
  c=M(b,'bB'if g["colour"]=='b'else'wW')
  if len(c)==1:m=g["legal_moves"][0]
  else:
   N=0;_,mv=S(b,6,-1e9,1e9,g["colour"]=='b')
   if not mv:m=g["legal_moves"][0]
   else:
    s,d=mv[0],mv[1];ms=sq(s)+sq(d)
    m=next((x for x in g["legal_moves"]if x.startswith(sq(s))and x.endswith(sq(d))),g["legal_moves"][0])
  g=P("/move",{"game":g["game"],"move":m})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)