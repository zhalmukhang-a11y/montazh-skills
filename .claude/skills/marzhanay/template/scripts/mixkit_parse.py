# usage: curl -s -A 'Mozilla/5.0' https://mixkit.co/free-stock-video/discover/<запрос>/ -o p.html && python3 -I scripts/mixkit_parse.py p.html
# Печатает id и название роликов. Скачать: https://assets.mixkit.co/videos/<id>/<id>-720.mp4
import re,sys
s=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
for m in re.finditer(r'href="/free-stock-video/([a-z0-9-]+)-(\d+)/"',s):
    print(m.group(2), m.group(1))
