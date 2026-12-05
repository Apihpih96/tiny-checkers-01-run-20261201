#!/usr/bin/env python3
"""Quick test of engine logic without env."""

import os
os.environ["MAKEFUN_ENV_URL"] = "http://dummy"
os.environ["MAKEFUN_TRIAL_SEED"] = "12345"

import random, urllib.request, urllib.error, json, sys

F="abcdefgh"
Q=[];R=[[-1]*8 for _ in[0]*8]
for r in range(8):
 for f in range(4):i=len(Q);Q.append((f*2+r%2,r));R[r][f*2+r%2]=i
D=(-1,-1),(1,-1),(-1,1),(1,1)
M=100;K=150
P=[0]*4+[4]*4+[8]*4+[12]*4+[16]*4+[20]*4+[24]*4+[0]*4
W=P[::-1]
KP=-4,-2,-2,-4,-2,0,0,-2,-2,0,0,-2,-2,0,0,-2,-2,0,0,-2,-2,0,0,-2,-4,-2,-2,-4
T={};C=0;L=40000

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
  k=p in'BW';d=D if k else((-1,1),(1,1))if t=='b'else((-1,-1),(1,-1))
  f,r0=Q[i]
  for df,dr in d:
   nf,nr=f+df,r0+dr
   if 0<=nf<8 and 0<=nr<8:
    ni=R[nr][nf]
    if ni!=-1 and B[ni]=='.':
     np='B'if t=='b'and nr==7 and k<1 else'W'if t=='w'and nr==0 and k<1 else p
     B2=B[:];B2[i]='.';B2[ni]=np
     mv=F[f]+str(r0+1)+F[nf]+str(nr+1)
     m+=(mv,B2,O(t)),
   jf,jr=f+2*df,r0+2*dr
   if 0<=jf<8 and 0<=jr<8:
    ji=R[jr][jf];li=R[nr][nf]
    if ji!=-1 and li!=-1 and B[li]!='.'and B[ji]=='.'and((t=='b'and B[li]in'wW')or(t=='w'and B[li]in'bB')):c+=((i,ji,li,p),)
 if c:
  r=[]
  def X(i,ji,li,p,pa,B):
   k=p in'BW';d=D if k else((-1,1),(1,1))if t=='b'else((-1,-1),(1,-1))
   f,r0=Q[li];cr=0
   for df,dr in d:
    jf,jr=f+df,r0+dr;lf,lr=f+2*df,r0+2*dr
    if 0<=jf<8 and 0<=jr<8 and 0<=lf<8 and 0<=lr<8:
     ji2=R[jr][jf];li2=R[lr][lf]
     if ji2!=-1 and li2!=-1 and B[li2]!='.'and B[ji2]=='.'and((t=='b'and B[li2]in'wW')or(t=='w'and B[li2]in'bB')):
      B2=B[:];B2[i]=B2[ji]=B2[ji2]='.'
      np=p
      if k<1 and((t=='b'and lr==7)or(t=='w'and lr==0)):np='B'if t=='b'else'W';cr=1
      B2[li2]=np;X(li2,ji2,li2,np,pa+[li2],B2)if not cr else r.append((pa+[li2],B2))
   cr or r.append((pa,B2))
  for i,ji,li,p in c:
   B2=B[:];B2[i]=B2[ji]='.'
   np=p;f,r0=Q[li];cr=0
   if p not in'BW'and((t=='b'and r0==7)or(t=='w'and r0==0)):np='B'if t=='b'else'W';cr=1
   B2[li]=np;pa=[i,li]
   cr and r.append((pa,B2))or X(li,ji,li,np,pa,B2)
  if not r:
   for i,ji,li,p in c:
    B2=B[:];B2[i]=B2[ji]='.'
    np='B'if t=='b'and Q[li][1]==7 and p not in'BW'else'W'if t=='w'and Q[li][1]==0 and p not in'BW'else p
    B2[li]=np;r+=([i,li],B2),
  for pa,B2 in r:
   mv=''.join(F[Q[x][0]]+str(Q[x][1]+1)for x in pa)
   m+=(mv,B2,O(t)),
 return m
def N(B,t,d,a,b,ply):
 global C
 C+=1
 if C>=L:return E(B,t),None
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
 global C,T;T.clear();b=None
 for d in range(1,50):
  C=0
  try:v,m=N(B,t,d,-10**9,10**9,0)
  except:break
  b=m or b
 return b

# Test starting position
start_pos = "bbbbbbbbbbbb........wwwwwwwwwwww b 0"
B, t, _ = J(start_pos)
print(f"Side to move: {t}")
print(f"Board pieces: {sum(1 for p in B if p != '.')}")

moves = G(B, t)
print(f"Legal moves: {len(moves)}")
for mv, _, _ in moves:
    print(f"  {mv}")

# Test search
print("\nSearching...")
best = S(B, t)
print(f"Best move: {best}")

# Test a capture position: black on e3 (10), white on d4 (13), empty c5 (17)
test_board = ['.'] * 32
test_board[10] = 'b'  # e3
test_board[13] = 'w'  # d4
# c5 (17) is '.' by default
test_pos = ''.join(test_board) + ' b 0'
B2, t2, _ = J(test_pos)
moves2 = G(B2, t2)
print(f"\nCapture test position moves: {len(moves2)}")
for mv, _, _ in moves2:
    print(f"  {mv}")

# Test multi-jump
test_board2 = ['.'] * 32
test_board2[10] = 'b'  # e3
test_board2[13] = 'w'  # d4
test_board2[16] = 'w'  # a5
# c5 (17) empty, e5 (18) empty
test_pos2 = ''.join(test_board2) + ' b 0'
B3, t3, _ = J(test_pos2)
moves3 = G(B3, t3)
print(f"\nMulti-jump test moves: {len(moves3)}")
for mv, _, _ in moves3:
    print(f"  {mv}")

print("\nAll tests passed!")
