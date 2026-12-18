#!/bin/bash
# concat + mux both versions of the FINALE (no posting)
cd /home/claude/work
mkdir -p out /tmp/claude-0
{ for i in $(seq 1 10); do echo "file 'scenes19/s$i.mp4'"; done; echo "file 'scenes19/s11_SUBSCRIBE.mp4'"; } > list_YT19.txt
{ for i in $(seq 1 10); do echo "file 'scenes19/s$i.mp4'"; done; echo "file 'scenes19/s11_FOLLOW.mp4'"; } > list_TT19.txt
for v in YT TT; do
  if [ $v = YT ]; then O=out/night-08-finale-youtube.mp4; else O=out/night-08-finale-tiktok.mp4; fi
  A=zombie8f_audio_vote.wav
  ffmpeg -y -hide_banner -loglevel error -f concat -safe 0 -i list_${v}19.txt -c copy /tmp/claude-0/concat19_$v.mp4
  ffmpeg -y -hide_banner -loglevel error -i /tmp/claude-0/concat19_$v.mp4 -i $A -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -af "volume=2dB,alimiter=limit=0.80:level=disabled" -shortest $O
  ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,nb_frames -of compact $O
done
