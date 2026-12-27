"""Restore one span of archive film: true 24 fps film frames, denoise, mild AI upscale (no face invention), faded-colour repair.
JOB: url, a, b (seconds), vf (pre filter), crop [w,h,x,y] optional, mix 0..1, out height."""
import sys,json,os,subprocess,time
import numpy as np,cv2,torch,torch.nn as nn,torch.nn.functional as F
torch.set_num_threads(os.cpu_count());torch.set_grad_enabled(False)
class Net(nn.Module):
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__();s.up=up;s.body=nn.ModuleList([nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)])
        for _ in range(nc):s.body.append(nn.Conv2d(nf,nf,3,1,1));s.body.append(nn.PReLU(nf))
        s.body.append(nn.Conv2d(nf,3*up*up,3,1,1));s.u=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return s.u(o)+F.interpolate(x,scale_factor=s.up,mode='nearest')
def load(dn=.5,d='.'):
    U='https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/'
    P=[]
    for n in('realesr-general-x4v3.pth','realesr-general-wdn-x4v3.pth'):
        f=os.path.join(d,n)
        if not os.path.exists(f):subprocess.run(['curl','-sL','--retry','5','-o',f,U+n],check=True)
        P.append(torch.load(f,map_location='cpu',weights_only=True)['params'])
    n=Net();n.load_state_dict({k:P[0][k]*dn+P[1][k]*(1-dn) for k in P[0]});return n.eval().to(memory_format=torch.channels_last)
_ov={}
def ovnet(net,h,w):
    import openvino as ov;from openvino import opset13 as op
    x=op.parameter([1,3,h,w],np.float32);o=x
    for l in net.body:
        if isinstance(l,nn.Conv2d):o=op.add(op.convolution(o,op.constant(l.weight.numpy().copy()),[1,1],[1,1],[1,1],[1,1]),op.constant(l.bias.numpy().reshape(1,-1,1,1).copy()))
        else:o=op.prelu(o,op.constant(l.weight.numpy().copy()))
    r=op.interpolate(x,op.constant(np.array([h*4,w*4])),'nearest','sizes',coordinate_transformation_mode='asymmetric',nearest_mode='floor',axes=op.constant(np.array([2,3])))
    return ov.Core().compile_model(ov.Model([op.add(op.depth_to_space(o,'depth_first',4),r)],[x]),'CPU',{'PERFORMANCE_HINT':'LATENCY'})
def up(net,f):
    try:
        k=f.shape[:2]
        if k not in _ov:_ov[k]=ovnet(net,*k)
        y=_ov[k]([f[:,:,::-1].transpose(2,0,1)[None].astype(np.float32)/255])[0][0];return (np.clip(y,0,1).transpose(1,2,0)[:,:,::-1]*255+.5).astype(np.uint8)
    except ImportError:pass
    x=torch.from_numpy(f[:,:,::-1].copy()).permute(2,0,1)[None].float()/255
    y=net(x.to(memory_format=torch.channels_last))[0].clamp(0,1).permute(1,2,0).numpy()[:,:,::-1];return (y*255+.5).astype(np.uint8)
def colour(frames,amt):
    """one correction per shot: pull black/white points of each channel together (removes the pink fade)"""
    s=np.concatenate([cv2.resize(f,(80,60)).reshape(-1,3) for f in frames]).astype(np.float32);l=s.mean(1)
    lo=np.percentile(s[l<=np.percentile(l,8)],50,axis=0);hi=np.percentile(s[l>=np.percentile(l,94)],50,axis=0)
    T=[]
    tl=lo.mean()*.55;th=max(hi.mean(),min(238,hi.mean()*1.06))
    for c in range(3):
        x=np.arange(256,dtype=np.float32);a=lo[c]*amt+lo.mean()*(1-amt);b=hi[c]*amt+hi.mean()*(1-amt)
        T.append(np.clip((x-a)/(max(25,b-a))*(th-tl)+tl,0,255))
    return np.stack(T,1).astype(np.uint8)
if __name__=='__main__':
    J=json.loads(sys.argv[1]);O=sys.argv[2];H=J.get('h',1080);W=int(round(H*J.get('ar',4/3)/2)*2)
    d=J['b']-J['a'];pre=max(0,J['a']-6);raw='/tmp/raw.mkv'
    p=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(pre),'-i',J['url'],'-ss',str(J['a']-pre),'-t',str(d),'-an','-vf',J['vf'],'-c:v','ffv1',raw],capture_output=True,text=True);print(p.stderr[-600:])
    q=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,r_frame_rate','-of','csv=p=0',raw],capture_output=True,text=True).stdout.strip().split(',');print(q)
    w,h=int(q[0]),int(q[1]);c=cv2.VideoCapture(raw);fr=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        fr.append(f)
    # cuts
    g=[cv2.resize(cv2.cvtColor(f,6),(48,36)).astype(np.float32) for f in fr];cut=[0]+[i for i in range(1,len(g)) if np.abs(g[i]-g[i-1]).mean()>24]+[len(fr)]
    net=load(J.get('dn',.5),'/tmp');t=time.time()
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',q[2],'-i','-','-c:v','libx264','-preset','medium','-crf',str(J.get('crf',14)),'-pix_fmt','yuv420p',O+'/'+J.get('name','v')+'.mp4'],stdin=subprocess.PIPE)
    last=None;prev=None
    for a,b in zip(cut,cut[1:]):
        if b<=a:continue
        lut=np.repeat(np.arange(256,dtype=np.uint8)[:,None],3,1)[None] if J.get('raw') else colour(fr[a:b:max(1,(b-a)//12)],J.get('col',.8))[None]
        for i in range(a,b):
            f=fr[i]
            if prev is not None and np.abs(f.astype(np.int16)-prev).mean()<.35:o=last   # repeated film frame
            else:
                y=cv2.resize(up(net,f),(W,H),interpolation=cv2.INTER_AREA);z=cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4);m=J.get('mix',.75)
                o=cv2.LUT(cv2.addWeighted(y,m,z,1-m,0),lut);prev=f;last=o
            e.stdin.write(o.tobytes())
    e.stdin.close();e.wait();print('frames',len(fr),'cuts',cut,'sec/frame',round((time.time()-t)/max(1,len(fr)),2))
