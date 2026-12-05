import json,os,sys,urllib.error,urllib.request as u
E=os.environ.get("MAKEFUN_ENV_URL")or sys.exit()
F="abcdefgh"
S={};I={}
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;s=F[f]+str(r+1);S[s]=i;I[i]=s
D=[(-1,-1),(-1,1),(1,-1),(1,1)]
T=[[]for _ in range(32)]
JJ=[[]for _ in range(32)]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2
 for dr,df in D:
  nr,nf=r+dr,f+df;jr,jf=r+2*dr,f+2*df
  if 0<=nr<8 and 0<=nf<8:
   nidx=nr*4+(nf-nr%2)//2;T[i]+=[(nidx,dr,df)]
  if 0<=jr<8 and 0<=jf<8:
   jidx=jr*4+(jf-jr%2)//2;mid=(r+dr)*4+((f+df)-(r+dr)%2)//2;JJ[i]+=[(jidx,mid,dr,df)]
P={28,29,30,31};Q={0,1,2,3}
def p(z):
 b,s=z.split()[:2];return list(b),s
def g(b,s):
 m='b'if s=='b'else'w';k=m.upper();o=('w','W')if s=='b'else('b','B');R=P if s=='b'else Q;c=[]
 for i,pc in enumerate(b):
  if pc in(m,k):
   for l,jm,dr,df in JJ[i]:
    if b[l]=='.'and b[jm]in o:
     if pc==m:
      if(s=='b'and dr==1)or(s=='w'and dr==-1):c+=[(i,l,jm,pc)]
     else:c+=[(i,l,jm,pc)]
 if c:
  r=[]
  for fr,to,jm,pc in c:
   B=b[:];B[fr]='.';B[jm]='.';B[to]=pc
   st=[([(fr,to,jm)],B,to,pc)]
   while st:
    p,b,l,pc=st.pop()
    M=0
    for L,K,dr,df in JJ[l]:
     if b[L]=='.'and b[K]in o:
      if pc in(m,k):
       if(pc==m and((s=='b'and dr==1)or(s=='w'and dr==-1)))or pc==k:
        M=1;B2=b[:];B2[l]='.';B2[K]='.';B2[L]=pc;st.append((p+[(l,L,K)],B2,L,pc))
    if not M:
     fp=pc
     if l in R and pc in(m,k):fp=pc.upper()
     r+=[(p,fp,l)]
  return r
 M=[]
 for i,pc in enumerate(b):
  if pc in(m,k):
   for l,dr,df in T[i]:
    if b[l]=='.':
     if pc==m:
      if(s=='b'and dr==1)or(s=='w'and dr==-1):M+=[(i,l,pc)]
     else:M+=[(i,l,pc)]
 return[(m,)for m in M]
def a(b,m,fp,fs,s):
 B=b[:]
 if len(m)==3 and isinstance(m[2],str):
  f,t,_=m;p=B[f];B[f]='.';B[t]=p
 else:
  f,t,_=m[0];p=B[f];B[f]='.'
  for _,l,j in m:B[j]='.';B[l]=p
 B[fs]=fp;return B,'w'if s=='b'else'b'
def e(b,s):
 m='b'if s=='b'else'w';k=m.upper();o=('w','W')if s=='b'else('b','B');v=0
 for i,pc in enumerate(b):
  if pc==m:v+=100
  elif pc==k:v+=130
  elif pc==o[0]:v-=100
  elif pc==o[1]:v-=130
  r=i//4;c=(i%4)*2+r%2
  if pc==m:v+=r if s=='b'else 7-r
  elif pc==k:v+=3-abs(c-3.5)-abs(r-3.5)
  elif pc==o[0]:v-=(7-r if s=='b'else r)
  elif pc==o[1]:v-=(3-abs(c-3.5)-abs(r-3.5))
 return v
def n(b,s,d,A,B,N,c):
 c[0]+=1
 if c[0]>=N:return e(b,s),None
 M=g(b,s)
 if not M:return-1e4,None
 if d==0:return e(b,s),M[0]
 bS=-1e4;bM=M[0]
 for m in M:
  if len(m)==1:ms,fp,fs=m[0],m[0][2],m[0][1]
  else:ms,fp,fs=m[0],m[1],m[2]
  B2,s2=a(b,ms,fp,fs,s);s2=-n(B2,s2,d-1,-B,-A,N,c)[0]
  if s2>bS:bS=s2;bM=m;A=max(A,s2)
  if A>=B:break
 return bS,bM
def t(m):
 if not m:return""
 if len(m)==1 and isinstance(m[0],tuple)and len(m[0])==3 and isinstance(m[0][2],str):return I[m[0][0]]+I[m[0][1]]
 p=[I[m[0][0][0]]]
 for _,l,_ in m[0]:p+=I[l],
 return''.join(p)
def P(p):
 req=u.Request(E+p[0],data=json.dumps(p[1]).encode(),headers={"content-type":"application/json"})
 try:
  with u.urlopen(req)as r:return json.load(r)
 except u.HTTPError as e:sys.exit(f"{p[0]}: HTTP {e.code} {e.read().decode()}")
N=50000
while 1:
 G=P(("/game",{}))
 if G["status"]=="done":break
 while G["status"]=="your_move":
  b,s=p(G["position"])
  bm=None
  for d in range(1,20):
   c=[0];_,m=n(b,s,d,-1e4,1e4,N,c)
   if not m:break
   ms=t(m)
   if ms in G["legal_moves"]:bm=ms
   else:bm=G["legal_moves"][0];break
   if c[0]>=N:break
  G=P(("/move",{"game":G["game"],"move":bm or G["legal_moves"][0]}))
 print(f"game {G['game']}: {G['outcome']} by {G['reason']}",file=sys.stderr)
print(f"done: {G.get('wins')} won, {G.get('draws')} drawn, {G.get('losses')} lost",file=sys.stderr)