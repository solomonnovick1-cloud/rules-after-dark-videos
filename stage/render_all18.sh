#!/bin/bash
# renders all scenes of Night 8 (s1-s10 shared + the two s11 end-card variants), 3 in parallel
cd /home/claude/work
mkdir -p scenes18
OPTS="Give my blood|Run away"
{
  echo "s11 YT"
  echo "s11 TT"
  for k in s7 s5 s9 s3 s1 s2 s4 s6 s8 s10; do echo "$k X"; done
} | OPTS="$OPTS" xargs -P 3 -L 1 bash -c '
if [ "$1" = "YT" ]; then VOTE=1 CTA=SUBSCRIBE OPT="$OPTS" python3 ep18.py $0
elif [ "$1" = "TT" ]; then VOTE=1 CTA=FOLLOW OPT="$OPTS" python3 ep18.py $0
else VOTE=1 python3 ep18.py $0; fi'
echo ALLDONE
