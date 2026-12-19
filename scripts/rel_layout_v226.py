#!/usr/bin/env python3
"""V2.24 relationship layout: seeded constrained force layout. Nearby = related."""
import json,math,sys
import numpy as np
np.random.seed(226)
B='/workspace/great_map_viz/vax_atlas_v1_upgraded/'
G=json.load(open(B+'v223_work/geom_now.json')); L=json.load(open(B+'v223_work/layout_v223_A.json'))
D=json.load(open(B+'v224_work/rel_data.json')); GEO=json.load(open(B+'v227_work/geo_a.json'))
PL=L['placement']; REG=G['1600x1000']['regions']; ALL=list(REG)
S=D['sources']; ids=[s['id'] for s in S]; N=len(S); idx={k:i for i,k in enumerate(ids)}
CAP={'S088':8.2,'S222':6.5}
R=np.array([min(s['r'],CAP.get(s['id'],99)) for s in S])
_h=open(B+'v225/investigation_atlas_evidence_web_v2_25_mobile.html').read(); _i=_h.index('const BAKED_POS=')+16; BP,_=json.JSONDecoder().raw_decode(_h,_i)
P_v225=np.array([[BP[s['id']]['x'],BP[s['id']]['y']] for s in S])
START=sys.argv[5] if len(sys.argv)>5 else 'v225'
if START=='v223':
  _h3=open(B+'v223/investigation_atlas_evidence_web_v2_23_mobile.html').read(); _j=_h3.index('const BAKED_POS=')+16; BP3,_=json.JSONDecoder().raw_decode(_h3,_j)
  Pst=np.array([[BP3[s['id']]['x'],BP3[s['id']]['y']] for s in S])
else: Pst=P_v225
P0=Pst+np.random.randn(N,2)*float(sys.argv[2] if len(sys.argv)>2 else 6)
ANCH={'history':(460,934.7),'trial':(250.9,348.7),'comparative':(770,-30.1),'autism':(1274.8,349.9),'acute':(1082,976.2),'institutional':(770,485)}
LABR={q['id']:q['r'] for q in GEO['1440x900']['labels']}
LABS=[(ANCH[k][0],ANCH[k][1],LABR[k]+4) for k in ANCH]
PILLS=[[[q[0],q[1]],[q[2],q[1]],[q[2],q[3]],[q[0],q[3]]] for q in GEO['1440x900']['pills']]
BOXES=[]
def mask(x,y): return tuple(sorted(c for c,(rx,ry,RR) in REG.items() if math.hypot(x-rx,y-ry)<RR))
def pip(x,y,Pp):
  ins=False
  for i in range(len(Pp)):
    a=Pp[i];b=Pp[i-1]
    if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: ins=not ins
  return ins
def dpoly(x,y,Pp):
  best=0 if pip(x,y,Pp) else 1e9
  for i in range(len(Pp)):
    a=Pp[i];b=Pp[i-1];vx=b[0]-a[0];vy=b[1]-a[1];t=max(0,min(1,((x-a[0])*vx+(y-a[1])*vy)/(vx*vx+vy*vy or 1)))
    best=min(best,math.hypot(x-a[0]-t*vx,y-a[1]-t*vy))
  return best
def drect(x,y,rc):
  nx=max(rc[0],min(rc[2],x)); ny=max(rc[1],min(rc[3],y)); return math.hypot(x-nx,y-ny)
TOL=[1.0]*N
PB=[(min(p[0] for p in q),min(p[1] for p in q),max(p[0] for p in q),max(p[1] for p in q),q) for q in PILLS]
ELL=[((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2,(q[2][0]-q[0][0])/2**0.5,(q[2][1]-q[0][1])/2**0.5) for q in PILLS]  # pills as the ellipse that circumscribes them: curved edges, no straight rows
def static_ok(i,x,y):
  r=R[i]; tgt=tuple(sorted(PL[ids[i]]))
  if mask(x,y)!=tgt: return False
  for c in tgt:
    rx,ry,RR=REG[c]
    if math.hypot(x-rx,y-ry)>RR-r*TOL[i]-1: return False
  for c in ALL:
    if c not in tgt:
      rx,ry,RR=REG[c]
      if math.hypot(x-rx,y-ry)<RR+r*TOL[i]+1: return False
  for (lx,ly,lr) in LABS:
    if math.hypot(x-lx,y-ly)<lr+r: return False
  for (ex,ey,ea,eb) in ELL:
    if ((x-ex)/(ea+r+3))**2+((y-ey)/(eb+r+3))**2<1: return False
  for rc in BOXES:
    if drect(x,y,rc)<r+3: return False
  return True
GAP=3.5
# ---- relationship weights ----
def jac(a,b):
  a=set(a);b=set(b); return len(a&b)/len(a|b) if a and b else 0
Wm=np.zeros((N,N)); REL=np.zeros((N,N),bool); SAMEREG=np.zeros((N,N),bool)
for i in range(N):
  for j in range(i+1,N):
    a,b=S[i],S[j]
    w=3.0*(a['hub'] is not None and a['hub']==b['hub'])+2.0*bool(set(a['cases'])&set(b['cases']))+0.8*(a['ct']==b['ct'])+2.5*jac(a['tags'],b['tags'])+1.0*bool(set(a['sec'])&set(b['sec']))
    Wm[i,j]=Wm[j,i]=w
    rel=(a['hub'] is not None and a['hub']==b['hub']) or bool(set(a['cases'])&set(b['cases']))
    REL[i,j]=REL[j,i]=rel
    sr=bool(set(PL[a['id']])&set(PL[b['id']])); SAMEREG[i,j]=SAMEREG[j,i]=sr
def metric(P):
  d=np.hypot(P[:,None,0]-P[None,:,0],P[:,None,1]-P[None,:,1])
  same=np.array([[S[i]['c']==S[j]['c'] and i!=j for j in range(N)] for i in range(N)])
  rel=same&REL; un=same&~REL
  mr=d[rel].mean(); mu=d[un].mean()
  # kNN precision: share of 5 nearest same-region neighbours that are related, vs base rate
  prec=[];base=[]
  for i in range(N):
    js=np.where(same[i])[0]
    if len(js)<6: continue
    nn=js[np.argsort(d[i,js])[:5]]; prec.append(REL[i,nn].mean()); base.append(REL[i,js].mean())
  return {'related_mean':round(float(mr),1),'unrelated_mean':round(float(mu),1),'ratio':round(float(mr/mu),3),'knn5_related':round(float(np.mean(prec)),3),'knn5_base_rate':round(float(np.mean(base)),3),'related_pairs':int(rel.sum()//2),'unrelated_pairs':int(un.sum()//2)}
print('BEFORE (v2.25 baked)',metric(P_v225))
# ---- anchors: product lean + bridge side ----
BOXP={k:np.array([v['x'],v['y']]) for k,v in D['boxes'].items()}
T=np.zeros((N,2)); AW=np.zeros(N); LEAN=np.zeros((N,2))
for i,s in enumerate(S):
  m=PL[s['id']]
  if len(m)!=1: continue
  c=m[0]; C=np.array(REG[c][:2]); v=np.zeros(2)
  if s['cases']:
    bm=np.mean([BOXP[c2] for c2 in s['cases'] if c2 in BOXP],axis=0); u=bm-C; v+=u/(np.linalg.norm(u)+1e-9)
  for t in [t for t in s['sec'] if t!=c and t in REG]:
    u=np.array(REG[t][:2])-C; v+=0.8*u/(np.linalg.norm(u)+1e-9)
  n=np.linalg.norm(v); LEAN[i]=v/n if n>1e-6 else 0
# subtopic cluster centres: direction = mean lean of members, kept apart by angle
HC={}
for c in REG:
  hubs={}
  for i,s in enumerate(S):
    if PL[s['id']]==[c]: hubs.setdefault(s['hub'],[]).append(i)
  keys=sorted(hubs,key=lambda h:-len(hubs[h])); ang={}
  for h in keys:
    v=LEAN[hubs[h]].sum(0); ang[h]=math.atan2(v[1],v[0]) if np.linalg.norm(v)>0.5 else None
  free=[h for h in keys if ang[h] is None]
  for h in free:
    used=[a for a in ang.values() if a is not None]
    cand=[k*math.pi/18 for k in range(36)]
    ang[h]=max(cand,key=lambda a:min([abs((a-u+math.pi)%(2*math.pi)-math.pi) for u in used] or [9]))
  sep=2*math.pi/max(2,len(keys))*0.8
  for _ in range(200):
    for h1 in keys:
      for h2 in keys:
        if h1>=h2: continue
        dd=(ang[h2]-ang[h1]+math.pi)%(2*math.pi)-math.pi
        if abs(dd)<sep:
          push=(sep-abs(dd))/2*(1 if dd>=0 else -1); ang[h1]-=push; ang[h2]+=push
  rx,ry,RR=REG[c]
  for h in keys:
    frac=0.6 if len(hubs[h])<15 else 0.55
    HC[(c,h)]=np.array([rx+math.cos(ang[h])*RR*frac, ry+math.sin(ang[h])*RR*frac])
for i,s in enumerate(S):
  m=PL[s['id']]
  if len(m)==1:
    c=m[0]; RR=REG[c][2]; T[i]=HC[(c,s['hub'])]+LEAN[i]*0.16*RR; AW[i]=0.06
  else:
    T[i]=P0[i]; AW[i]=0.0
P=P0.copy()
def overl0(i,x,y):
  d=np.hypot(P[:,0]-x,P[:,1]-y)-R-R[i]-GAP; d[i]=1e9; return (d<0).any()
fixed=0
for i in range(N):
  if static_ok(i,*P[i]) and not overl0(i,*P[i]): continue
  done=False
  off=np.random.uniform(0,360)
  for rad in np.arange(2,400,2.5):
    for k in np.random.permutation(36)*10+off:
      x=P[i,0]+rad*math.cos(math.radians(k)); y=P[i,1]+rad*math.sin(math.radians(k))
      if static_ok(i,x,y) and not overl0(i,x,y): P[i]=(x,y); done=True; break
    if done: break
  if not done:
    for tl in (0.9,0.8,0.7,0.6):
      TOL[i]=tl
      for rad in np.arange(0,400,2.5):
        for k in np.random.permutation(45)*8+np.random.uniform(0,8):
          x=P[i,0]+rad*math.cos(math.radians(k)); y=P[i,1]+rad*math.sin(math.radians(k))
          if static_ok(i,x,y) and not overl0(i,x,y): P[i]=(x,y); done=True; break
        if done: break
      if done: break
  assert done,ids[i]; fixed+=1
  if TOL[i]<1: print('tolerance',ids[i],TOL[i],PL[ids[i]],R[i])
print('repaired start',fixed)
def overl(i,x,y):
  d=np.hypot(P[:,0]-x,P[:,1]-y)-R-R[i]-GAP; d[i]=1e9; return (d<0).any()
ITER=int(sys.argv[1]) if len(sys.argv)>1 else 260
for it in range(ITER):
  cool=1.0-it/ITER*0.85
  dx=P[:,None,0]-P[None,:,0]; dy=P[:,None,1]-P[None,:,1]; d=np.hypot(dx,dy)+1e-6
  ux=dx/d; uy=dy/d
  # attraction (related, same region set)
  A=Wm*SAMEREG*REL; np.fill_diagonal(A,0)
  fa=A*0.0025*(d-(R[:,None]+R[None,:]+8)).clip(min=0)
  # repulsion: short range for everyone, stronger for unrelated (opens gaps between clusters)
  rep=SAMEREG*(np.where(REL,0.3,1.6))*(700.0/(d*d))*(d<110); np.fill_diagonal(rep,0)
  Fx=(-fa*ux+rep*ux).sum(1); Fy=(-fa*uy+rep*uy).sum(1)
  Fx+=AW*(T[:,0]-P[:,0]); Fy+=AW*(T[:,1]-P[:,1])
  st=np.hypot(Fx,Fy); lim=np.minimum(1,9*cool/(st+1e-9)); Fx*=lim; Fy*=lim
  NZ=float(sys.argv[3]) if len(sys.argv)>3 else 0.3
  Fx+=np.random.randn(N)*NZ*cool; Fy+=np.random.randn(N)*NZ*cool
  for i in np.random.permutation(N):
    for f in (1.0,0.5,0.25):
      nx,ny=P[i,0]+Fx[i]*f,P[i,1]+Fy[i]*f
      if static_ok(i,nx,ny) and not overl(i,nx,ny): P[i]=(nx,ny); break
  if it%10==0:
    sw=0
    MK=[tuple(sorted(PL[k])) for k in ids]
    for i in np.random.permutation(N):
      if AW[i]==0: continue
      dd=np.hypot(P[:,0]-P[i,0],P[:,1]-P[i,1]); cand=[j for j in np.argsort(dd)[1:16] if MK[j]==MK[i] and AW[j]>0]
      for j in cand:
        gain=np.sum((P[i]-T[i])**2)+np.sum((P[j]-T[j])**2)-np.sum((P[j]-T[i])**2)-np.sum((P[i]-T[j])**2)
        if gain<=1: continue
        pi=P[i].copy(); pj=P[j].copy()
        if not(static_ok(i,*pj) and static_ok(j,*pi)): continue
        P[i]=pj; P[j]=pi
        if overl(i,*P[i]) or overl(j,*P[j]): P[i]=pi; P[j]=pj; continue
        sw+=1; break
  if it%65==0: print('it',it,metric(P))
# V2.26 organic pass: small random isotropic moves (constraints kept) to break any residual rows/columns
SW=int(sys.argv[6]) if len(sys.argv)>6 else 0; SG=float(sys.argv[7]) if len(sys.argv)>7 else 4.0
for sw in range(SW):
  for i in np.random.permutation(N):
    a=np.random.uniform(0,2*np.pi); m=abs(np.random.randn())*SG
    nx,ny=P[i,0]+m*np.cos(a),P[i,1]+m*np.sin(a)
    # keep the relationship pull: reject moves that take a dot clearly farther from its anchor
    if AW[i]>0 and np.hypot(nx-T[i,0],ny-T[i,1])>np.hypot(P[i,0]-T[i,0],P[i,1]-T[i,1])+SG*0.6: continue
    if static_ok(i,nx,ny) and not overl(i,nx,ny): P[i]=(nx,ny)
print('organic sweeps',SW,'sigma',SG)
bad=[ids[i] for i in range(N) if not static_ok(i,*P[i]) or overl(i,*P[i])]
print('bad',bad)
print('AFTER',metric(P))
# lean check: product posts on box side, bridge posts facing region
def side(P):
  ok=n=0
  for i,s in enumerate(S):
    m=PL[s['id']]
    if len(m)!=1 or not LEAN[i].any(): continue
    C=np.array(REG[m[0]][:2]); u=LEAN[i]; v=P[i]-C; n+=1; ok+= int((u@v)>0)
  return int(ok),n
print('lean side before',side(P0),'after',side(P))
out={k:{'c':L['positions'][k]['c'],'x':round(float(P[idx[k]][0]),1),'y':round(float(P[idx[k]][1]),1)} for k in ids}
json.dump({'positions':out,'metric_before':metric(P_v225),'metric_after':metric(P),'lean_before':side(P_v225),'lean_after':side(P)},open(B+'v227_work/'+(sys.argv[4] if len(sys.argv)>4 else 'layout_v227.json'),'w'))
