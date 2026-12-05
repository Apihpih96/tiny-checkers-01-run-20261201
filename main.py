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
  if 0<=nr<8 and 0<=nf<8:
   nidx=nr*4+(nf-nr%2)//2;T[i]+=[(nidx,dr,df)]
  if 0<=jr<8 and 0<=jf<8:
   jidx=jr*4+(jf-jr%2)//2;mid=(r+dr)*4+((f+df)-(r+dr)%2)//2;J[i]+=[(jidx,mid,dr,df)]
P={28,29,30,31};Q={0,1,2,3}
def p(z):
 b,s=z.split()[:2];return list(b),s
def g(b,s):
 pm='b'if s=='b'else'w';pk=pm.upper();op=('w','W')if s=='b'else('b','B');R=P if s=='b'else Q;c=[]
 for i,pc in enumerate(b):
  if pc in(pm,pk):
   for l,jm,dr,df in J[i]:
    if b[l]=='.'and b[jm]in op:
     if pc==pm:
      if(s=='b'and dr==1)or(s=='w'and dr==-1):c+=[(i,l,jm,pc)]
     else:c+=[(i,l,jm,pc)]
 if c:
  r=[]
  for fr,to,jm,pc in c:
   B=b[:];B[fr]='.';B[jm]='.';B[to]=pc
   st=[([(fr,to,jm)],B,to,pc)]
   while st:
    pa,B,li,pc=st.pop()
    M=0
    for L,K,dr,df in J[li]:
     if B[L]=='.'and B[K]in op:
      if pc in(pm,pk):
       if(pc==pm and((s=='b'and dr==1)or(s=='w'and dr==-1)))or pc==pk:
        M=1;B2=B[:];B2[li]='.';B2[K]='.';B2[L]=pc;st.append((pa+[(li,L,K)],B2,L,pc))
    if not M:
     fp=pc
     if li in R and pc in(pm,pk):fp=pc.upper()
     r+=[(pa,fp,li)]
  return r
 M=[]
 for i,pc in enumerate(b):
  if pc in(pm,pk):
   for l,dr,df in T[i]:
    if b[l]=='.':
     if pc==pm:
      if(s=='b'and dr==1)or(s=='w'and dr==-1):M+=[(i,l,pc)]
     else:M+=[(i,l,pc)]
 return[(m,)for m in M]
def a(b,mv,fp,fs,s):
 B=b[:]
 if len(mv)==3 and isinstance(mv[2],str):
  f,t,_=mv;p=B[f];B[f]='.';B[t]=p
 else:
  f,t,_=mv[0];p=B[f];B[f]='.'
  for _,l,j in mv:B[j]='.';B[l]=p
 B[fs]=fp;return B,'w'if s=='b'else'b'
def e(b,s):
 pm='b'if s=='b'else'w';pk=pm.upper();op=('w','W')if s=='b'else('b','B');v=0
 for i,pc in enumerate(b):
  if pc==pm:v+=100
  elif pc==pk:v+=130
  elif pc==op[0]:v-=100
  elif pc==op[1]:v-=130
  r=i//4;c=(i%4)*2+r%2
  if pc==pm:v+=r if s=='b'else 7-r
  elif pc==pk:v+=3-abs(c-3.5)-abs(r-3.5)
  elif pc==op[0]:v-=(7-r if s=='b'else r)
  elif pc==op[1]:v-=(3-abs(c-3.5)-abs(r-3.5))
 return v
def n(b,s,d,A,B,N,c):
 c[0]+=1
 if c[0]>=N:return e(b,s),None
 M=g(b,s)
 if not M:return-1e4,None
 if d==0:return e(b,s),M[0]
 bS=-1e4;bM=M[0]
 for mv in M:
  if len(mv)==1:ms,fp,fs=mv[0],mv[0][2],mv[0][1]
  else:ms,fp,fs=mv[0],mv[1],mv[2]
  B2,s2=a(b,ms,fp,fs,s);s2=-n(B2,s2,d-1,-B,-A,N,c)[0]
  if s2>bS:bS=s2;bM=mv;A=max(A,s2)
  if A>=B:break
 return bS,bM
def t(mv):
 if not mv:return""
 if len(mv)==1 and isinstance(mv[0],tuple)and len(mv[0])==3 and isinstance(mv[0][2],str):return I[mv[0][0]]+I[mv[0][1]]
 p=[I[mv[0][0][0]]]
 for _,l,_ in mv[0]:p+=I[l],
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
  b,s=p(G["position"])
  bm=None
  for d in range(1,20):
   c=[0];_,mv=n(b,s,d,-1e4,1e4,N,c)
   if not mv:break
   ms=t(mv)
   if ms in G["legal_moves"]:bm=ms
   else:bm=G["legal_moves"][0];break
   if c[0]>=N:break
  G=U(("/move",{"game":G["game"],"move":bm or G["legal_moves"][0]}))
 print(f"game {G['game']}: {G['outcome']} by {G['reason']}",file=sys.stderr)
print(f"done: {G.get('wins')} won, {G.get('draws')} drawn, {G.get('losses')} lost",file=sys.stderr)