#!/bin/bash
# Бас пен иықты фоннан бөлу — жоғарғы сары сөз бастың артында тұру үшін
for k in 0 1 2 3; do python3 mask.py $k >/dev/null 2>mask$k.log & done; wait
a=$(ls media/frames | wc -l); b=$(ls media/mask | wc -l); echo "кадр $a, маска $b"; [ $a = $b ]
