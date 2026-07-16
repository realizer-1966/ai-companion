#!/usr/bin/env python3
"""LLM으로 실제 페르소나 대화 테스트하기"""
import subprocess
import json

def build_persona(birth, mbti, gender, name, relation):
    return {
        "name": name,
        "birth": birth,
        "mbti": mbti,
        "gender": gender,
        "relation": relation
    }

def persona_chat(persona_data, user_message):
    """페르소나 시스템 프롬프트 + 사용자 메시지로 LLM 호출"""
    year = persona_data["birth"][:4]
    month = persona_data["birth"][5:7]
    day = persona_data["birth"][8:10]
    
    system = f"""당신은 {persona_data['name']}입니다. {year}년생, MBTI는 {persona_data['mbti']}인 {persona_data['gender']}입니다.
당신은 사용자의 {persona_data['relation']}로서 대화합니다.
한국어로 자연스럽게 응답하고, 당신만의 개성과 감정을 가진 인물처럼 행동하세요.
"""
    prompt = f"""[SYSTEM]
{system}

[USER]
{user_message}

[{persona_data['name']}로서 응답]:"""
    
    # Hermes의 LLM 능력을 활용해 직접 응답 생성 (delegate_task로 subagent 호출)
    return prompt

# 테스트 케이스
personas = [
    build_persona("1998-04-15", "INFP", "여성", "지유", "친구"),
    build_persona("1995-10-22", "ENTJ", "남성", "태호", "연인"),
]

test_questions = [
    "요즘 너무 외로워... 무슨 말이라도 해줘",
    "내일 면접인데 너무 떨려. 어떻게 하면 좋을까?",
    "인생이 너무 의미없게 느껴져",
]

for p in personas:
    print(f"\n{'='*60}")
    print(f"👤 {p['name']} ({p['mbti']}, {p['relation']})")
    print(f"{'='*60}")
    for q in test_questions:
        prompt = persona_chat(p, q)
        print(f"\n💬 사용자: {q}")
        print(f"🤖 {p['name']}: [위 프롬프트를 LLM에 넣으면 페르소나 응답 생성]")
        print()

if __name__ == "__main__":
    # 실제 LLM 연결 코드는 추후 추가
    print("""
═══════════════════════════════════════════
  페르소나 엔진 구현 로드맵
═══════════════════════════════════════════

Step 1: 페르소나 프롬프트 템플릿 (완료 ✅)
Step 2: LLM API 연동 (OpenAI/Claude API)
Step 3: 대화 이력 기반 메모리 시스템
Step 4: 사용자 성향 분석 + 최적 파트너 추천
Step 5: Flutter/React Native 모바일 앱
Step 6: 배포 (Vercel + Supabase 조합 추천)
""")
