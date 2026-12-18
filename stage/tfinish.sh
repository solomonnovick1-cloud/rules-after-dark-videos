#!/bin/bash
cd /home/claude/work; mkdir -p out /tmp/claude-0
N=$1; NAME=$2
for i in $(seq 1 11); do echo "file 'scenes_t$N/s$i.mp4'"; done > list_t$N.txt
ffmpeg -y -hide_banner -loglevel error -f concat -safe 0 -i list_t$N.txt -c copy /tmp/claude-0/tconcat$N.mp4
ffmpeg -y -hide_banner -loglevel error -i /tmp/claude-0/tconcat$N.mp4 -i trial${N}_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -af "volume=2dB,alimiter=limit=0.80:level=disabled" -shortest out/trial-$N-$NAME.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact out/trial-$N-$NAME.mp4
