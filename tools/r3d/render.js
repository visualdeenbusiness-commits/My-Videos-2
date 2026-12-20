// Render a "You built it" short.
// node render.js <projectDir> <cfg.json> still t1,t2,... <outPrefix>
// node render.js <projectDir> <cfg.json> video <frameFrom> <frameTo> <out.mp4>
// projectDir holds project.json ("files": scene scripts in load order) plus body.js / tail.js.
// Files not found in projectDir are taken from this scripts folder (common_head.js etc).
const path = require('path'), fs = require('fs'), { spawn } = require('child_process');
const PW = process.env.PLAYWRIGHT || '/opt/npm-tools/node_modules/playwright';
const { chromium } = require(PW);
const SK = __dirname;
(async () => {
  const proj = path.resolve(process.argv[2]); const cfg = JSON.parse(fs.readFileSync(process.argv[3])); const mode = process.argv[4];
  const pj = JSON.parse(fs.readFileSync(path.join(proj, 'project.json')));
  const three = process.env.THREE_JS || [path.join(proj, 'node_modules/three/build/three.min.js'), path.join(process.cwd(), 'node_modules/three/build/three.min.js')].find(f => fs.existsSync(f));
  if (!three) throw new Error('three.js not found: run  npm i three@0.160.0  in the project folder');
  const browser = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox', '--disable-dev-shm-usage'] });
  const page = await browser.newPage({ viewport: { width: 400, height: 400 } });
  page.on('console', m => { if (m.type() === 'error') console.log('PAGE', m.text()); }); page.on('pageerror', e => console.log('ERR', e.message));
  const font = fs.readFileSync(path.join(SK, 'Fredoka.ttf')).toString('base64');
  await page.setContent(`<html><head><style>@font-face{font-family:Fredoka;font-weight:300 700;src:url(data:font/ttf;base64,${font})}</style></head><body style="margin:0;font-family:Fredoka;font-weight:700">x<canvas id=gl width=${cfg.w} height=${cfg.h}></canvas><canvas id=out width=${cfg.w} height=${cfg.h}></canvas></body></html>`);
  await page.evaluate(() => document.fonts.load('700 40px Fredoka'));
  await page.addScriptTag({ path: three });
  await page.addScriptTag({ content: 'window.CFG=' + JSON.stringify(cfg) + ';' });
  for (const f of pj.files) { const p1 = path.join(proj, f), p2 = path.join(__dirname, f); await page.addScriptTag({ path: fs.existsSync(p1) ? p1 : p2 }); }
  await page.evaluate(async () => { if (window.READY) await window.READY; });
  const grab = async (t) => Buffer.from((await page.evaluate((t) => window.frame(t, .92), t)).split(',')[1], 'base64');
  if (mode === 'still') { for (const t of process.argv[5].split(',')) fs.writeFileSync(`${process.argv[6]}_${t}.jpg`, await grab(parseFloat(t))); }
  else { const f0 = +process.argv[5], f1 = +process.argv[6], outp = process.argv[7], tmp = outp.replace('.mp4', '.part.mp4');
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise(r => ff.on('close', r));
    for (let f = f0; f < f1; f++) { const b = await grab(f / 30); if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); const code = await done; if (code === 0) fs.renameSync(tmp, outp); console.log('exit', code); }
  await browser.close();
})();
