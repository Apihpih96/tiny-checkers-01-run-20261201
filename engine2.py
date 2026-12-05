#!/usr/bin/env python3
"""Compact checkers engine - designed for minification to <4096 bytes."""

import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL")or sys.exit()
S=int(os.environ.get("MAKEFUN_TRIAL_SEED","0"))
def R():
    global S;S=(S*1103515245+12345)&0x7fffffff;return S
F="abcdefgh";R8="12345678"
def N(i):
    r=i//4;f=(i%4)*2+r%2
    return F[f]+R8[r]
# neighbors: NW,NE,SW,SE for each of 32 squares
A=[[-1,-1,4,5],[-1,-1,5,6],[-1,-1,6,7],[-1,-1,7,-1],
   [0,1,8,9],[1,2,9,10],[2,3,10,11],[3,-1,11,-1],
   [4,5,12,13],[5,6,13,14],[6,7,14,15],[7,-1,15,-1],
   [8,9,16,17],[9,10,17,18],[10,11,18,19],[11,-1,19,-1],
   [12,13,20,21],[13,14,21,22],[14,15,22,23],[15,-1,23,-1],
   [16,17,24,25],[17,18,25,26],[18,19,26,27],[19,-1,27,-1],
   [20,21,28,29],[21,22,29,30],[22,23,30,31],[23,-1,31,-1],
   [24,25,-1,-1],[25,26,-1,-1],[26,27,-1,-1],[27,-1,-1,-1]]
def P(s):
    b,t,n=s.split();return list(b),t,int(n)
def G(b,p):
    m,k,o,O=('b','B','w','W')if p=='b'else('w','W','b','B')
    D=(2,3)if p=='b'else(0,1);C=[];Q=[]
    for i,v in enumerate(b):
        if v==m:
            for d in D:
                M=A[i][d]
                if M!=-1 and b[M]in(o,O):
                    L=A[M][d]
                    if L!=-1 and b[L]=='.':C.append((i,M,L,d))
        elif v==k:
            for d in range(4):
                M=A[i][d]
                if M!=-1 and b[M]in(o,O):
                    L=A[M][d]
                    if L!=-1 and b[L]=='.':C.append((i,M,L,d))
    if C:
        def X(b,s,P,c):
            r=[];K=b[s]in'KQ';d=range(4)if K else D;f=0
            for d in d:
                M=A[P[-1]][d]
                if M!=-1 and b[M]in(o,O)and M not in c:
                    L=A[M][d]
                    if L!=-1 and b[L]=='.':
                        f=1;B=b[:];B[P[-1]]='.';B[M]='.'
                        if b[s]==m and((p=='b'and L>=28)or(p=='w'and L<=3)):B[L]=k;r+=[(P+[L],c+[M])]
                        else:B[L]=b[s];r+=X(B,s,P+[L],c+[M])
            if not f:r+=[(P,c)]
            return r
        M=[]
        for s,mm,l,d in C:
            B=b[:];B[s]='.';B[mm]='.'
            if b[s]==m and((p=='b'and l>=28)or(p=='w'and l<=3)):B[l]=k;M+=[([s,l],[mm])]
            else:B[l]=b[s];M+=X(B,s,[s,l],[mm])
        M.sort(key=lambda x:(-len(x[1]),R()))
        return[''.join(N(i)for i in p)for p,_ in M]
    for i,v in enumerate(b):
        if v==m:
            for d in D:
                t=A[i][d]
                if t!=-1 and b[t]=='.':Q.append((i,t))
        elif v==k:
            for d in range(4):
                t=A[i][d]
                if t!=-1 and b[t]=='.':Q.append((i,t))
    Q.sort(key=lambda x:(not((b[x[0]]==m and((p=='b'and x[1]//4==7)or(p=='w'and x[1]//4==0))),b[x[0]]in'KQ',R()))
    return[''.join(N(i)for i in q)for q in Q]
def E(b,p):
    m,k,o,O=('b','B','w','W')if p=='b'else('w','W','b','B');s=0
    for i,v in enumerate(b):
        if v==m:s+=100;r=i//4;s+=(5if(p=='b'and r==0)or(p=='w'and r==7)else(10if(p=='b'and r>=5)or(p=='w'and r<=2)else 0))
        elif v==k:s+=150;r=i//4;f=(i%4)*2+r%2;s+=5if 2<=r<=5 and 2<=f<=5 else 0
        elif v==o:s-=100;r=i//4;s-=(5if(p=='b'and r==7)or(p=='w'and r==0)else(10if(p=='b'and r<=2)or(p=='w'and r>=5)else 0))
        elif v==O:s-=150;r=i//4;f=(i%4)*2+r%2;s-=5if 2<=r<=5 and 2<=f<=5 else 0
    s+=(sum(1for v in b if v in(m,k))-sum(1for v in b if v in(o,O)))*2
    return s
T={};N=0;L=50000
def S(b,p,d,a,B):
    global N
    N+=1
    if N>=L:return E(b,p),None
    M=G(b,p)
    if not M:return -10000-d,None
    if d==0:return E(b,p),None
    bM=None;bS=-100000
    for m in M:
        b2=b[:];P=b2;pc=P[next(i for i,v in enumerate(b)if v==b[0])];pass
    # Apply move inline
    for m in M:
        b2=b[:];p2='w'if p=='b'else'b'
        path=[m[i:i+2]for i in range(0,len(m),2)]
        idx=[next(i for i in range(32)if N(i)==s)for s in path]
        pc=b2[idx[0]];b2[idx[0]]='.';k='B'if p=='b'else'W';opp='wW'if p=='b'else'bB'
        for j in range(1,len(idx)):
            if len(idx)>2:mid=next(i for i in range(32)if A[i][0]!=-1 and abs(i-idx[j-1])<5 and abs(i-idx[j])<5)
            if j==len(idx)-1:
                r=idx[j]//4
                b2[idx[j]]=k if pc in'bw'and((p=='b'and r==7)or(p=='w'and r==0))else pc
        sc,_=S(b2,p2,d-1,-B,-a);sc=-sc
        if sc>bS:bS=sc;bM=m;a=max(a,sc)
        if a>=B:break
    return bS,bM
def C(b,p,lm):
    global N,L
    if len(lm)==1:return lm[0]
    N=0;bM=lm[0]
    for d in range(1,50):
        if N>=L:break
        sc,m=S(b,p,d,-100000,100000)
        if m:bM=m
        if abs(sc)>9000:break
    return bM
def H(p,b):
    try:
        with urllib.request.urlopen(urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={'content-type':'application/json'}))as r:return json.load(r)
    except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code} {e.read().decode(errors='replace')}")
while 1:
    g=H("/game",{})
    if g["status"]=="done":break
    while g["status"]=="your_move":
        b,p,_=P(g["position"]);m=C(b,p,g["legal_moves"]);g=H("/move",{"game":g["game"],"move":m})
    print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)