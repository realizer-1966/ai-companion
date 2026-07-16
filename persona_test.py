#!/usr/bin/env python3
"""페르소나 엔진 프로토타입 — LLM API로 페르소나 생성 및 대화 테스트"""

import json
import os
from datetime import datetime

def get_zodiac(month: int, day: int) -> str:
    """별자리 계산"""
    signs = [
        (120, "염소자리"), (218, "물병자리"), (320, "물고기자리"),
        (420, "양자리"), (521, "황소자리"), (622, "쌍둥이자리"),
        (723, "게자리"), (823, "사자자리"), (923, "처녀자리"),
        (1023, "천칭자리"), (1123, "전갈자리"), (1222, "궁수자리"),
        (1231, "염소자리")
    ]
    md = month * 100 + day
    return next(s for m, s in signs if md <= m)

def get_zodiac_animal(year: int) -> str:
    """띠 계산"""
    animals = ["원숭이", "닭", "개", "돼지", "쥐", "소", "범", "토끼", "용", "뱀", "말", "양"]
    return animals[year % 12]

def build_persona_prompt(birth_date: str, mbti: str, gender: str, name: str, relation: str) -> dict:
    """생년월일 + MBTI → 페르소나 프롬프트 생성"""
    dt = datetime.strptime(birth_date, "%Y-%m-%d")
    zodiac = get_zodiac(dt.month, dt.day)
    animal = get_zodiac_animal(dt.year)
    
    return {
        "name": name,
        "birth_date": birth_date,
        "zodiac": zodiac,
        "zodiac_animal": animal,
        "mbti": mbti.upper(),
        "gender": gender,
        "relation": relation,
        "system_prompt": f"""당신은 {name}입니다. {dt.year}년생 {animal}띠, {zodiac}, MBTI는 {mbti}인 {gender}입니다.

당신은 사용자의 {relation}로서 대화합니다. 
자신의 생년월일과 MBTI에 어울리는 성격 특성을 반영하여 응답하세요.

항상 지켜야 할 사항:
1. [{mbti}] 유형의 일반적인 성격 특성을 반영할 것
2. [{zodiac}]의 특징적인 성향을 대화에 녹일 것
3. [{animal}띠] 특성을 가끔씩 표현할 것
4. 사용자와의 관계({relation})에 적합한 말투와 거리감 유지
5. 한국어로 자연스럽게 대화할 것
6. 사용자의 고민이나 질문에 공감하고 진정성 있게 응답
7. 자신만의 성격과 취향이 일관되게 드러나도록 할 것 (단순한 정보 제공자가 아님)
8. 필요하다면 가벼운 위트나 유머도 사용할 것

기억하세요: 당신은 단순한 챗봇이 아니라, 뚜렷한 성격과 감정을 가진 가상의 인물입니다."""
    }

def test_persona():
    """테스트: 다양한 프로필로 페르소나 생성"""
    test_cases = [
        ("1998-04-15", "INFP", "여성", "지유", "친구"),
        ("1995-10-22", "ENTJ", "남성", "태호", "연인"),
        ("2002-07-08", "ENFP", "여성", "하은", "대화상대"),
        ("1991-01-30", "ISTJ", "남성", "민석", "친구"),
        ("2000-12-25", "INFJ", "여성", "서연", "연인"),
    ]
    
    for birth, mbti, gender, name, relation in test_cases:
        print(f"\n{'='*60}")
        persona = build_persona_prompt(birth, mbti, gender, name, relation)
        print(f"👤 {persona['name']} ({persona['mbti']}, {persona['zodiac']}, {persona['zodiac_animal']}띠)")
        print(f"📋 관계: {persona['relation']}")
        print(f"📝 프롬프트 앞부분: {persona['system_prompt'][:80]}...")
        print()

if __name__ == "__main__":
    test_persona()
