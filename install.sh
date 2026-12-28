#!/bin/sh
set -e
cd "$(dirname "$0")"

command -v docker >/dev/null || { echo "Docker ontbreekt / missing: install the LibreELEC Docker add-on and reboot."; exit 1; }

[ -f /storage/voicesearch.conf ] || cp voicesearch.conf /storage/
. /storage/voicesearch.conf

cp voicesearch.py /storage/
ln -sf "$(command -v aplay)" /storage/arecord

docker rm -f whisper >/dev/null 2>&1 || true
docker run -d --name whisper --restart unless-stopped -p 127.0.0.1:9000:9000 \
  -e ASR_ENGINE=faster_whisper -e ASR_MODEL="$MODEL" -e ASR_QUANTIZATION=int8 \
  -v /storage/whisper-cache:/root/.cache \
  onerahmet/openai-whisper-asr-webservice:latest

mkdir -p /storage/.config/system.d
cp voicesearch.service /storage/.config/system.d/
systemctl daemon-reload
systemctl enable /storage/.config/system.d/voicesearch.service
systemctl restart voicesearch

echo "Klaar / Done. Model download: docker logs -f whisper"
