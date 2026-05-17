#!/bin/bash
# 마이크 녹음 (macOS)
# 사용법: ./record.sh [출력파일.wav]

SAVE_DIR=~/Library/Mobile\ Documents/com~apple~CloudDocs/cloude\ folder
mkdir -p "$SAVE_DIR"

DATE=$(date +"%Y%m%d")
BASE="$SAVE_DIR/meeting-${DATE}.wav"

# 같은 날 중복 파일이 있으면 번호 붙이기
OUTPUT="${1:-$BASE}"
if [ -z "$1" ] && [ -f "$OUTPUT" ]; then
    N=2
    while [ -f "$SAVE_DIR/meeting-${DATE}-${N}.wav" ]; do N=$((N+1)); done
    OUTPUT="$SAVE_DIR/meeting-${DATE}-${N}.wav"
fi

echo "🔴 녹음 중... (Ctrl+C로 종료)"
echo "   저장 위치: $OUTPUT"
echo ""

# macOS AVFoundation으로 기본 마이크 녹음
# :0 = 기본 오디오 입력 장치
ffmpeg -f avfoundation -i ":0" \
    -ar 16000 \
    -ac 1 \
    -y \
    "$OUTPUT" 2>/dev/null

echo ""
echo "✅ 녹음 완료: $OUTPUT"
echo "OUTPUT_FILE=$OUTPUT"
