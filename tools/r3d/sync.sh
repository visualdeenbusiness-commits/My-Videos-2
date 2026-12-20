#!/bin/bash
# copy the current local 3D project into the repo tools folder
G=/home/claude/zz2/three/gb; D=/home/claude/mv3/tools/r3d
cp $G/project.json $G/lib_ubahn.js $G/city_data.js $G/lib_city.js $G/set_station.js $G/set_tunnel.js $G/set_cut.js $G/set_hall.js $G/body.js $G/tail.js $D/gb/
cp $G/lambert.js $G/lightpool.js /home/claude/zz2/three/glb_load.js /home/claude/zz2/three/da_common.js $D/
