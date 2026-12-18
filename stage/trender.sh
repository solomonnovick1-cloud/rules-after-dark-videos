#!/bin/bash
# render all 11 scenes of trial $1, 2 in parallel
cd /home/claude/work
seq 1 11 | sed 's/^/s/' | xargs -P 2 -I{} env TRIAL=$1 python3 tep.py {}
echo DONE $1
