#!/bin/bash
# Скачивает Gilroy (ExtraBold, Light) из npm в a/. Шрифт платный для коммерции — скажи об этом пользователю.
set -e; cd "$(dirname "$0")/.."; [ -f a/Gilroy-ExtraBold.ttf ] && exit 0
T=$(mktemp -d); (cd $T && npm pack --silent @qpokychuk/gilroy >/dev/null 2>&1 && tar xzf *.tgz)
cp $T/package/src/Gilroy-ExtraBold.ttf $T/package/src/Gilroy-Light.ttf a/; rm -rf $T; echo "Gilroy готов"
