# unpack the picture sequences a scene needs: ext.sh dest scene
D=$1; mkdir -p $D; cp $(dirname $0)/tex/*.jpg $D/
for f in $(dirname $0)/tex/*.mp4; do n=$(basename $f .mp4); mkdir -p $D/$n; [ -f $D/$n/0001.jpg ] || ffmpeg -v error -i $f -q:v 2 $D/$n/%04d.jpg; done
