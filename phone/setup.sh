#!/data/data/com.termux/files/usr/bin/bash
set -e
read -rsp "Paste your GitHub token (hidden), then press Enter: " TOKEN </dev/tty; echo
cd "$HOME"
URL="https://$TOKEN@github.com/visualdeenbusiness-commits/My-Videos-2.git"
[ -d My-Videos-2 ] || git clone "$URL"
cd My-Videos-2
git remote set-url origin "$URL"
git config user.email "phone@local"; git config user.name "phone worker"
nohup bash phone/worker.sh > "$HOME/worker.log" 2>&1 &
echo "Worker started. Leave Termux open or in the background."
