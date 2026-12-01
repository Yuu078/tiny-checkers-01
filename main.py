import json,os,urllib.request as R
U=os.environ["MAKEFUN_ENV_URL"]
SQ=[chr(97+(i%4)*2+(i//4)%2)+str(i//4+1)for i in range(32)]
AL=(1<<32)-1
Q=Z=Y=X=0
BN=[]
for i in range(32):
 r,f=i//4,(i%4)*2+(i//4)%2
 if r%2:Z|=1<<i
 else:Q|=1<<i
 if f:Y|=1<<i
 if f<7:X|=1<<i
 BN.append((0,2,4,7,11,16,22,0)[r])
def d0(x):return((x&Q&X)<<4|(x&Z&X)<<5)&AL
def d1(x):return((x&Q&Y)<<3|(x&Z&Y)<<4)&AL
def d2(x):return(x&Q&X)>>4|(x&Z&X)>>3
def d3(x):return(x&Q&Y)>>5|(x&Z&Y)>>4
DR=[d0,d1,d2,d3]
FB,FW,FA=DR[:2],DR[2:],DR
def cp(bit,king,dirs,en,occ,path,caps,out):
 grew=False
 for S in dirs:
  mid=S(bit)
  if mid&en:
   land=S(mid)
   if land and not land&occ:
    grew=True
    li=land.bit_length()-1
    if not king and(land>>28 or land&15):out.append((path+[li],caps|mid))
    else:cp(land,king,dirs,en&~mid,occ&~mid,path+[li],caps|mid,out)
 if not grew and caps:out.append((path,caps))
def gn(B,W,K,s):
 me,en=(B,W)if s>0 else(W,B)
 occ=B|W
 caps,quiet=[],[]
 emp=~occ&AL
 x=me
 while x:
  bit=x&-x
  x^=bit
  i=bit.bit_length()-1
  king=bool(K&bit)
  dirs=FA if king else(FB if s>0 else FW)
  cp(bit,king,dirs,en,occ,[i],0,caps)
  for S in dirs:
   t=S(bit)
   if t&emp:quiet.append(([i,t.bit_length()-1],0))
 return caps or quiet
def ap(B,W,K,s,mv):
 path,caps=mv
 a,z=1<<path[0],1<<path[-1]
 if s>0:B,W=B&~a|z,W&~caps
 else:B,W=B&~caps,W&~a|z
 K&=~caps
 if K&a:K=K&~a|z
 elif s>0 and path[-1]>=28 or s<0 and path[-1]<4:K|=z
 return B,W,K
def sc(B,W,K):
 v=0
 for X2,sg in((B,1),(W,-1)):
  x=X2
  while x:
   bit=x&-x
   x^=bit
   i=bit.bit_length()-1
   v+=sg*(290 if K&bit else 100+BN[i if sg>0 else 31-i])
 return v
TB={}
CT=[0,0]
def ng(B,W,K,s,dep,al,be,ply,nc,tot):
 if nc>=40 or tot>=400:return 0
 mv=gn(B,W,K,s)
 if not mv:return-100000+ply
 if dep<=0 and not mv[0][1]:return s*sc(B,W,K)
 CT[0]+=1
 if CT[0]>CT[1]:raise TimeoutError
 key=(B,W,K,s)
 hit=TB.get(key)
 bm=hit[3]if hit else None
 if hit and hit[0]>=dep and hit[2]==0:return hit[1]
 mv.sort(key=lambda m:(m==bm,bin(m[1]).count("1"),(BN[m[0][-1]]-BN[m[0][0]])*s),reverse=True)
 best,bt,a0=-10**9,None,al
 for m in mv:
  B2,W2,K2=ap(B,W,K,s,m)
  v=-ng(B2,W2,K2,-s,dep if m[1] else dep-1,-be,-al,ply+1,0 if m[1] else nc+1,tot+1)
  if v>best:best,bt=v,m
  al=max(al,v)
  if al>=be:break
 TB[key]=(dep,best,0 if a0<best<be else(1 if best>a0 else 2),bt)
 return best
def pk(B,W,K,s,nc,tot):
 mv=gn(B,W,K,s)
 if len(mv)==1:return mv[0]
 CT[0],CT[1]=0,26000 if bin(B|W).count("1")<=12 else 9000
 TB.clear()
 best,dep=mv[0],3
 while dep<=30:
  try:ng(B,W,K,s,dep,-10**9,10**9,0,nc,tot)
  except TimeoutError:break
  hit=TB.get((B,W,K,s))
  if hit and hit[3]:best=hit[3]
  dep+=1
 return best
def rq(path,body):
 req=R.Request(U+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with R.urlopen(req)as res:return json.load(res)
while True:
 g=rq("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  f=g["position"].split()
  B=sum(1<<i for i,c in enumerate(f[0])if c in"bB")
  W=sum(1<<i for i,c in enumerate(f[0])if c in"wW")
  K=sum(1<<i for i,c in enumerate(f[0])if c.isupper())
  mv=pk(B,W,K,1 if f[1]=="b"else-1,int(f[2]),g["plies"])
  g=rq("/move",{"game":g["game"],"move":"".join(SQ[i]for i in mv[0])})
