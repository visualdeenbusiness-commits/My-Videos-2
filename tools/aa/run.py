import re,json,os,subprocess,sys
J=json.loads(os.environ['JOB']);O='output/aa/'+J['id'];os.makedirs(O,exist_ok=True);log=open(O+'/log.txt','w')
def sh(c):
    p=subprocess.run(c,shell=True,capture_output=True,text=True);log.write(f'$ {c[:300]}\n{(p.stdout+p.stderr)[-1500:]}\n');log.flush();return p.stdout
if J['kind']=='survey':
    sh(f"curl -sL --retry 5 -o /tmp/v '{J['url']}'")
    sh("ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_aspect_ratio:format=duration -of compact /tmp/v")
    st=J.get('step',2)
    sh(f"ffmpeg -v error -y -i /tmp/v -vf \"fps=1/{st},scale=240:-2,drawtext=text='%{{pts\\:flt}}':fontsize=20:fontcolor=yellow:box=1:boxcolor=black:x=3:y=3,tile=12x12\" -q:v 4 {O}/s%02d.jpg")
elif J['kind']=='enh':
    subprocess.run([sys.executable,'-m','pip','install','-q','torch','--index-url','https://download.pytorch.org/whl/cpu']);subprocess.run([sys.executable,'-m','pip','install','-q','numpy','opencv-python-headless'])
    p=subprocess.run([sys.executable,'tools/aa/enh.py',json.dumps(J),O],capture_output=True,text=True);log.write((p.stdout+p.stderr)[-4000:])
if J['kind']=='grab':
    src=J['url']
    if J.get('whole'):sh(f"curl -sL --retry 5 -o /tmp/v '{src}'");src='/tmp/v'
    for a,b in J['spans']:
        pre=max(0,a-3);sh(f"ffmpeg -v error -y -ss {pre} -i '{src}' -ss {a-pre} -t {b-a} -an -vf \"{J['vf']}\" -c:v libx264 -preset fast -crf {J.get('crf',16)} -pix_fmt yuv420p {O}/g{int(a):04d}.mp4")
if J['kind']=='mxf':  # fast span from a huge constant-bitrate MXF: header + byte range
    src=J['url'];sz=J['size'];du=J['dur'];a,b=J['span'];o=int(sz*a/du)-2000000;e=int(sz*b/du)+2000000
    sh(f"curl -sL --retry 5 -r 0-3000000 -o /tmp/h '{src}'; curl -sL --retry 5 -r {o}-{e} -o /tmp/c '{src}'; ls -l /tmp/h /tmp/c")
    d=open('/tmp/c','rb').read();k=bytes.fromhex('060e2b34020501010d0103010401')  # generic container system item: start of an edit unit
    i=d.find(k);j=d.find(bytes.fromhex('060e2b34010201010d01030115'));log.write(f'sys {i} pic {j}\n')
    h=open('/tmp/h','rb').read();hi=h.find(k);hj=h.find(bytes.fromhex('060e2b34010201010d01030115'));log.write(f'h {hi} {hj}\n')
    s=i if i>=0 else j;hs=hi if hi>=0 else hj;open('/tmp/v.mxf','wb').write(h[:hs]+d[s:])
    sh("ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -of compact /tmp/v.mxf")
    sh(f"ffmpeg -v error -y -fflags +genpts -err_detect ignore_err -i /tmp/v.mxf -map 0:v:0 -vf \"{J['vf']}\" -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p {O}/g{int(a):04d}.mp4; ls -l {O}; ffprobe -v error -show_entries format=duration -of csv=p=0 {O}/g{int(a):04d}.mp4")
    if not os.path.exists(f'{O}/g{int(a):04d}.mp4') or os.path.getsize(f'{O}/g{int(a):04d}.mp4')<200000:  # fallback: raw mpeg2 elementary stream
        sh(f"ffmpeg -v error -y -f mpegvideo -framerate 60000/1001 -i /tmp/c -vf \"{J['vf']}\" -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p {O}/g{int(a):04d}.mp4; ls -l {O}")
if J.get('tr'):
    subprocess.run([sys.executable,'-m','pip','install','-q','faster-whisper','numpy'])
    sh("ffmpeg -v error -y -i /tmp/v -ac 1 -ar 16000 -f f32le /tmp/a.raw; ffmpeg -v error -y -i /tmp/v -vn -ac 1 -b:a 128k "+O+"/a.mp3")
    import numpy as np
    from faster_whisper import WhisperModel
    res=[[round(w.start,2),round(w.end,2),w.word.strip()] for s in WhisperModel('small.en',device='cpu',compute_type='int8').transcribe(np.fromfile('/tmp/a.raw',np.float32),word_timestamps=True,condition_on_previous_text=False)[0] for w in s.words]
    json.dump(res,open(O+'/words.json','w'))
if J['kind']=='tex':
    subprocess.run([sys.executable,'-m','pip','install','-q','pillow'])
    B='https://eoimages.gsfc.nasa.gov/images/imagerecords/73000/73776/world.topo.bathy.200408.3x'
    sh(f"curl -sL --retry 4 -o /tmp/g.jpg {B}5400x2700.jpg; curl -sL --retry 4 -o /tmp/a1.png {B}21600x21600.A1.png; ls -l /tmp/g.jpg /tmp/a1.png; cp /tmp/g.jpg {O}/globe.jpg")
    from PIL import Image
    Image.MAX_IMAGE_PIXELS=None
    im=Image.open('/tmp/a1.png').convert('RGB');P=240;im.crop(((180-125)*P,(90-45)*P,(180-105)*P,(90-30)*P)).save(O+'/west.jpg',quality=93)
    im.resize((5400,5400),Image.LANCZOS).crop((40*60,20*60,90*60,75*60)).save(O+'/us.jpg',quality=92)
if J['kind']=='peek':
    sh(f"curl -sL --retry 5 -o /tmp/v '{J['url']}'");sh("ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_aspect_ratio:format=duration,bit_rate -of compact /tmp/v")
    for t in J['t']:sh(f"ffmpeg -v error -y -ss {t} -i /tmp/v -frames:v 1 -q:v 2 {O}/p{t}.jpg")
    sh(f"ffmpeg -v error -y -i /tmp/v -vf \"fps=1/4,scale=200:150,drawtext=text='%{{pts\\:flt}}':fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=16x14\" -frames:v 1 -q:v 4 {O}/s.jpg")
if J['kind']=='get':
    for n,u in J['urls'].items():sh(f"curl -sL --retry 4 -m 900 -o {O}/{n} '{u}'; ls -l {O}/{n}")
if J['kind']=='tex2':
    subprocess.run([sys.executable,'-m','pip','install','-q','pillow'])
    B='https://eoimages.gsfc.nasa.gov/images/imagerecords/73000/73776/world.topo.bathy.200408.3x'
    sh(f"curl -L --retry 3 -m 600 -o /tmp/g.jpg {B}21600x10800.jpg 2>&1 | tail -c 300; ls -l /tmp/g.jpg; curl -L --retry 3 -m 1200 -o /tmp/a1.png {B}21600x21600.A1.png 2>&1 | tail -c 300; ls -l /tmp/a1.png")
    from PIL import Image
    Image.MAX_IMAGE_PIXELS=None
    try:g=Image.open('/tmp/g.jpg').convert('RGB');g.resize((8192,4096),Image.LANCZOS).save(O+'/globe.jpg',quality=92);P=60;g.crop((50*P,30*P,120*P,75*P)).save(O+'/us.jpg',quality=93)
    except Exception as e:log.write(repr(e))
    try:im=Image.open('/tmp/a1.png').convert('RGB');P=240;im.crop((55*P,45*P,75*P,60*P)).save(O+'/west.jpg',quality=93)
    except Exception as e:log.write(repr(e))
if J['kind']=='raw':
    sh(f"curl -sL --retry 4 -o {O}/a.mpeg https://archive.org/download/Operatio1955/Operatio1955.mpeg; curl -sL --retry 4 -o {O}/c.mpg https://archive.org/download/CEP_00_071/CEP_00_071.mpg; ls -l {O}")
    sh(f"cd {O} && split -b 90m a.mpeg a.part. ; rm -f a.mpeg; ls -l")
    M=json.load(open('jobs/aa/extra.json'))
    for n,u in M.items():sh(f"curl -sL --retry 4 -m 900 -o {O}/{n} '{u}'; ls -l {O}/{n}")

if J['kind']=='batch':
    P=[sys.executable,'-m','pip','install','-q'];subprocess.run(P+['torch','--index-url','https://download.pytorch.org/whl/cpu']);subprocess.run(P+['numpy','opencv-python-headless','openvino'])
    import time
    X=json.load(open('jobs/aa/list.json'));F={}
    for n in J['ids']:
        j=X[n];u=j['url']
        if u not in F:F[u]=f'/tmp/src{len(F)}';subprocess.run(['curl','-sL','--retry','5','-o',F[u],u])
        j=dict(j,url=F[u]);o=f'output/aa/{n}';os.makedirs(o,exist_ok=True);t=time.time()
        p=subprocess.run([sys.executable,'tools/aa/enh.py',json.dumps(j),o],capture_output=True,text=True);open(o+'/log.txt','w').write((p.stdout+p.stderr)[-3000:]+f'\n{time.time()-t:.0f}s')
if J['kind']=='usgs':
    subprocess.run([sys.executable,'-m','pip','install','-q','numpy','opencv-python-headless']);sh(f"{sys.executable} tools/aa/usgs.py {O}; ls -l {O}")
if J['kind']=='wiki':
    import urllib.request,urllib.parse,time
    H={'User-Agent':'ArchiveAmericaBot/1.0 (github.com/visualdeenbusiness-commits/My-Videos-2)'}
    def api(**q):return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(q,format='json',action='query')),headers=H),timeout=60))
    out=[]
    for k,q in J['q'].items():
        try:
            import time;time.sleep(3)#w
            r=api(generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=8,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=500)['query']['pages'].values()
            for i,p in enumerate(sorted(r,key=lambda p:p['index'])):
                n=p['imageinfo'][0];e=n['extmetadata'];g=lambda x:re.sub('<[^>]+>','',str(e.get(x,{}).get('value','')))[:500]
                out.append(dict(k=k,i=i,t=p['title'],w=n['width'],h=n['height'],url=n['url'],lic=g('LicenseShortName'),artist=g('Artist'),date=g('DateTimeOriginal'),credit=g('Credit'),desc=g('ImageDescription')))
                sh(f"curl -sL --retry 3 -A '{H['User-Agent']}' -o {O}/{k}{i}.jpg '{n.get('thumburl')}'")
        except Exception as x:log.write(k+repr(x)+'\n')
    json.dump(out,open(O+'/i.json','w'),indent=1)
if J['kind']=='photos':
    for n,u in J['urls'].items():sh(f"curl -sL --retry 4 -A 'ArchiveAmericaBot/1.0' -o /tmp/{n} '{u}'; ls -l /tmp/{n}; ffmpeg -v error -y -i /tmp/{n} -vf \"scale='min(3600,iw)':-2\" -q:v 2 {O}/{n}.jpg; ls -l {O}")

if J['kind']=='ph':  # CC0 models and textures from Poly Haven
    import urllib.request
    H={'User-Agent':'ArchiveAmerica/1.0'}
    def api(p):return json.load(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/'+p,headers=H),timeout=60))
    if J.get('list'):
        m=api('assets?t=models');json.dump({k:[v['name'],v.get('tags',[])[:8]] for k,v in m.items()},open(O+'/models.json','w'))
    for n in J.get('models',[]):
        try:
            g=api('files/'+n)['gltf'];r='1k' if '1k' in g else list(g)[0];g=g[r]['gltf'];d=f'{O}/{n}';os.makedirs(d,exist_ok=True)
            for p,u in [(n+'.gltf',g['url'])]+[(p,x['url']) for p,x in g['include'].items()]:
                os.makedirs(os.path.dirname(f'{d}/{p}') or d,exist_ok=True);sh(f"curl -sL --retry 3 -A ArchiveAmerica -o '{d}/{p}' '{u}'")
        except Exception as e:log.write(n+repr(e)+'\n')
    for n in J.get('tex',[]):
        try:
            f=api('files/'+n);d=f'{O}/{n}';os.makedirs(d,exist_ok=True)
            for k,o in(('Diffuse','d'),('Rough','r'),('nor_gl','n')):
                if k in f:u=f[k]['2k']['jpg']['url'];sh(f"curl -sL --retry 3 -A ArchiveAmerica -o {d}/{o}.jpg '{u}'")
        except Exception as e:log.write(n+repr(e)+'\n')
if J['kind']=='b3d':  # cinematic 3D frames
    import glob
    py=sorted(glob.glob('/opt/hostedtoolcache/Python/3.13*/x64/bin/python3'))
    if not py:sh("curl -LsSf https://astral.sh/uv/install.sh | sh; ~/.local/bin/uv python install 3.13");py=[subprocess.run("~/.local/bin/uv python find 3.13",shell=True,capture_output=True,text=True).stdout.strip()]
    sh("sudo apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libsm6 libxkbcommon0 >/dev/null");sh(f"{py[-1]} -m venv /tmp/v; /tmp/v/bin/pip install -q bpy==5.1.2 numpy 2>&1 | tail -2; mkdir -p /tmp/f; bash tools/aa/b3/ext.sh /tmp/btex")
    a,b=J['fr'];p=subprocess.run(['/tmp/v/bin/python','tools/aa/b3/b3.py',J['scene'],'tools/aa/b3/keys.json','/tmp/btex',str(J.get('w',1088)),str(J.get('h',612)),str(J.get('spp',24)),f'{a}:{b}','/tmp/f'],capture_output=True,text=True)
    log.write('\n'.join(l for l in (p.stdout+p.stderr).split('\n') if l.startswith('RT') or 'rror' in l)[-6000:]+(p.stderr[-1500:]))
    sh(f"ffmpeg -v error -y -framerate 30 -start_number {a} -i /tmp/f/{J['scene']}_%04d.jpg -c:v libx264 -preset slow -crf 11 -pix_fmt yuv420p {O}/{J['scene']}_{a:04d}.mp4; ls -l {O}")
if J['kind']=='find':  # search archive.org for footage and list files, licence, description
    import urllib.request,urllib.parse,time
    def get(u):
        for _ in range(3):
            try:return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'ArchiveAmerica/1.0'}),timeout=90))
            except Exception as e:err=repr(e);time.sleep(4)
        log.write(u+err+'\n');return {}
    R={}
    for name,qs in J['q'].items():
        seen={}
        for q in qs:
            d=get('https://archive.org/advancedsearch.php?'+urllib.parse.urlencode([('q',f'({q}) AND mediatype:movies'),('rows','14'),('output','json'),('sort[]','downloads desc')]+[('fl[]',f) for f in('identifier','title','date','creator','collection','licenseurl','downloads','runtime')]))
            for x in d.get('response',{}).get('docs',[]):seen[x['identifier']]=x
        for k,x in seen.items():
            m=get('https://archive.org/metadata/'+k);x['desc']=re.sub('<[^>]+>',' ',str(m.get('metadata',{}).get('description','')))[:500];x['rights']=str(m.get('metadata',{}).get('rights',''))[:150]
            x['files']=[(f['name'],round(float(f.get('size',0))/1e6),f.get('length'),f.get('height')) for f in m.get('files',[]) if f['name'].lower().endswith(('.mpeg','.mpg','.mp4','.mov','.avi','.mkv','.webm','.ogv'))][:6]
        R[name]=seen
    json.dump(R,open(O+'/found.json','w'),indent=0)
if J['kind']=='proxy':  # small viewing copy with exact frame times, sound and transcript
    sh(f"curl -sL --retry 5 -C - -o /tmp/v '{J['url']}'; ls -l /tmp/v")
    sh("ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_aspect_ratio:format=duration -of compact /tmp/v")
    sh(f"ffmpeg -v error -y -i /tmp/v -vf scale=-2:270 -an -c:v libx264 -preset fast -crf 27 -pix_fmt yuv420p {O}/p.mp4; ffmpeg -v error -y -i /tmp/v -vn -ac 1 -b:a 128k {O}/a.mp3; ls -l {O}")
    if J.get('words'):
        subprocess.run([sys.executable,'-m','pip','install','-q','faster-whisper','numpy']);sh("ffmpeg -v error -y -i /tmp/v -ac 1 -ar 16000 -f f32le /tmp/a.raw")
        import numpy as np
        from faster_whisper import WhisperModel
        json.dump([[round(w.start,2),round(w.end,2),w.word.strip()] for s in WhisperModel('small.en',device='cpu',compute_type='int8').transcribe(np.fromfile('/tmp/a.raw',np.float32),word_timestamps=True,condition_on_previous_text=False)[0] for w in s.words],open(O+'/words.json','w'))
if J['kind']=='tex3':  # regional crops of the NASA Blue Marble (public domain): name -> lon0,lon1,lat0,lat1
    for n,(a,b,c,d) in J['r'].items():
        for lay in('BlueMarble_ShadedRelief_Bathymetry','BlueMarble_NextGeneration'):
            sh(f"curl -sL --retry 4 -m 300 -o {O}/{n}.jpg 'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS={lay}&STYLES=&FORMAT=image/jpeg&SRS=EPSG:4326&BBOX={a},{c},{b},{d}&WIDTH={int((b-a)*56)}&HEIGHT={int((d-c)*56)}'; file {O}/{n}.jpg; ls -l {O}/{n}.jpg")
            if os.path.exists(f'{O}/{n}.jpg') and os.path.getsize(f'{O}/{n}.jpg')>200000:break
if J['kind']=='restore':  # exact pieces of a film, cleaned and sharpened
    P=[sys.executable,'-m','pip','install','-q'];subprocess.run(P+['torch','--index-url','https://download.pytorch.org/whl/cpu']);subprocess.run(P+['numpy','opencv-python-headless','openvino'])
    import time
    loc={}
    for f,x in J['film'].items():
        p=f'/tmp/{f}.src'
        if '.mov' not in x['url']:
            r=[subprocess.run(['curl','-sL','-f','-C','-','--connect-timeout','15','--speed-limit','400000','--speed-time','12','-m','600','-o',p,x['url']]) for _ in [0]][0];n_=0
            while r.returncode and n_<60:n_+=1;time.sleep(2);r=subprocess.run(['curl','-sL','-f','-C','-','--connect-timeout','15','--speed-limit','400000','--speed-time','12','-m','600','-o',p,x['url']])
            log.write(f'{f} tries {n_}\n');log.flush();r=r;loc[f]=p if r.returncode==0 and os.path.getsize(p)>5e6 else x['url']
        else:loc[f]=x['url']
    for f,a,b in J['spans']:
        x=J['film'][f];o=O+'/'+f;os.makedirs(o,exist_ok=True);n=f'g{round(a*100):07d}_{round(b*100):07d}';t=time.time()
        for k in range(3):
            p=subprocess.run([sys.executable,'tools/aa/enh.py',json.dumps(dict(url=loc[f],a=a,b=b,vf=x['vf'],ar=x['ar'],mix=x['mix'],h=720,raw=1,crf=17,name=n)),o],capture_output=True,text=True)
            if os.path.exists(f'{o}/{n}.mp4') and os.path.getsize(f'{o}/{n}.mp4')>3000:break
            time.sleep(5)
        log.write(f'{n} {time.time()-t:.0f}s '+(p.stdout+p.stderr)[-250:].replace('\n',' ')+'\n');log.flush()
if J['kind']=='get':  # his own music tracks
    for n,u in J['urls'].items():sh(f"curl -sL --retry 4 -o {O}/{n} '{u}'; ls -l {O}/{n}")
