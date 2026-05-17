#!/bin/bash
# 필수 도구 확인: ffmpeg, whisper

MISSING=()

if ! command -v ffmpeg &>/dev/null; then
    MISSING+=("ffmpeg")
fi

if ! command -v whisper &>/dev/null; then
    MISSING+=("whisper")
fi

if [ ${#MISSING[@]} -eq 0 ]; then
    echo "OK"
    exit 0
fi

echo "MISSING: ${MISSING[*]}"
echo ""
echo "설치 방법:"
for tool in "${MISSING[@]}"; do
    case $tool in
        ffmpeg)
            echo "  ffmpeg:  brew install ffmpeg"
            ;;
        whisper)
            echo "  whisper: pip install openai-whisper"
            ;;
    esac
done
exit 1
