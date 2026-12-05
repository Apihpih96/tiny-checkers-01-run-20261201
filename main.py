import json,os,sys,urllib.error,urllib.request as u
E=os.environ.get("MAKEFUN_ENV_URL")or sys.exit()
F="abcdefgh"
S={};I={}
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;s=F[f]+str(r+1);S[s]=i;I[i]=s
D=[(-1,-1),(-1,1),(1,-1),(1,1)]
T=[[]for _ in range(32)]
J=[[]for _ in range(32)]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2
 for dr,df in D:
  nr,nf=r+dr,f+df;jr,jf=r+2*dr,f+2*df
  if 0<=nr<8 and 0<=nf<8:T[i]+=[(nr*4+(nf-nr%2)//2,dr,df)]
  if 0<=jr<8 and 0<=jf<8:J[i]+=[(jr*4+(jf-jr%2)//2,(r+dr)*4+((f+df)-(r+dr)%2)//2,dr,df)]
P={28,29,30,31};Q={0,1,2,3}
def p(z):b,s=z.split()[:2];return list(b),s
def g(b,s):
 m='b'if s=='b'else'w';k=m.upper();o=('w','W')if s=='b'else('b','B');R=P if s=='b'else Q;c=[]
 for i,p in enumerate(b):
  if p in(m,k):
   for l,j,d,df in J[i]:
    if b[l]=='.'and b[j]in o:
     if p==m:
      if(s=='b'and d==1)or(s=='w'and d==-1):c+=[(i,l,j,p)]
     else:c+=[(i,l,j,p)]
 if c:
  r=[]
  for f,t,j,p in c:
   B=b[:];B[f]='.';B[j]='.';B[t]=p
   st=[([(f,t,j)],B,t,p)]
   while st:
    pa,B,l,p=st.pop();f=0
    for L,K,d,df in J[l]:
     if B[L]=='.'and B[K]in o:
      if p in(m,k):
       if(p==m and((s=='b'and d==1)or(s=='w'and d==-1)))or p==k:
        f=1;B2=B[:];B2[l]='.';B2[K]='.';B2[L]=p;st.append((pa+[(l,L,K)],B2,L,p))
    if not f:
     fp=p
     if l in R and p in(m,k):fp=p.upper()
     r+=[(pa,fp,l)]
  return r
 M=[]
 for i,p in enumerate(b):
  if p in(m,k):
   for l,d,df in T[i]:
    if b[l]=='.':
     if p==m:
      if(s=='b'and d==1)or(s=='w'and d==-1):M+=[(i,l,p)]
     else:M+=[(i,l,p)]
 return[(x,)for x in M]
def a(b,m,fp,fs,s):
 B=b[:]
 if len(m)==3 and isinstance(m[2],str):f,t,_=m;p=B[f];B[f]='.';B[t]=p
 else:
  f,t,_=m[0];p=B[f];B[f]='.'
  for _,l,j in m:B[j]='.';B[l]=p
 B[fs]=fp;return B,'w'if s=='b'else'b'
def mk(m):
 if len(m)==1 and isinstance(m[0],tuple)and len(m[0])==3 and isinstance(m[0][2],str):return m[0][0],m[0][1]
 return m[0][0][0],m[0][-1][1]
def e(b,s):
 m='b'if s=='b'else'w';k=m.upper();o=('w','W')if s=='b'else('b','B');v=0
 for i,p in enumerate(b):
  if p=='.':continue
  r=i//4;c=(i%4)*2+r%2;Kv=int(10*(3-abs(c-3.5)-abs(r-3.5)))
  if p==m:v+=100+r*(1 if s=='b'else -1)
  elif p==k:v+=300+Kv
  elif p==o[0]:v-=100+r*(-1 if s=='b'else 1)
  elif p==o[1]:v-=300+Kv
 return v
def n(b,s,d,A,B,N,c):
 c[0]+=1
 if c[0]>=N:return e(b,s),None
 M=g(b,s)
 if not M:return-1e4,None
 if d==0:return e(b,s),M[0]
 m='b'if s=='b'else'w';k=m.upper();R=[]
 for x in M:
  f,t=mk(x);v=0
  if len(x)>1 or(len(x)==1 and not isinstance(x[0][2],str)):
   pt=len(x[0])if isinstance(x[0],list)else 1;v=10000+pt*100
   if x[1]in(k,k.lower()):v+=500
  else:
   if t in(P if s=='b'else Q)and b[f]==m:v+=500
  R.append((v,x))
 R.sort(key=lambda x:-x[0])
 bS=-1e4;bM=R[0][1]
 for _,x in R:
  if len(x)==1 and isinstance(x[0],tuple)and len(x[0])==3 and isinstance(x[0][2],str):ms,fp,fs=x[0],x[0][2],x[0][1]
  else:ms,fp,fs=x[0],x[1],x[2]
  B2,s2=a(b,ms,fp,fs,s);sc=-n(B2,s2,d-1,-B,-A,N,c)[0]
  if sc>bS:bS=sc;bM=x;A=max(A,sc)
  if A>=B:break
 return bS,bM
def t(m):
 if not m:return""
 if len(m)==1 and isinstance(m[0],tuple)and len(m[0])==3 and isinstance(m[0][2],str):return I[m[0][0]]+I[m[0][1]]
 p=[I[m[0][0][0]]]
 for _,l,_ in m[0]:p+=I[l],
 return''.join(p)
def U(p):
 req=u.Request(E+p[0],data=json.dumps(p[1]).encode(),headers={"content-type":"application/json"})
 try:
  with u.urlopen(req)as r:return json.load(r)
 except u.HTTPError as e:sys.exit(f"{p[0]}: HTTP {e.code} {e.read().decode()}")
N=50000
while 1:
 G=U(("/game",{}))
 if G["status"]=="done":break
 while G["status"]=="your_move":
  b,s=p(G["position"]);bM=None
  for d in range(1,20):
   c=[0];_,m=n(b,s,d,-1e4,1e4,N,c)
   if not m:break
   ms=t(m)
   if ms in G["legal_moves"]:bM=ms
   else:bM=G["legal_moves"][0];break
   if c[0]>=N:break
  G=U(("/move",{"game":G["game"],"move":bM or G["legal_moves"][0]}))
 print(f"game {G['game']}: {G['outcome']} by {G['reason']}",file=sys.stderr)
print(f"done: {G.get('wins')} won, {G.get('draws')} drawn, {G.get('losses')} lost",file=sys.stderr)