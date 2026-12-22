import json,os,subprocess,sys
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
