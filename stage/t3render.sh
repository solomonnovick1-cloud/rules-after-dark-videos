#!/bin/bash
# render all scenes of trial 3 variant $1 (A/B/C), 2 in parallel, then audio and mux
cd /home/claude/work
V=$1
seq 1 11 | sed 's/^/s/' | xargs -P 2 -I{} env TRIAL=3 VARIANT=$V python3 tep.py {}
case $V in A) M=tick;; B) M=drums;; C) M=pad;; esac
TRIAL=3 VARIANT=$V MUSIC=$M python3 tmix.py
mkdir -p out /tmp/claude-0
for i in $(seq 1 11); do echo "file 'scenes_t3$V/s$i.mp4'"; done > list_t3$V.txt
ffmpeg -y -hide_banner -loglevel error -f concat -safe 0 -i list_t3$V.txt -c copy /tmp/claude-0/t3concat$V.mp4
case $V in A) NM=tactical-map;; B) NM=cartoon-game;; C) NM=night-cinematic;; esac
ffmpeg -y -hide_banner -loglevel error -i /tmp/claude-0/t3concat$V.mp4 -i trial3${V}_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -af "volume=2dB,alimiter=limit=0.80:level=disabled" -shortest out/option3$V-$NM.mp4
python3 pacing.py check out/option3$V-$NM.mp4 | head -2
