#!/bin/bash
# preview frames of Night 8: 3 scenes in parallel
cd /home/claude/work
{
echo "s1 0.0 0.5 1.5 2.2"
echo "s2 0.3 1.0 1.8 2.4"
echo "s3 0.3 1.0 1.8 2.5"
echo "s4 0.3 1.0 1.8 2.5"
echo "s5 0.3 1.2 2.2 3.0"
echo "s6 0.3 1.2 2.2 3.0"
echo "s7 0.3 1.0 1.6 2.1"
echo "s8 0.3 0.9 1.5 2.0"
echo "s9 0.3 1.2 2.2 3.0"
echo "s10 0.3 0.8 1.4 2.0"
echo "s11 0.3 1.2 2.2 3.5 4.9 6.0"
} | xargs -P 3 -L 1 bash -c 'VOTE=1 CTA=SUBSCRIBE OPT="Give my blood|Run away" python3 ep18.py $0 "$@" 2>&1 | tail -5'
echo PREVDONE
