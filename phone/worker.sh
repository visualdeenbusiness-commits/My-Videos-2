#!/data/data/com.termux/files/usr/bin/bash
# Phone worker: watches the repo for phone/request.json, downloads the YouTube section on THIS phone
# (home/mobile IP), and pushes the small file back for the GitHub server to edit.
cd "$HOME/My-Videos-2" || exit 1
termux-wake-lock 2>/dev/null
echo "worker running"
while true; do
  git pull -q --rebase origin main 2>/dev/null
  if [ -f phone/request.json ]; then
    python - <<'PY' > /tmp/job.env
import json, shlex
r = json.load(open('phone/request.json'))
print('ID=%s URL=%s SEC=%s H=%s MODE=%s' % (shlex.quote(str(r['id'])), shlex.quote(r['url']), shlex.quote(r.get('section', '')), int(r.get('height', 720)), shlex.quote(r.get('mode', 'video'))))
PY
    . /tmp/job.env
    if [ "$ID" != "$(cat $HOME/.last_id 2>/dev/null)" ]; then
      echo "new job $ID"
      D=phone_out/$ID; mkdir -p "$D"
      if [ "$MODE" = "audio" ]; then
        yt-dlp -f "ba[abr<=64]/ba/worst" --js-runtimes node -o "$D/raw.%(ext)s" "$URL" > "$D/log.txt" 2>&1
        ffmpeg -y -loglevel error -i "$D"/raw.* -ac 1 -ar 16000 -b:a 32k "$D/audio.mp3" >> "$D/log.txt" 2>&1
        rm -f "$D"/raw.*
      else
        ARGS=(-f "bv*[height<=$H]+ba/b[height<=$H]" --merge-output-format mp4 --js-runtimes node -o "$D/source.%(ext)s")
        [ -n "$SEC" ] && ARGS+=(--download-sections "*$SEC" --force-keyframes-at-cuts)
        yt-dlp "${ARGS[@]}" "$URL" > "$D/log.txt" 2>&1
      fi
      ls -la "$D" >> "$D/log.txt"
      echo "$ID" > $HOME/.last_id
      git add -A phone_out && git commit -qm "phone job $ID" && git pull -q --rebase origin main && git push -q origin main
      echo "done $ID"
    fi
  fi
  sleep 30
done
