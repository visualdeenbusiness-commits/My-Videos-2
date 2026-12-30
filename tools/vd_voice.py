"""Long narration in one steady voice, split over several machines (Visual Deen). jobs/vdvoice.json, shard number in argv[1]."""
import json,os,sys,time,subprocess,numpy as np,soundfile as sf,torch
from qwen_tts import Qwen3TTSModel
r=json.load(open("jobs/vdvoice.json"));sh=r["shards"][int(sys.argv[1])];names=sh.get("voices") or [sh["voice"]];M={};dirs=[]
torch.set_num_threads(os.cpu_count() or 4)
for name in names:
    v=r["voices"][name];out="output/%s_%s"%(r["id"],name);os.makedirs(out,exist_ok=True);dirs.append(out)
    if v["model"] not in M: M.clear();M[v["model"]]=Qwen3TTSModel.from_pretrained(v["model"],device_map="cpu",dtype=torch.float32)
    m=M[v["model"]];pr=m.create_voice_clone_prompt(ref_audio=v["ref"],ref_text=v["ref_text"]) if v.get("ref") else None
    for g in sh["groups"]:
        for k in range(r.get("takes",3)):
            t=time.time();torch.manual_seed(1000*k+g+r.get("seed",0));x=r["groups"][g]
            w,sr=m.generate_voice_clone(text=x,language="English",voice_clone_prompt=pr) if pr else m.generate_custom_voice(text=x,speaker=v["speaker"],language="English",instruct=v["instruct"])
            sf.write("%s/g%02d_%d.wav"%(out,g,k),np.asarray(w[0],dtype=np.float32),sr);print(name,g,k,"%.1fs in %.0fs"%(len(w[0])/sr,time.time()-t),flush=True)
g=lambda *a:subprocess.run(["git",*a])
g("config","user.name","voice-bot");g("config","user.email","bot@users.noreply.github.com");g("add",*dirs);g("commit","-q","-m","voice output %s shard %s"%(r["id"],sys.argv[1]))
for k in range(40):
    g("fetch","-q","--depth","20","origin","main")
    if g("rebase","-q","origin/main").returncode==0 and g("push","-q","origin","HEAD:main").returncode==0: break
    g("rebase","--abort");time.sleep(4+k%7)
