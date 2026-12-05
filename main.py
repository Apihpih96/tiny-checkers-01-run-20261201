import json,os,sys,urllib.error,urllib.request as u
E=os.environ.get("MAKEFUN_ENV_URL")or sys.exit()
F="abcdefgh"
S={}
I={}
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;s=F[f]+str(r+1);S[s]=i;I[i]=s
D=[(-1,-1),(-1,1),(1,-1),(1,1)]
T=[[]for _ in range(32)]
J=[[]for _ in range(32)]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2
 for dr,df in D:
  nr,nf=r+dr,f+df;jr,jf=r+2*dr,f+2*df
  if 0<=nr<8 and 0<=nf<8 and(nr+nf)%2:
   nrk=nr;nfk=(nf-nr%2)//2;T[i]+=[(nrk*4+nfk,dr,df)]
  if 0<=jr<8 and 0<=jf<8 and(jr+jf)%2:
   jrk=jr;jfk=(jf-jr%2)//2;J[i]+=[(jrk*4+jfk,nrk*4+nfk,dr,df)]
P={28,29,30,31};Q={0,1,2,3}
def p(s):
 b,s=s.split()[:2];return list(b),s
def g(b,s):
 m='b'if s=='b'else'w';k=m.upper();o=('w','W')if s=='b'else('b','B');R=P if s=='b'else Q;c=[]
 for i,p in enumerate(b):
  if p in(m,k):
   for l,j,dr,df in J[i]:
    if b[l]=='.'and b[j]in o:
     if p==m:
      if(s=='b'and dr==1)or(s=='w'and dr==-1):c+=[(i,l,j,p)]
     else:c+=[(i,l,j,p)]
 if c:
  r=[]
  def x(p,b,l,pc):
   m=0
   for L,J,dr,df in J[l]:
    if b[L]=='.'and b[J]in o:
     if pc in(m,k):
      if(s=='b'and dr==1)or(s=='w'and dr==-1):m=1;B=b[:];B[l]='.';B[J]='.';B[L]=pc;x(p+[(l,L,J)],B,L,pc)
     else:m=1;B=b[:];B[l]='.';B[J]='.';B[L]=pc;x(p+[(l,L,J)],B,L,pc)
   if not m:
    fp=pc
    if l in R and pc in(m,k):fp=pc.upper()
    r+=[(p,fp,l)]
  for fr,to,jm,pc in c:
   B=b[:];B[fr]='.';B[jm]='.';B[to]=pc;x([(fr,to,jm)],B,to,pc)
  return r
 M=[]
 for i,p in enumerate(b):
  if p in(m,k):
   for l,dr,df in T[i]:
    if b[l]=='.':
     if p==m:
      if(s=='b'and dr==1)or(s=='w'and dr==-1):M+=[(i,l,p)]
     else:M+=[(i,l,p)]
 return[(m,)for m in M]
def a(b,m,fp,fs,s):
 B=b[:];f,t,_=m[0];p=B[f];B[f]='.'
 for _,l,j in m:B[j]='.';B[l]=p
 B[fs]=fp;return B,'w'if s=='b'else'b'
def e(b,s):
 m='b'if s=='b'else'w';k=m.upper();o=('w','W')if s=='b'else('b','B');v=0
 for i,p in enumerate(b):
  if p==m:v+=100
  elif p==k:v+=130
  elif p==o[0]:v-=100
  elif p==o[1]:v-=130
 return v
def n(b,s,d,A,B,N,c):
 c[0]+=1
 if c[0]>=N:return e(b,s),None
 M=g(b,s)
 if not M:return-1e4,None
 if d==0:return e(b,s),M[0]
 bS=-1e4;bM=M[0]
 for m in M:
  ms,fp,fs=m;B2,s2=a(b,ms,fp,fs,s);s2=-n(B2,s2,d-1,-B,-A,N,c)[0]
  if s2>bS:bS=s2;bM=m;A=max(A,s2)
  if A>=B:break
 return bS,bM
def t(m):
 if not m:return""
 p=[I[m[0][0]]]
 for _,l,_ in m:p+=I[l],
 return''.join(p)
def P(p):
 req=u.Request(E+p[0],data=json.dumps(p[1]).encode(),headers={"content-type":"application/json"})
 try:
  with u.urlopen(req)as r:return json.load(r)
 except u.HTTPError as e:sys.exit(f"{p[0]}: HTTP {e.code} {e.read().decode()}")
while 1:
 g=P(("/game",{}))
 if g["status"]=="done":break
 while g["status"]=="your_move":
  b,s=p(g["position"])
  N=50000;bm=None
  for d in range(1,20):
   c=[0];_,m=n(b,s,d,-1e4,1e4,N,c)
   if not m:break
   ms=t(m[0])
   if ms in g["legal_moves"]:bm=ms
   else:bm=g["legal_moves"][0];break
   if c[0]>=N:break
  g=P(("/move",{"game":g["game"],"move":bm or g["legal_moves"][0]}))
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)