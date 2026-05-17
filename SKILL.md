---
name: meeting-recorder
description: 회의나 강의가 시작될 때 녹음 여부를 물어보고, 녹음 후 한국어로 핵심 결정사항과 액션 아이템을 요약해주는 스킬. "회의 시작", "강의 시작", "녹음해줘", "회의 기록해줘", "meeting start", "lecture start", "record meeting", "/meeting", "/lecture" 같은 말이 나오면 반드시 이 스킬을 사용한다. 텍스트 형태의 회의록이나 녹취록을 붙여넣거나 파일로 줄 때도 이 스킬을 사용해서 요약한다. 회의나 강의 관련 키워드가 나오면 적극적으로 이 스킬을 발동한다.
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
