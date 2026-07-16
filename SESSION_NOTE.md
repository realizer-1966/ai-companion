# AI Companion — Session Note (2026-07-16)

## 진행 상황
- **Lumina 프로젝트** 탐색 및 분석 후 삭제 완료
- **AI Companion App** (`companion_app.py`) 구조 분석 완료
- **LEGO Builder** (`lego-builder/`) 프로젝트 확인

## 파일 정리
- `companion_app.py` + `static/` → `/root/workspace/ai-companion/` 로 이동
- `persona_roadmap.py`, `persona_test.py` → `ai-companion/` 내부로 이동
- 워크스페이스 정리 완료 (2개 프로젝트: ai-companion, lego-builder)

## AI Companion 스펙 요약
- **스택**: FastAPI + Ollama Cloud (OpenAI 호환 API)
- **포터**: `http://localhost:8765`
- **기능**: 생년월일/띠/별자리/MBTI 기반 페르소나 엔진
- **UI**: 모바일 퍼스트, 한국어, 온보딩 + 채팅 화면
- **모델**: `gpt-oss:20b-cloud` (Ollama Cloud)

## 다음 단계 (미정)
- AI Companion 기능 확장 또는 수정
- LEGO Builder 3D 조립 앱 작업
