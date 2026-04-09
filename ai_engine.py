import os
import time

from openai import OpenAI
import openai
from dotenv import load_dotenv
import streamlit as st

from config import REPORT_SECTIONS
from prompts import SYSTEM_PROMPT, get_section_prompt

load_dotenv()


def _get_api_key() -> str:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        try:
            key = st.secrets["OPENAI_API_KEY"]
        except (FileNotFoundError, KeyError):
            pass
    if not key:
        raise ValueError(
            "OpenAI API 키가 설정되지 않았습니다.\n"
            ".env 파일에 OPENAI_API_KEY=sk-... 를 추가하거나\n"
            ".streamlit/secrets.toml에 설정해주세요."
        )
    return key


def generate_section(section_num: int, inputs: dict) -> str:
    client = OpenAI(api_key=_get_api_key())
    user_prompt = get_section_prompt(section_num, inputs)
    model = inputs.get("model", "gpt-4o-mini")

    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.7,
                max_tokens=2000,
            )
            return response.choices[0].message.content
        except openai.AuthenticationError:
            raise ValueError("API 키가 유효하지 않습니다. 키를 확인해주세요.")
        except openai.RateLimitError:
            if attempt < 2:
                time.sleep(2 ** (attempt + 1))
                continue
            raise ValueError("API 요청 한도 초과. 잠시 후 다시 시도해주세요.")
        except openai.APIError as e:
            if attempt < 2:
                time.sleep(2)
                continue
            raise ValueError(f"OpenAI API 오류: {e}")


def generate_all_sections(inputs: dict, status_callback=None) -> dict:
    sections = {}
    for num, title in REPORT_SECTIONS.items():
        if status_callback:
            status_callback.write(f"섹션 {num}/6 생성 중: {title}...")
        try:
            sections[num] = generate_section(num, inputs)
        except ValueError as e:
            sections[num] = f"오류 발생: {e}"
            break
    return sections
