#!/bin/bash
python3 "$@"
pinctrl set 26,19,20,21,22,27,24,23 op dl
echo "[run.sh] motor pins LOW"
