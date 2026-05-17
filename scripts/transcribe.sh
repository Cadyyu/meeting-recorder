#!/bin/bash
# Whisper로 음성 파일을 텍스트로 변환
# 사용법: ./transcribe.sh <입력파일.wav> [출력파일.txt]

INPUT="$1"
if [ -z "$INPUT" ]; then
    echo "사용법: $0 <음성파일> [출력파일.txt]"
    exit 1
fi

SAVE_DIR=~/Library/Mobile\ Documents/com~apple~CloudDocs/cloude\ folder
mkdir -p "$SAVE_DIR"

BASENAME=$(basename "${INPUT%.*}")
OUTPUT="${2:-$SAVE_DIR/${BASENAME}_transcript.txt}"

echo "⏳ 텍스트로 변환 중... (파일 길이에 따라 1-5분 소요될 수 있어요)"
echo ""

# base 모델: 속도/정확도 균형
# language ko: 한국어 우선 (영어 혼용도 인식)
whisper "$INPUT" \
    --model base \
    --language ko \
    --output_format txt \
    --output_dir "$(dirname "$OUTPUT")" 2>/dev/null

# Whisper는 입력 파일명 기반으로 .txt를 자동 생성
WHISPER_OUT="${BASENAME}.txt"
if [ -f "$WHISPER_OUT" ] && [ "$WHISPER_OUT" != "$OUTPUT" ]; then
    mv "$WHISPER_OUT" "$OUTPUT"
fi

if [ -f "$OUTPUT" ]; then
    echo "✅ 변환 완료: $OUTPUT"
    echo "OUTPUT_FILE=$OUTPUT"
else
    echo "❌ 변환 실패. 파일을 확인해주세요: $INPUT"
    exit 1
fi
