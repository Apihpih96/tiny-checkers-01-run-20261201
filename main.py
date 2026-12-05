import json,os,sys,urllib.request as u,urllib.error,random
U=os.environ.get("MAKEFUN_ENV_URL")or sys.exit()
random.seed(int(os.environ.get("MAKEFUN_TRIAL_SEED","0")))
F="abcdefgh"
S=[];R=[[-1]*8 for _ in[0]*8]
for r in range(8):
 for f in range(4):i=len(S);S.append((f*2+r%2,r));R[r][f*2+r%2]=i
D=(-1,-1),(1,-1),(-1,1),(1,1)
M=100;K=150
P=[0]*4+[4]*4+[8]*4+[12]*4+[16]*4+[20]*4+[24]*4+[0]*4
W=P[::-1]
KP=-4,-2,-2,-4,-2,0,0,-2,-2,0,0,-2,-2,0,0,-2,-2,0,0,-2,-2,0,0,-2,-4,-2,-2,-4
T={};N=0;L=40000
def Z(p,s):return p in'BW'and KP[s]or(p=='b'and(s<28 and P[s]or 0)or(p=='w'and(s>3 and W[s]or 0))or 0)
O=lambda s:'wb'[s=='b']
def J(s):
 b=s.split();return list(b[0]),b[1],int(b[2])if len(b)>2 else 0
def E(B,t):
 s=u=v=0
 for i,p in enumerate(B):
  if p=='.':continue
  q=Z(p,i)+(K if p in'BW'else M)
  if p in'bB':
   if t=='b':s+=q;u+=1
   else:s-=q;v+=1
  else:
   if t=='w':s+=q;u+=1
   else:s-=q;v+=1
 if u>v and v<12:s+=(u-v)*(12-v)*5
 elif v>u and u<12:s-=(v-u)*(12-u)*5
 return s+random.random()*.01
def G(B,t):
 m=[];c=[]
 for i,p in enumerate(B):
  if p=='.'or(t=='b'and p not in'bB')or(t=='w'and p not in'wW'):continue
  k=p in'BW';d=D if k else((-1,-1),(1,-1))if t=='b'else((-1,1),(1,1))
  f,r=S[i]
  for df,dr in d:
   nf,nr=f+df,r+dr
   if 0<=nf<8 and 0<=nr<8:
    ni=R[nr][nf]
    if ni!=-1 and B[ni]=='.':
     np='B'if t=='b'and nr==0 and k<1 else'W'if t=='w'and nr==7 and k<1 else p
     m+=((i,ni,np),)
   jf,jr=f+2*df,r+2*dr
   if 0<=jf<8 and 0<=jr<8:
    ji=R[jr][jf];li=R[nr][nf]
    if ji!=-1 and li!=-1 and B[ji]!='.'and B[li]=='.'and((t=='b'and B[ji]in'wW')or(t=='w'and B[ji]in'bB')):c+=((i,ji,li,p),)
 if c:
  r=[]
  def X(i,ji,li,p,pa,B):
   k=p in'BW';d=D if k else((-1,-1),(1,-1))if t=='b'else((-1,1),(1,1))
   f,r=S[li]
   for df,dr in d:
    jf,jr=f+df,r+dr;lf,lr=f+2*df,r+2*dr
    if 0<=jf<8 and 0<=jr<8 and 0<=lf<8 and 0<=lr<8:
     ji2=R[jr][jf];li2=R[lr][lf]
     if ji2!=-1 and li2!=-1 and B[ji2]!='.'and B[li2]=='.'and((t=='b'and B[ji2]in'wW')or(t=='w'and B[ji2]in'bB')):
      B2=B[:];B2[i]=B2[ji]=B2[ji2]='.'
      np=p;cr=0
      if k<1 and((t=='b'and lr==0)or(t=='w'and lr==7)):np='B'if t=='b'else'W';cr=1
      B2[li2]=np;X(li2,ji2,li2,np,pa+[li2],B2)if not cr else r.append((pa+[li2],B2))
   cr or r.append((pa,B2))
  for i,ji,li,p in c:
   B2=B[:];B2[i]=B2[ji]='.'
   np=p;f,r=S[li];cr=0
   if p not in'BW'and((t=='b'and r==0)or(t=='w'and r==7)):np='B'if t=='b'else'W';cr=1
   B2[li]=np;pa=[i,li]
   cr and r.append((pa,B2))or X(li,ji,li,np,pa,B2)
  if not r:
   for i,ji,li,p in c:
    B2=B[:];B2[i]=B2[ji]='.'
    np='B'if t=='b'and S[li][1]==0 and p not in'BW'else'W'if t=='w'and S[li][1]==7 and p not in'BW'else p
    B2[li]=np;r+=([i,li],B2),
  for pa,B2 in r:
   mv=''.join(F[S[x][0]]+str(S[x][1]+1)for x in pa)
   m+=(mv,B2,O(t)),
 return m
def N(B,t,d,a,b,ply):
 global N
 N+=1
 if N>=L:return E(B,t),None
 k=(''.join(B),t,d)
 if k in T:
  v,de,m=T[k]
  if de>=d:return v,m
 M=G(B,t)
 if not M:return -100000-ply,None
 if len(M)==1 and d>0:v,_=N(M[0][1],M[0][2],d,a,b,ply+1);return -v,M[0][0]
 bv=-10**9;bm=M[0][0]
 for mv,B2,nt in sorted(M,key=lambda x:-E(x[1],x[2])):
  v,_=N(B2,nt,d-1,-b,-a,ply+1);v=-v
  if v>bv:bv=v;bm=mv
  if v>a:a=v
  if a>=b:break
 T[k]=(bv,d,bm);return bv,bm
def S(B,t):
 global N,T;T.clear();b=None
 for d in range(1,50):
  N=0
  try:v,m=N(B,t,d,-10**9,10**9,0)
  except:break
  b=m or b
 return b
while 1:
 try:g=json.loads(u.urlopen(u.Request(U+"/game",b"{}",{"content-type":"application/json"})).read())
 except:break
 if g["status"]=="done":break
 while g["status"]=="your_move":
  B,t,_=J(g["position"]);m=S(B,t)
  if m not in g["legal_moves"]:m=min(g["legal_moves"],key=lambda x:(-(len(x)//2-1),x[-1]!=('8'if t=='b'else'1')))
  g=json.loads(u.urlopen(u.Request(U+"/move",json.dumps({"game":g["game"],"move":m}).encode(),{"content-type":"application/json"})).read())
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
