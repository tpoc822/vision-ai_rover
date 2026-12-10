#!/bin/bash
for p in 26 19 20 21 22 27 24 23; do pinctrl set $p op dl; done
echo "all motor pins LOW"
