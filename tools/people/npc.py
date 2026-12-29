# सड़क के लोग: साड़ी, कुर्ती, कुर्ता-पायजामा, कमीज़ और टी-शर्ट वाले पाँच मॉडल (MakeHuman, CC0) -> out/<नाम>.npz
import sys
sys.argv=['x',sys.argv[1],'out']
exec(open(__file__.replace('npc.py','core.py')).read())
from scipy.spatial import cKDTree
F={'macro/sexF':1,'macro/caucasianF':.52,'macro/africanF':.26,'macro/asianF':.22}
Mm={'macro/sexM':1,'macro/caucasianM':.56,'macro/africanM':.28,'macro/asianM':.16}
LIM=[KEEP.index(n) for n in KEEP if 'Arm' in n or 'Hand' in n]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def drape(b,rows,half=7):
  c=next(q for q in b['parts'] if q['k']=='cloth');bd=b['parts'][0];ms=trimesh.Trimesh(np.concatenate([c['p'],bd['p']]),np.concatenate([c['f'],bd['f'][(bd['p'][bd['f']][:,:,1]<b['J']['Neck'][1]+.0).all(1)]+len(c['p'])]),process=False)
  G=[];last=None
  for kind,A,B in rows:
    r=[]
    for i in range(half):
      t=i/(half-1);x,q=[A[k]+(B[k]-A[k])*t for k in(0,1)]
      o,d=((x,q,1.),(0,0,-1.)) if kind=='f' else ((x,2.,q),(0,-1.,0)) if kind=='s' else ((x,q,-1.),(0,0,1.))
      loc,_,_=ms.ray.intersects_location([o],[d],multiple_hits=False)
      if len(loc):v=loc[0]-np.array(d)*.02
      else:v=np.array([x,q,.0 if kind=='f' else -.12]) if kind!='s' else np.array([x,last[i][1],q])
      if kind=='b' and last is not None and q<b['J']['Hips'][1]:v[2]=min(v[2],last[i][2]*.6+v[2]*.4-.004)
      r.append(v)
    G.append(r);last=r
  G=np.array(G);G0=G.copy();KD=[k for k,_,_ in rows]
  for _ in range(5):
    H=G.copy();H[1:-1]=(G[:-2]+G[2:]+2*G[1:-1])/4;H[:,1:-1]=(H[:,:-2]+H[:,2:]+2*H[:,1:-1])/4;G=G*.4+H*.6
    for i,k in enumerate(KD):
      if k=='f':G[i,:,2]=np.maximum(G[i,:,2],G0[i,:,2])
      elif k=='s':G[i,:,1]=np.maximum(G[i,:,1],G0[i,:,1])
      else:G[i,:,2]=np.minimum(G[i,:,2],G0[i,:,2])
  R,C=G.shape[:2];p=G.reshape(-1,3);f=[]
  for i in range(R-1):
    for j in range(C-1):k=i*C+j;f+=[[k,k+1,k+C],[k+1,k+C+1,k+C]]
  f=np.array(f);n=vnormals(p,f,np.arange(len(p)));ctr=np.array([0,0,-.0]);flip=(n*(p-np.array([[0,1,0]])*p[:,1:2])).sum()<0
  if flip:f=f[:,::-1];n=-n
  p=p+n*.006;ok=c['w'][:,0]>=0;arm=np.isin(c['j'],LIM)*c['w'];good=np.where(arm.sum(1)<.25)[0];_,ix=cKDTree(c['p'][good]).query(p);s=good[ix]
  ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(G[:,C//2],axis=0),axis=1))]);jj=np.tile(np.arange(C),R);w=np.linalg.norm(G[:,0]-G[:,-1],axis=1);ed=np.minimum(jj,C-1-jj)/(C-1)*np.repeat(w,C);ed=np.minimum(ed,np.repeat(ln[-1]-ln,C)*.45)
  return dict(k='drape',p=p,n=n,u=np.stack([np.repeat(ln,C)/3,np.clip(ed,0,1)],1),j=c['j'][s],w=c['w'][s],f=f,r=np.full(len(p),3))
def cloth(b,fn): # हर कपड़े का इलाक़ा और किनारे से दूरी
  for q in b['parts']:
    if q['k']!='cloth':continue
    th=np.abs(np.arctan2(q['p'][:,0],q['p'][:,2]))/np.pi;r,v=fn(q,q['p']);q['r']=r;q['u']=np.stack([th*.999,np.clip(v,0,1)],1)
def narrow(b,top,k,part='cloth'):
  for q in b['parts']:
    if q['k']==part:
      arm=(np.isin(q['j'],LIM)*q['w']).sum(1)<.3;y=q['p'][:,1];s=1-(1-k)*sm(top,.1,y)*arm;q['p'][:,0]*=s;q['p'][:,2]*=s;fl=np.arange(len(q['p']));key=np.unique(np.round(q['p'],5),axis=0,return_inverse=True)[1].ravel();q['n']=vnormals(q['p'],q['f'],key)
O={};
# साड़ी
b=build(dict(w={**F,'macro/weightUpF':.22,'macro/ageYoungF':.1},cloth='gown01',shoe='shoes06',hair='rehmanpolanski_hair_bun_brown',brow='eyebrow009',curl=(25,30,20)));H=b['J']['Hips'][1];SY=b['J']['LeftArm'][1];narrow(b,H+.06,.56)
q=next(q for q in b['parts'] if q['k']=='cloth');hem=q['p'][:,1].min();cloth(b,lambda q,p:(np.where((p[:,1]>H+.10),1,2),np.where(p[:,1]>H+.10,1,p[:,1]-hem)))
rows=[('f',(-.19+.02*0,H-.02),(-.02,H-.06))];
for t in np.linspace(.1,1,11):rows.append(('f',(-.17+.21*t,H+.02+(SY-H+.02)*t),(-.02+.19*t,H-.06+(SY-H+.03)*t)))
for z in(.05,.02,-.01,-.04):rows.append(('s',(.055,z),(.165,z)))
for t in np.linspace(0,1,13):rows.append(('b',(.045-.05*t,SY+.03-(SY-H+.34)*t),(.17+.02*t,SY+.0-(SY-H+.32)*t)))
b['parts'].append(drape(b,rows));O['saree']=b
# कुर्ती और दुपट्टा; घुटने से नीचे सलवार
b=build(dict(w={**F,'macro/ageYoungF':.4,'macro/muscleUpF':.1},cloth='dress_knee01',shoe='shoes06',hair='long01',brow='eyebrow009',curl=(25,30,20)));H=b['J']['Hips'][1];SY=b['J']['LeftArm'][1];narrow(b,H+.02,.74);hem=next(q for q in b['parts'] if q['k']=='cloth')['p'][:,1].min()
cloth(b,lambda q,p:(np.full(len(p),1),np.where(np.isin(q['j'][:,0],LIM),1,p[:,1]-hem)));rows=[]
for t in np.linspace(0,1,9):rows.append(('f',(.05,H+.02+(SY-H+.02)*t),(.135+.02*t,H+.02+(SY-H)*t)))
for z in(.05,.02,-.01,-.04):rows.append(('s',(.055,z),(.155,z)))
for t in np.linspace(0,1,9):rows.append(('b',(.045,SY+.03-(SY-H+.02)*t),(.15,SY-(SY-H+.02)*t)))
b['parts'].append(drape(b,rows,5));O['kurti']=b
# कुर्ता-पायजामा
b=build(dict(w={**Mm,'macro/ageOldM':.45,'macro/weightUpM':.25},cloth='male_casualsuit02',shoe='shoes03',hair='short04',brow='eyebrow001',curl=(25,30,20)));H=b['J']['Hips'][1]
kn=b['J']['LeftLeg'][1]
def skirt(b,y1,y0,flare,seg=36,rows=12):
  c=next(q for q in b['parts'] if q['k']=='cloth');arm=(np.isin(c['j'],LIM)*c['w']).sum(1)<.3;f=c['f'][arm[c['f']].all(1)];ms=trimesh.Trimesh(c['p'],f,process=False);R=np.zeros((rows,seg));Y=np.linspace(y1,y0,rows);z0=c['p'][arm&(np.abs(c['p'][:,1]-y1)<.05)][:,2].mean()
  an=np.arange(seg)/seg*6.28318;D=np.stack([np.sin(an),0*an,np.cos(an)],1)
  for i,y in enumerate(Y):
    loc,ir,_=ms.ray.intersects_location(np.tile([0,y,z0],(seg,1)),D,multiple_hits=True);r=np.zeros(seg);np.maximum.at(r,ir,np.linalg.norm(loc-[0,y,z0],axis=1));R[i]=r
  for i in range(1,rows):R[i]=np.maximum(R[i],R[i-1]*.985 if Y[i]>H-.05 else R[i-1]+flare/rows)
  R[0]+=.004;R[1:]+=np.linspace(.008,.018,rows-1)[:,None]
  for _ in range(6):S_=(np.roll(R,1,1)+np.roll(R,-1,1)+2*R)/4;S_[1:-1]=(S_[:-2]+S_[2:]+2*S_[1:-1])/4;R=np.maximum(R*.985,S_)
  p=np.concatenate([np.stack([D[:,0]*R[i],np.full(seg,Y[i]),z0+D[:,2]*R[i]],1) for i in range(rows)]);f=[]
  for i in range(rows-1):
    for k in range(seg):a=i*seg+k;e=i*seg+(k+1)%seg;f+=[[a,a+seg,e],[e,a+seg,e+seg]]
  f=np.array(f);n=vnormals(p,f,np.arange(len(p)));g=np.where(arm)[0];_,ix=cKDTree(c['p'][g]).query(p);th=np.tile(np.abs((an+np.pi)%(2*np.pi)-np.pi)/np.pi,rows)
  return dict(k='skirt',p=p,n=n,u=np.stack([th*.999,np.clip(np.repeat(Y-y0,seg),0,1)],1),j=c['j'][g[ix]],w=c['w'][g[ix]],f=f,r=np.ones(len(p),int))
q=skirt(b,H+.13,kn+.0,.05)
def rg(q,p):
  up=(p[:,1]>H+.0)|((np.isin(q['j'],LIM)*q['w']).sum(1)>.3);return np.where(up,1,2),np.ones(len(p))
cloth(b,rg);b['parts'].append(q);O['kurta']=b
# कमीज़-पैंट और टी-शर्ट
b=build(dict(w={**Mm,'macro/muscleUpM':.12,'macro/weightUpM':.3},cloth='male_casualsuit01',shoe='shoes03',hair='short02',brow='eyebrow001',curl=(25,30,20)));H=b['J']['Hips'][1]
def tr(q,p):
  u=q['ex'];return np.where((u[:,0]>.355)&(u[:,0]<.72)&~((u[:,0]>.7)&(u[:,1]>.2)),2,1),np.ones(len(p))
cloth(b,tr);O['shirt']=b
b=build(dict(w={**Mm,'macro/ageYoungM':.4,'macro/muscleUpM':.1},cloth='male_casualsuit04',shoe='shoes05',hair='short01',brow='eyebrow010',curl=(25,30,20)));cloth(b,lambda q,p:(np.where(q['ex'][:,1]<.41,1,2),np.ones(len(p))));O['tee']=b
CD=dict(body=0,cloth=1,skirt=1,drape=6,shoe=2,eye=3,brow=4,hair=5)
for k,b in O.items():
  o=0;P,Nn,U,Jt,W,K,ff,RR=[[] for _ in range(8)]
  for q in b['parts']:
    r=np.array(q.get('r',np.zeros(len(q['p']),int)));u=q['u'].copy()
    if q['k']=='body' and k=='kurti': # पिंडलियाँ: सलवार
      leg=(q['p'][:,1]<b['J']['LeftLeg'][1]+.2)&(q['p'][:,1]>.05)&~np.isin(q['j'][:,0],LIM);r=np.where(leg,2,0);u[leg]=[.5,1.];g=1+.45*sm(.12,.4,q['p'][:,1])*leg;q['p']=q['p']+q['n']*(.028*sm(.10,.3,q['p'][:,1])*leg)[:,None]
    if q['k']=='shoe' and k in('kurti','saree'):
      up=q['p'][:,1]>.075;r=np.where(up,2 if k=='kurti' else 0,0);u[up]=[.5,1.] if k=='kurti' else [.2,.75]
    P.append(q['p']);Nn.append(q['n']);U.append(u);Jt.append(q['j']);W.append(q['w']);ff.append(q['f']+o);K.append(np.full(len(q['p']),CD[q['k']]));RR.append(r);o+=len(q['p'])
  P,Nn,U,Jt,W,K,F_,RR=[np.concatenate(x) for x in(P,Nn,U,Jt,W,K,ff,RR)];A=ao(P,Nn,F_,48);A=np.where(RR>0,np.where(A<.32,.85,.45+.55*A),A)
  used,inv=np.unique(F_,return_inverse=True);F_=inv.reshape(-1,3)
  np.savez(f'out/{k}.npz',P=P[used].astype('f4'),N=Nn[used].astype('f4'),U=U[used].astype('f4'),J=Jt[used].astype('u1'),W=W[used].astype('f4'),K=K[used].astype('u1'),R=RR[used].astype('u1'),A=A[used].astype('f4'),F=F_.astype('u4'))
  json.dump(dict(J={n:v.tolist() for n,v in b['J'].items()},grip=b['grip'],bones=KEEP),open(f'out/{k}.json','w'));print(k,len(used),len(F_),P[:,1].max().round(3))

# चेहरे, बाल और जूते
S=2048;G=2048
_b=open(__file__.replace('npc.py','bake.py')).read()
exec(_b[_b.index('def raster(part'):_b.index('G=2048;OUTC')].replace('\nhx=','\nhx='))
def rd(p,m='RGB'):return np.asarray(Image.open(f'{SRC}/{p}').convert(m)).astype(np.float32)/255
SKN={a[0]+k:rd(f'skins/{a}_{x}_{g}_2k.webp') for a in('young','middleage','old') for k,x,g in(('a','african','male'),('c','caucasian','male'),('A','african','female'),('C','caucasian','female'),('S','asian','female'))}
B={**O,'bat':O['tee']}
exec(_b[_b.index('SKM=None'):_b.index('def spots()')])
skin('saree',{'yA':.42,'yC':.3,'mC':.28},(1.1,1.0,.92),('rehmanpolanski_hair_bun_brown','eyebrow009'),'#15100e',shoes='shoes06',size=1024)
SKM=None
skin('kurti',{'yA':.3,'yC':.45,'yS':.25},(1.06,1.0,.92),('long01','eyebrow009'),'#1a1310',shoes='shoes06',size=1024)
SKM=None
skin('kurta',{'oa':.35,'oc':.45,'ma':.2},(1.08,1.0,.92),('short04','eyebrow001'),'#8d8a86',mous=.9,stub=.5,grey=.8,shoes='shoes03',size=1024)
C={0:(.7,.48,.33),1:(.78,.12,.39),2:(.1,.5,.45),3:(1,.79,.16)}
D={}
for k in O:
  d=np.load(f'out/{k}.npz');c=np.array([C[r] for r in d['R']]);c[d['K']==5]=.1;c[d['K']==2]=.2;c=c*d['A'][:,None]**1.0;bo=(d['R']>1)&(d['U'][:,1]<.06);c[bo]=(1,.6,.1);D[k]=[dict(k='x',p=d['P'].round(4).ravel().tolist(),f=d['F'].ravel().tolist(),c=c.round(3).ravel().tolist())]
json.dump(D,open('prev.json','w'))
