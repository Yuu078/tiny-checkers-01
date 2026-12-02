import json,os,urllib.request as RQ
URL=os.environ["MAKEFUN_ENV_URL"]
FULL=(1<<32)-1
EV=OD=LF=RT=0
ADV=[];UP=[];DN=[]
for sq in range(32):
 rw,fl=sq//4,(sq%4)*2+(sq//4)%2
 if rw%2:OD|=1<<sq
 else:EV|=1<<sq
 if fl:LF|=1<<sq
 if fl<7:RT|=1<<sq
 ADV.append((0,2,4,7,11,16,22,0)[rw]+(3 if 2<=fl<=5 else 0))
SH=[lambda x:((x&EV&RT)<<4|(x&OD&RT)<<5)&FULL,lambda x:((x&EV&LF)<<3|(x&OD&LF)<<4)&FULL,lambda x:(x&EV&RT)>>4|(x&OD&RT)>>3,lambda x:(x&EV&LF)>>5|(x&OD&LF)>>4]
FB,FW,AK=SH[:2],SH[2:],SH
for sq in range(32):
 rw,fl=sq//4,(sq%4)*2+(sq//4)%2
 up=dn=0
 for r2 in range(8):
  for f2 in(fl-1,fl,fl+1):
   if 0<=f2<8 and(f2+r2)%2==0:
    bit=1<<(r2*4+f2//2)
    if r2>rw:up|=bit
    if r2<rw:dn|=bit
 UP.append(up);DN.append(dn)
def cap(bk,isk,dirs,foe,occ,path,taken,out):
 got=False
 for sh in dirs:
  mid=sh(bk)
  if mid&foe:
   land=sh(mid)
   if land and not land&occ:
    got=True;j=land.bit_length()-1
    if not isk and(land>>28 or land&15):out.append((path+[j],taken|mid))
    else:cap(land,isk,dirs,foe&~mid,occ&~mid,path+[j],taken|mid,out)
 if not got and taken:out.append((path,taken))
def moves(B,W,K,sd):
 me,en=(B,W)if sd>0 else(W,B)
 occ=B|W;free=~occ&FULL
 caps=[];quiet=[]
 x=me
 while x:
  b=x&-x;x^=b;i=b.bit_length()-1
  dirs=AK if K&b else(FB if sd>0 else FW)
  cap(b,K&b,dirs,en,occ,[i],0,caps)
  for sh in dirs:
   t=sh(b)
   if t&free:quiet.append(([i,t.bit_length()-1],0))
 return caps if caps else quiet
def play(B,W,K,sd,mv):
 path,taken=mv
 a,z=1<<path[0],1<<path[-1]
 if sd>0:B,W=B&~a|z,W&~taken
 else:B,W=B&~taken,W&~a|z
 K&=~taken
 if K&a:K=K&~a|z
 elif sd>0 and path[-1]>=28 or sd<0 and path[-1]<4:K|=z
 return B,W,K
def score(B,W,K):
 v=0
 for X,g in((B,1),(W,-1)):
  foes=(W if g>0 else B)&~K
  x=X
  while x:
   b=x&-x;x^=b;i=b.bit_length()-1
   fl=(i%4)*2+(i//4)%2
   if K&b:v+=g*(300+(4 if 2<=fl<=5 else 0))
   else:
    u=100+ADV[i if g>0 else 31-i]
    if not(UP[i]if g>0 else DN[i])&foes:u+=6+2*(i//4 if g>0 else 7-i//4)
    v+=g*u
 free=~(B|W)&FULL
 for X,g,fd in((B,1,FB),(W,-1,FW)):
  men,kgs=X&~K,X&K
  v+=g*2*((fd[0](men)|fd[1](men)|SH[0](kgs)|SH[1](kgs)|SH[2](kgs)|SH[3](kgs))&free).bit_count()
 return v
CACHE={};CNT=[0,0]
def neg(B,W,K,sd,dp,al,be,pl,nc,tt):
 if nc>=40 or tt>=400:return 0
 mvs=moves(B,W,K,sd)
 if not mvs:return-100000+pl
 if dp<=0 and not mvs[0][1]:return sd*score(B,W,K)
 CNT[0]+=1
 if CNT[0]>CNT[1]:raise TimeoutError
 key=(B,W,K,sd);h=CACHE.get(key);bm=h[3]if h else None
 if h and h[0]>=dp:
  if h[2]==0 or h[2]==1 and h[1]>=be or h[2]==2 and h[1]<=al:return h[1]
 mvs.sort(key=lambda m:(m==bm,m[1].bit_count(),(ADV[m[0][-1]]-ADV[m[0][0]])*sd),reverse=True)
 best,bt,a0=-10**9,None,al
 first=True
 for m in mvs:
  B2,W2,K2=play(B,W,K,sd,m)
  nd=dp if m[1] else dp-1;nn=0 if m[1] else nc+1
  if first:v=-neg(B2,W2,K2,-sd,nd,-be,-al,pl+1,nn,tt+1);first=False
  else:
   v=-neg(B2,W2,K2,-sd,nd,-al-1,-al,pl+1,nn,tt+1)
   if al<v<be:v=-neg(B2,W2,K2,-sd,nd,-be,-al,pl+1,nn,tt+1)
  if v>best:best,bt=v,m
  al=max(al,v)
  if al>=be:break
 CACHE[key]=(dp,best,0 if a0<best<be else(1 if best>a0 else 2),bt)
 return best
def pick(B,W,K,sd,nc,tt):
 mvs=moves(B,W,K,sd)
 if len(mvs)==1:return mvs[0]
 CNT[0],CNT[1]=0,9000 if(B|W).bit_count()<=12 else 4500
 CACHE.clear();best,dp=mvs[0],3
 while dp<=30:
  try:neg(B,W,K,sd,dp,-10**9,10**9,0,nc,tt)
  except TimeoutError:break
  h=CACHE.get((B,W,K,sd))
  if h and h[3]:best=h[3]
  dp+=1
 return best
def send(path,body):
 req=RQ.Request(URL+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with RQ.urlopen(req)as r:return json.load(r)
while True:
 g=send("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  f=g["position"].split()
  B=sum(1<<i for i,c in enumerate(f[0])if c in"bB")
  W=sum(1<<i for i,c in enumerate(f[0])if c in"wW")
  K=sum(1<<i for i,c in enumerate(f[0])if c.isupper())
  mv=pick(B,W,K,1 if f[1]=="b"else-1,int(f[2]),g["plies"])
  g=send("/move",{"game":g["game"],"move":"".join(chr(97+(i%4)*2+(i//4)%2)+str(i//4+1)for i in mv[0])})
