#!/bin/bash
# 매일 아침 8시에 뉴스를 자동 수집하는 크론 잡 등록
# 사용법: ./setup_daily_news_cron.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NEWS_SCRIPT="$SCRIPT_DIR/daily_news.py"

if [ ! -f "$NEWS_SCRIPT" ]; then
    echo "❌ 스크립트를 찾을 수 없습니다: $NEWS_SCRIPT"
    exit 1
fi

# 실행 권한 부여
chmod +x "$NEWS_SCRIPT"

CRON_LINE="0 8 * * * /usr/bin/python3 $NEWS_SCRIPT >> ~/Library/Logs/daily_news.log 2>&1"

# 기존 등록 여부 확인
if crontab -l 2>/dev/null | grep -q "daily_news.py"; then
    echo "⚠️  이미 등록되어 있습니다."
    echo "현재 크론 설정:"
    crontab -l | grep "daily_news"
    echo ""
    read -p "다시 등록할까요? (y/n): " answer
    if [ "$answer" != "y" ]; then
        echo "취소되었습니다."
        exit 0
    fi
    # 기존 항목 제거 후 재등록
    crontab -l 2>/dev/null | grep -v "daily_news.py" | crontab -
fi

# 크론 등록
(crontab -l 2>/dev/null; echo "$CRON_LINE") | crontab -

echo "✅ 크론 잡 등록 완료!"
echo "   매일 오전 8시에 뉴스를 수집합니다."
echo "   로그: ~/Library/Logs/daily_news.log"
echo ""
echo "지금 바로 실행하려면:"
echo "   python3 $NEWS_SCRIPT"
