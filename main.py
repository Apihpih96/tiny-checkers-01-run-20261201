import json,os,sys,urllib.request as u,urllib.error as e
U=os.environ.get("MAKEFUN_ENV_URL")or sys.exit()
F="abcdefgh"
T=[(i%4)*2+(i//4)%2for i in range(32)]
R=[i//4for i in range(32)]
P=[[-1]*4for _ in[0]*32]
J=[[-1]*4for _ in[0]*32]
for i in range(32):
 r=R[i];f=T[i]
 for d,(a,b)in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):
  n=r+a;m=f+b
  if 0<=n<8and 0<=m<8:P[i][d]=n*4+(m>>1);o=n+a;p=m+b
  if 0<=o<8and 0<=p<8:J[i][d]=o*4+(p>>1)
D=lambda p:(0,3)if p&2else((0,1)if p==1else(2,3))
C={1:7,2:0}
M=[0,4,8,12,16,20,24,28]*4
N=[6,8,10,12,14,16,18,20]*4
B={1:{0,2,4,6},2:{25,27,29,31}}
Y={'.':0,'b':1,'B':3,'w':2,'W':4}
def Z(t):
 p=t.split();return[Y[c]for c in p[0]],1if p[1]=='b'else 2,int(p[2])
def Q(i):return F[T[i]]+str(R[i]+1)
def G(b,s):
 q=[]
 for i in range(32):
  p=b[i]
  if not p or(p&1)!=(s&1):continue
  u,v=D(p);k=p&2
  for d in range(u,v+1):
   m=P[i][d];l=J[i][d]
   if m==-1or l==-1or not b[m]or(b[m]&1)==(s&1)or b[l]:continue
   def A(x,y):
    b[x]=0;b[y]=0;b[l]=p;z=not k and R[l]==C[s]
    if z:b[l]=p|2
    w=1
    for d in range(u,v+1):
     m2=P[l][d];l2=J[l][d]
     if m2!=-1and l2!=-1and b[m2]and(b[m2]&1)!=(s&1)and not b[l2]:A(l,l2);w=0
    if w:q.append(x+[l])
    if z:b[l]=p
    b[l]=b[x];b[x]=p;b[y]=0
   A(i,l)
 if q:return q
 for i in range(32):
  p=b[i]
  if not p or(p&1)!=(s&1):continue
  u,v=D(p)
  for d in range(u,v+1):
   l=P[i][d]
   if l!=-1and not b[l]:
    n=p
    if not(p&2)and R[l]==C[s]:n=p|2
    q.append([i,l,n])
 return q
def E(b,s):
 v=m=k=o=O=0;b1=b2=0
 for i in range(32):
  p=b[i]
  if not p:continue
  c=p&1;k3=p&2
  if c==(s&1):
   if k3:k+=1;v+=130+N[i]
   else:m+=1;v+=100+M[i];b1+=i in B[s]
  else:
   if k3:O+=1;v-=130+N[31-i]
   else:o+=1;v-=100+M[31-i];b2+=i in B[3-s]
 v+=(b1-b2)*10
 if m+k>o+O:
  for i in range(32):
   p=b[i]
   if p==1:v+=R[i]*2
   elif p==2:v+=(7-R[i])*2
 return v
def O(m,b,s,d):
 r=[]
 for x in m:
  sc=0
  if len(x)>2:
   v=0
   for i in range(len(x)-1):
    f,t=x[i],x[i+1];a=(R[t]-R[f])//2;b1=(T[t]-T[f])//2;mid=(R[f]+a)*4+((T[f]+b1)>>1)
    if b[mid]:v+=1
   sc=1e4+v*100
   p=b[x[0]]
   if not(p&2)and R[x[-1]]==C[s]:sc+=500
  else:
   sc=100;f,t=x[0],x[1]
   if d<64:
    if x==Kl[d][0]:sc+=900
    elif x==Kl[d][1]:sc+=800
  r.append((sc,x))
 r.sort(reverse=True);return[x for _,x in r]
Nd=0;L=5e4;Kl=[[0,0]for _ in[0]*64]
def U(b,m):
 if len(m)==3:f,t,n=m;p=b[f];b[f]=0;b[t]=n;return[],p!=n
 c=[];p=b[m[0]];k=p&2
 for i in range(len(m)-1):
  f,t=m[i],m[i+1];a=(R[t]-R[f])//2;b1=(T[t]-T[f])//2;mid=(R[f]+a)*4+((T[f]+b1)>>1)
  c.append((mid,b[mid]));b[mid]=0
 b[m[0]]=0;n=p
 if not k and R[m[-1]]==C[p&1]:n=p|2
 b[m[-1]]=n;return c,p!=n
def V(b,m,c,p):
 if len(m)==3:f,t,_=m;q=b[t];b[t]=0;b[f]=q&1if p else q;return
 q=b[m[-1]];b[m[-1]]=0;b[m[0]]=q&1if p else q
 for s,v in c:b[s]=v
def A(b,s,d,a,B):
 global Nd
 Nd+=1
 if Nd>=L:return E(b,s)
 m=G(b,s)
 if not m:return-1e5
 if d==0:return E(b,s)
 m=O(m,b,s,d)if d>2 else m;v=-1e5
 for x in m:
  c,p=U(b,x);s2=-A(b,3-s,d-1,-B,-a);V(b,x,c,p)
  if s2>v:v=s2
  if v>a:a=v
  if a>=B:
   if d<64and len(x)>2:
    if Kl[d][0]!=x:Kl[d][1]=Kl[d][0];Kl[d][0]=x
   break
 return v
def S(b,s):
 global Nd,Kl;Nd=0;Kl=[[0,0]for _ in[0]*64]
 m=G(b,s)
 if not m:return None
 if len(m)==1:return m[0]
 bm=m[0];bs=-1e5
 for d in range(1,64):
  if Nd>=L:break
  a,b1=-1e5,1e5
  for x in O(m,b,s,d):
   c,p=U(b,x);s2=-A(b,3-s,d-1,-b1,-a);V(b,x,c,p)
   if s2>bs:bs=s2;bm=x
   if s2>a:a=s2
   if a>=b1:break
 return bm
def H(p,b):
 try:
  with u.urlopen(u.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"}))as x:return json.load(x)
 except e.HTTPError as x:sys.exit(f"{p}: HTTP {x.code} {x.read().decode(errors='replace')}")
while 1:
 g=H("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  b,s,q=Z(g["position"]);m=S(b,s);u=Q(m[0])+Q(m[-1])if len(m)==3else''.join(Q(x)for x in m)
  g=H("/move",{"game":g["game"],"move":u})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)