# This is a comment line
# Second comment line
import json,os,sys,urllib.request as U
E=os.environ["MAKEFUN_ENV_URL"]
F="abcdefgh"
SQ=[F[(i%4)*2+(i//4)%2]+str(i//4+1) for i in range(32)]
def nb(i,d):
 r=i//4;s=i&3
 if d<2 and r==7 or d>1 and r==0:return -1
 if d==0:return -1 if r%2==0 and s==0 else i+(3 if r%2==0 else 4)
 if d==1:return -1 if r%2 and s==3 else i+(4 if r%2==0 else 5)
 if d==2:return -1 if r%2==0 and s==0 else i-(5 if r%2==0 else 4)
 return -1 if r%2 and s==3 else i-(4 if r%2==0 else 3)
def dirs(p):
 return (0,1) if p=="b" else (2,3) if p=="w" else (0,1,2,3)
def jumps(b,i,path):
 p=b[i];out=[]
 if p=="b" and i>27 or p=="w" and i<4:return out
 for d in dirs(p):
  m=nb(i,d)
  if m<0:continue
  L=nb(m,d)
  if L<0 or b[L]!=".":continue
  if b[m]!="." and b[m].lower()!=p.lower():
   n=list(b);n[i]=".";n[m]=".";q=p
   if p=="b" and L>27:q="B"
   elif p=="w" and L<4:q="W"
   n[L]=q;n=tuple(n)
   c=jumps(n,L,path+[L]) if q==p else []
   out+=c if c else [(path+[L],n)]
 return out
def gen(b,side):
 caps=[];quiet=[]
 for i,p in enumerate(b):
  if p=="." or p.lower()!=side:continue
  for path,n in jumps(b,i,[i]):
   caps.append(("".join(SQ[x] for x in path),n,len(path)-1))
  for d in dirs(p):
   m=nb(i,d)
   if m<0 or b[m]!=".":continue
   n=list(b);n[i]=".";q=p
   if p=="b" and m>27:q="B"
   elif p=="w" and m<4:q="W"
   n[m]=q;quiet.append((SQ[i]+SQ[m],tuple(n),0))
 ms=caps or quiet
 ms.sort(key=lambda t:-t[2])
 return ms
def ev(b,side):
 s=0
 for i,p in enumerate(b):
  if p==".":continue
  r=i//4
  v=100+r*6 if p=="b" else 175 if p=="B" else -(100+(7-r)*6) if p=="w" else -175
  s+=v
 return s if side=="b" else -s
I=10**9
def search(b,side,depth,a,beta,nc):
 if nc>=40:return 0
 ms=gen(b,side)
 if not ms:return -I+depth
 if depth<=0 and ms[0][2]==0:return ev(b,side)
 best=-I;opp="w" if side=="b" else "b"
 nd=depth-1 if depth>0 else 0
 for mv,n,jc in ms:
  sc=-search(n,opp,nd,-beta,-a,0 if jc else nc+1)
  if sc>best:best=sc
  if sc>a:a=sc
  if a>=beta:break
 return best
D=6
def choose(pos,legal):
 z=pos.split();b=tuple(z[0]);side=z[1];nc=int(z[2])
 leg=set(legal)
 ms=[t for t in gen(b,side) if t[0] in leg]
 if len(legal)==1:return legal[0]
 best=legal[0];bs=-I;al=-I;opp="w" if side=="b" else "b"
 for mv,n,jc in ms:
  sc=-search(n,opp,D-1,-I,-al,0 if jc else nc+1)
  if sc>bs:bs=sc;best=mv
  if sc>al:al=sc
 return best
def post(p,body):
 q=U.Request(E+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 return json.load(U.urlopen(q))
while 1:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
print(g.get("wins"),g.get("draws"),g.get("losses"))