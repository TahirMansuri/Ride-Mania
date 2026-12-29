# असली इंसानी मॉडल तैयार करता है: MakeHuman (CC0) का शरीर + कपड़े + बाल -> खेल के लिए छोटी फ़ाइलें
# चलाना: python3 -I bake.py <humanforge/assets/human> <out>
import sys,json,gzip,struct,os
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
SRC,OUT=sys.argv[1],sys.argv[2];os.makedirs(OUT,exist_ok=True)
man=json.load(open(SRC+'/manifest.json'));N=man['vertexCount']
raw=np.frombuffer(gzip.open(f"{SRC}/{man['shapes']['file']}").read(),np.uint8).astype(np.int64)
def u16(at,n,s=False):
  v=np.cumsum(raw[at:at+n]|(raw[at+n:at+2*n]<<8))&0xffff;return np.where(v>32767,v-65536,v) if s else v
def u8(at,n):
  v=np.cumsum(raw[at:at+n])&0xff;return np.where(v>127,v-256,v)
sh=man['shapes'];BASE=np.stack([sh['baseMin'][k]+u16(sh['baseOffset']+k*N*2,N)*sh['baseScale'][k] for k in range(3)],1)
M={}
for m in sh['morphs']:
  c=m['count'];ix=u16(m['offset'],c);at=m['offset']+c*2;w=1 if m['bits']==8 else 2;M[m['name']]=(ix,np.stack([u8(at+k*c,c) if w==1 else u16(at+k*c*2,c,True) for k in range(3)],1)*m['scale'])
def shape(w):
  P=BASE.copy()
  for k,v in w.items():ix,d=M[k];P[ix]+=d*v
  P[:,1]-=P[man['groundVerts'],1].mean();return P
def glb(p):
  b=gzip.open(f'{SRC}/{p}').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bn=b[28+n:];pr=j['meshes'][0]['primitives'][0]
  def acc(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',0) or np.dtype(dt).itemsize*k
    r=np.ndarray((a['count'],k),dt,bn,o,(st,np.dtype(dt).itemsize)).copy()
    return r.astype(float)/np.iinfo(dt).max if a.get('normalized') else r
  return {k:acc(v) for k,v in pr['attributes'].items()},acc(pr['indices']).reshape(-1,3).astype(int)
PX={f"{p['kind']}-{p['id']}":p for p in man['proxies']}
BN=[b['name'].replace('mixamorig:','') for b in man['bones']]
KEEP=['Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot']
def keep(n):
  if n in KEEP:return KEEP.index(n)
  if 'Toe' in n:return KEEP.index(n.replace('ToeBase','Foot'))
  return KEEP.index('LeftHand' if n.startswith('Left') else 'RightHand')
MAP=np.array([keep(n) for n in BN])
def rot(ax,a):
  x,y,z=ax/np.linalg.norm(ax);c,s=np.cos(a),np.sin(a);C=1-c;return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def vnormals(P,F,key):
  n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);a=np.zeros((key.max()+1,3));[np.add.at(a,key[F[:,k]],n) for k in range(3)];v=a[key];return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-12)
# एटलस के खाने: x,y,w,h (ऊपर बाएँ से)
TILE=dict(head=(0,0,.5,.5),hair=(.5,0,.5,.5),skin=(0,.5,.5,.5),shoe=(.5,.5,.25,.25),hat=(.75,.5,.25,.25),eye=(.5,.75,.125,.125),brow=(.625,.75,.125,.125),lash=(.625,.875,.125,.125),cloth=(0,0,1,1),white=(.75,.75,.25,.25))
HB=(.632,.165,.368,.7)
def toTile(uv,t,box=(0,0,1,1)):
  x,y,w,h=TILE[t];q=(uv-np.array(box[:2]))/np.array(box[2:]);return np.clip(q,.002,.998)*np.array([w,h])+np.array([x,y])
def build(cfg):
  P=shape(cfg['w']);J={n:P[b['head']].mean(0) for n,b in zip(BN,man['bones'])};TL={n:P[b['tail']].mean(0) for n,b in zip(BN,man['bones'])}
  parts=[];hid=np.zeros(N,bool);ids=['clothes-'+cfg.get('cloth','male_casualsuit04'),'clothes-'+cfg.get('shoe','shoes05')]
  for i in ids:
    for a,b in PX[i]['deleteVerts']:hid[a:b+1]=1
  at,F=glb(man['body']['file']);mh=at['_MH'][:,0].astype(int);key=mh;p=P[mh];nr=vnormals(p,F,key);F=F[~hid[mh[F]].any(1)];uv=at['TEXCOORD_0'][:,:2].astype(float)
  # मुँह के अंदर के हिस्से (जीभ, मसूड़े) हटाएँ
  c=uv[F].mean(1);inner=((c[:,1]>.6)&(c[:,1]<.84)&(c[:,0]>.22)&(c[:,0]<.45))|((c[:,1]>.84)&(c[:,0]>.74))|((c[:,1]>.35)&(c[:,1]<.47)&(c[:,0]<.17));F=F[~inner]
  hd=uv[:,0]>.632;hd&=(uv[:,1]>.17)&(uv[:,1]<.86)&(np.abs(p[:,0])<.2)&(p[:,1]>J['Neck'][1]-.16);U=np.where(hd[:,None],toTile(uv,'head',HB),toTile(uv,'skin'));parts.append(('body',p,nr,U,at['JOINTS_0'].astype(int),at['WEIGHTS_0'],F,hd*1))
  def prox(i,tile,kind):
    a,f=glb(PX[i]['file']);r=a['_REFS'].astype(int);w=a['_REFW'];o=a['_OFFS'];s=np.array([abs(P[x,k]-P[y,k])/d for k,(x,y,d) in enumerate(PX[i]['scale'])]);q=(P[r]*w[:,:,None]).sum(1)+o*s;k=np.unique(np.round(q,5),axis=0,return_inverse=True)[1].ravel();u=a['TEXCOORD_0'][:,:2].astype(float)
    if kind=='eye':c=u[f].mean(1);f=f[~((c[:,0]>.86)&(c[:,1]>.86))]
    parts.append((kind,q,vnormals(q,f,k),toTile(u,tile),a['_JOINTS'].astype(int),a['_WEIGHTS'],f,u))
  prox(ids[0],'cloth','cloth');prox(ids[1],'shoe','shoe');prox('eyes-high-poly','eye','eye');prox('eyebrows-'+cfg.get('brow','eyebrow010'),'brow','brow');prox('eyelashes-eyelashes01','lash','brow')
  if cfg.get('hair'):prox('hair-'+cfg['hair'],'hair','hair')
  if cfg.get('hat'):prox('clothes-'+cfg['hat'],'hat','hat')
  # उँगलियाँ मोड़ना
  R=[np.eye(3)]*len(BN);O=[np.zeros(3)]*len(BN);par=[b['parent'] for b in man['bones']];G={}
  for sd,sx in(('Left',1),('Right',-1)):
    H=J[sd+'Hand'];kn=J[sd+'HandIndex1']-J[sd+'HandPinky1'];fd=J[sd+'HandMiddle1']-H;n=np.cross(kn,fd);n/=np.linalg.norm(n)
    if n@np.array([-sx*.6,-1,0])<0:n=-n
    G[sd]=dict(f=(fd/np.linalg.norm(fd)).tolist(),palm=n.tolist(),k=(kn/np.linalg.norm(kn)).tolist())
    for f in('Index','Middle','Ring','Pinky','Thumb'):
      for i in(1,2,3):
        nm=f'{sd}Hand{f}{i}';b=BN.index(nm);d=TL[nm]-J[nm];d/=np.linalg.norm(d);ang=np.radians(cfg['curl'][i-1]*(.45 if f=='Thumb' else 1));ax=np.cross(d,n) if f!='Thumb' else np.cross(d,n*.6-kn/np.linalg.norm(kn)*.8)
        pr=par[b];Rp,Op=R[pr],O[pr];r=rot(ax,ang);R[b]=Rp@r;O[b]=Rp@(J[nm]-r@J[nm])+Op
  R=np.array(R);O=np.array(O);out=[]
  for k,p,nr,U,jt,w,f,ex in parts:
    w=w/np.maximum(w.sum(1,keepdims=True),1e-9)
    if k=='body':q=np.einsum('nk,nkij,nj->ni',w,R[jt],p)+np.einsum('nk,nki->ni',w,O[jt]);nr=np.einsum('nk,nkij,nj->ni',w,R[jt],nr);nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9);p=q
    if k in('eye','brow','hair','hat'):jt=np.full_like(jt,BN.index('Head'));w=np.tile([1.,0,0,0],(len(p),1))
    j2=MAP[jt];W=np.zeros((len(p),len(KEEP)));[np.add.at(W,(np.arange(len(p)),j2[:,c]),w[:,c]) for c in range(4)];o=np.argsort(-W,1)[:,:4];wt=np.take_along_axis(W,o,1);wt/=wt.sum(1,keepdims=True)
    out.append(dict(k=k,p=p,n=nr,u=U,j=o,w=wt,f=f,ex=ex))
  return dict(parts=out,J={n:J[n] for n in KEEP},T=dict(LeftHand=TL['LeftHand'],Head=TL['Head'],LeftFoot=TL['LeftToeBase'],RightFoot=TL['RightToeBase']),grip=G,P=P)
import trimesh
def ao(P,Nn,F,n=72,R=.32): # हर बिंदु पर कितनी रोशनी पहुँचती है (बग़ल, गर्दन, टोपी के नीचे अँधेरा)
  m=trimesh.Trimesh(P,F,process=False);rs=np.random.RandomState(4);u=rs.rand(n,2);r_=np.sqrt(u[:,0]);d=np.stack([r_*np.cos(6.2832*u[:,1]),r_*np.sin(6.2832*u[:,1]),np.sqrt(1-u[:,0])],1);t=np.cross(Nn,np.where(np.abs(Nn[:,1:2])<.9,[[0,1,0]],[[1,0,0]]));t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9);bt=np.cross(Nn,t);occ=np.zeros(len(P));o=P+Nn*.003
  for q in d:
    D=t*q[0]+bt*q[1]+Nn*q[2];loc,ir,_=m.ray.intersects_location(o,D,multiple_hits=False);dist=np.linalg.norm(loc-o[ir],axis=1);np.add.at(occ,ir,np.clip(1-dist/R,0,1)**.6)
  return np.clip(1-occ/n*1.25,.12,1)
