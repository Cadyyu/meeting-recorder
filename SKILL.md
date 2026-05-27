---
name: meeting-recorder
description: 회의나 강의가 시작될 때 녹음 여부를 물어보고, 녹음 후 한국어로 핵심 결정사항과 액션 아이템을 요약해주는 스킬. "회의 시작", "강의 시작", "녹음해줘", "회의 기록해줘", "meeting start", "lecture start", "record meeting", "/meeting", "/lecture" 같은 말이 나오면 반드시 이 스킬을 사용한다. 텍스트 형태의 회의록이나 녹취록을 붙여넣거나 파일로 줄 때도 이 스킬을 사용해서 요약한다. 회의나 강의 관련 키워드가 나오면 적극적으로 이 스킬을 발동한다. 또한 "오늘 뉴스", "뉴스 보여줘", "장애인 뉴스", "daily news" 같은 말이 나오면 daily_news.py를 실행하여 뉴스를 수집한다.
---

# 회의/강의 녹음 및 요약 스킬

회의나 강의가 시작될 때 녹음을 도와주고, 완료 후 한국어로 핵심만 요약해준다.

## 저장 위치

모든 파일은 **iCloud "cloude folder"** 에 저장한다:
```
~/Library/Mobile Documents/com~apple~CloudDocs/cloude folder/
```

파일명 규칙:
- 녹음: `meeting-YYYYMMDD.wav`
- 녹취록: `meeting-YYYYMMDD_transcript.txt`
- 요약: `meeting-YYYYMMDD.md`

같은 날 여러 번 녹음할 경우 `meeting-YYYYMMDD-2.md`, `meeting-YYYYMMDD-3.md` 형식으로 번호를 붙인다.

---

## 플로우 개요

1. 사용자가 회의/강의 시작을 알리면 → 녹음 여부 확인
2. 녹음 선택 시 → 필수 도구 확인 후 녹음 시작
3. 녹음 완료 후 → Whisper로 텍스트 변환
4. 텍스트 → 한국어 요약 생성
5. 녹음 파일 + 요약 파일 → iCloud "cloude folder"에 저장

텍스트 형태의 회의록/녹취록을 직접 받은 경우 → 4단계(요약)부터 시작

---

## 1단계: 녹음 여부 확인

회의/강의 시작이 감지되면 즉시 물어본다:

```
🎙️ 회의/강의를 감지했어요.
녹음할까요?

[y] 녹음 시작
[n] 녹음 없이 나중에 텍스트로 붙여넣기
```

---

## 2단계: 도구 확인 및 설치 안내

녹음을 선택하면 `scripts/check_tools.sh`를 실행해서 필요 도구를 확인한다.

### 필요 도구
- **ffmpeg**: 마이크 녹음용
- **whisper**: 음성→텍스트 변환용 (openai-whisper 패키지)

### 도구가 없을 때 안내 메시지
```
필요한 도구가 없어요. 아래를 설치해주세요:

# ffmpeg 설치 (Homebrew)
brew install ffmpeg

# Whisper 설치
pip install openai-whisper

설치 후 다시 시도해주세요.
```

---

## 3단계: 녹음 시작

도구가 모두 있으면 `scripts/record.sh`를 실행한다.

- 저장 위치: `~/Library/Mobile Documents/com~apple~CloudDocs/cloude folder/`
- 파일명 형식: `meeting-YYYYMMDD.wav`
- 종료: Ctrl+C를 누르면 녹음 완료

```
🔴 녹음 중... (Ctrl+C로 종료)
```

---

## 4단계: 텍스트 변환 (Whisper)

녹음 완료 후 `scripts/transcribe.sh`로 변환한다.

- Whisper 모델: `base` (속도/정확도 균형, 처음 실행 시 자동 다운로드)
- 언어 힌트: `--language ko` (한국어 우선, 영어 혼용도 인식)
- 출력: `meeting-YYYYMMDD_transcript.txt` → iCloud "cloude folder"에 저장

변환 중에는 진행 상황을 알려준다:
```
⏳ 텍스트로 변환 중... (1-2분 소요될 수 있어요)
```

---

## 5단계: 한국어 요약 생성

변환된 텍스트(또는 직접 받은 회의록)를 읽고 아래 형식으로 요약한다.

### 요약 형식

```markdown
# 회의/강의 요약
**일시**: YYYY년 MM월 DD일  
**소요시간**: XX분  
**참석자**: (있을 경우 기재)

---

## 핵심 결정사항
- [결정 1]
- [결정 2]

## 액션 아이템
| 담당자 | 할 일 | 기한 |
|--------|-------|------|
| 홍길동 | 보고서 작성 | 금요일 |
| 미정 | 서버 점검 | 다음 주 |

## 주요 논의사항 (선택)
- [중요하지만 결정되지 않은 사항]

---
*원본 녹취록: `meeting_YYYYMMDD_HHMMSS_transcript.txt`*
```

### 실제 출력 예시 (2024-12-15 마케팅팀 주간 회의)

```markdown
# 회의/강의 요약
**일시**: 2024년 12월 15일  
**소요시간**: 45분  
**참석자**: 김팀장, 박대리, 이사원, 최대리

---

## 핵심 결정사항
- Q1 마케팅 예산 **1억 1천만원** 확정 (작년 대비 약 10% 증가)
- 인플루언서 예산 3천만원 → **1천만원**으로 축소, 나머지 디지털 광고 집중
- SNS: **인스타그램 릴스 + 유튜브 쇼츠** 위주 전환, 텍스트는 링크드인만 유지

## 액션 아이템
| 담당자 | 할 일 | 기한 |
|--------|-------|------|
| 박대리 | 예산 시트 업데이트 후 공유 | 다음 주 수요일 (12/18) |
| 이사원 | 릴스 위주 콘텐츠 캘린더 초안 | 이번 주 금요일 (12/20) |
| 최대리 | 유튜브 쇼츠 편집 외주 업체 미팅 일정 조율 | 다음 주 중 |
| 박대리 | 3월 오프라인 이벤트 강남 장소 후보 2-3곳 견적 조사 | 이번 주 금요일 (12/20) |

## 주요 논의사항
- 인플루언서 마케팅 효과 미흡 (작년 3천만원 집행 대비 성과 낮음) → 예산 대폭 축소 결정
- 경쟁사 동향: 릴스/쇼츠 단편 영상 콘텐츠 집중 추세

---
*원본 녹취록: 텍스트 직접 입력*
```

### 요약 규칙
- **항상 한국어로** 작성 (원본이 영어여도 한국어로)
- 담당자가 명확하지 않으면 "미정"으로 표기
- 기한이 언급되지 않으면 "미정"으로 표기
- 불필요한 잡담, 인사말은 제외
- 결정사항이 없으면 "결정사항 없음"으로 명시

### 저장
- 요약 파일명: `meeting-YYYYMMDD.md`
- 저장 위치: `~/Library/Mobile Documents/com~apple~CloudDocs/cloude folder/`
- 같은 날 여러 번이면 `meeting-YYYYMMDD-2.md` 형식으로

---

## 텍스트 회의록 직접 받은 경우

파일이나 붙여넣기로 텍스트를 받으면 바로 요약만 실행한다.  
`meeting-YYYYMMDD.md`로 iCloud "cloude folder"에 저장한다.

---

## 완료 메시지

```
✅ 완료!

📁 iCloud "cloude folder"에 저장됨:
  - 녹음: meeting-20241215.wav
  - 녹취록: meeting-20241215_transcript.txt  
  - 요약: meeting-20241215.md
```

---

## 매일 아침 뉴스 수집

### 기능 개요
- **대한민국 뉴스** 5개 + **장애인 뉴스** 5개를 매일 수집
- RSS 피드 기반으로 외부 API 키 불필요
- 결과를 `news-YYYYMMDD.md`로 iCloud "cloude folder"에 저장

### 수동 실행
```bash
python3 scripts/daily_news.py
```

### 자동 실행 (크론 등록 — 매일 오전 8시)
```bash
bash scripts/setup_daily_news_cron.sh
```

### 뉴스 소스
| 카테고리 | 소스 |
|----------|------|
| 대한민국 뉴스 | BBC 코리아, 연합뉴스, KBS 뉴스, 동아일보, 중앙일보, 경향신문, 한겨레 |
| 장애인 뉴스 | 에이블뉴스, 비마이너, 웰페어뉴스, 뉴스FS |

### 출력 형식
```markdown
# 📰 오늘의 뉴스 — 2025년 01월 15일

## 🇰🇷 대한민국 뉴스 (상위 5개)
### 1. [뉴스 제목]
> 발행일
내용 요약...
🔗 링크

## ♿ 장애인 뉴스 (상위 5개)
### 1. [뉴스 제목]
...
```

### 저장 위치
- 기본: `~/Library/Mobile Documents/com~apple~CloudDocs/cloude folder/news-YYYYMMDD.md`
- iCloud 없는 환경: `~/Documents/daily-news/news-YYYYMMDD.md`
- 같은 날 재실행 시: `news-YYYYMMDD-2.md` 형식으로 번호 자동 부여
