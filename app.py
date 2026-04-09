import streamlit as st
from config import (
    COUNTRIES, CATEGORIES, PRICE_SEGMENTS,
    CHANNELS, BRAND_TYPES, MODELS, REPORT_SECTIONS,
)
from ai_engine import generate_all_sections
from demo_data import get_demo_sections
from pdf_generator import create_report_pdf

st.set_page_config(
    page_title="K-Beauty Global Expansion AI",
    page_icon="\U0001F9F4",
    layout="wide",
)

st.title("Global K-Beauty Expansion AI")
st.caption("AI 기반 K-뷰티 해외 진출 전략 리포트 생성기")

# ── 사이드바 입력 ──
with st.sidebar:
    st.header("리포트 조건 설정")

    country = st.selectbox("진출 국가", COUNTRIES)
    category = st.selectbox("카테고리", CATEGORIES)
    price_segment = st.selectbox("가격 세그먼트", PRICE_SEGMENTS)
    channels = st.multiselect("유통 채널", CHANNELS, default=["Amazon"])
    brand_type = st.selectbox("브랜드 유형", BRAND_TYPES)
    brand_name = st.text_input("브랜드명 (선택)", placeholder="예: TIRTIR, Anua...")

    st.divider()
    demo_mode = st.toggle("데모 모드 (API 키 불필요)", value=True)
    if not demo_mode:
        model = st.selectbox("AI 모델", MODELS, index=1)
    else:
        model = "demo"

    generate_btn = st.button("리포트 생성", type="primary", use_container_width=True)

# 입력값 딕셔너리
inputs = {
    "country": country,
    "category": category,
    "price_segment": price_segment,
    "channels": channels,
    "brand_type": brand_type,
    "brand_name": brand_name,
    "model": model,
}

# ── 세션 상태 초기화 ──
if "report_sections" not in st.session_state:
    st.session_state.report_sections = {}
if "report_inputs" not in st.session_state:
    st.session_state.report_inputs = {}

# ── 리포트 생성 ──
if generate_btn:
    if not channels:
        st.error("유통 채널을 하나 이상 선택해주세요.")
    else:
        st.session_state.report_sections = {}
        st.session_state.report_inputs = inputs.copy()

        if demo_mode:
            with st.spinner("데모 리포트 생성 중..."):
                sections = get_demo_sections(inputs)
            st.session_state.report_sections = sections
        else:
            with st.status("리포트 생성 중...", expanded=True) as status:
                sections = generate_all_sections(inputs, status_callback=status)
                st.session_state.report_sections = sections
                status.update(label="리포트 생성 완료!", state="complete")

# ── 결과 표시 ──
if st.session_state.report_sections:
    for num, title in REPORT_SECTIONS.items():
        with st.expander(f"**{num}. {title}**", expanded=(num == 1)):
            content = st.session_state.report_sections.get(num, "")
            st.markdown(content)

    st.divider()

    pdf_bytes = create_report_pdf(
        st.session_state.report_inputs,
        st.session_state.report_sections,
    )
    st.download_button(
        label="PDF 리포트 다운로드",
        data=pdf_bytes,
        file_name="kbeauty_expansion_report.pdf",
        mime="application/pdf",
        use_container_width=True,
    )
else:
    st.info("왼쪽 사이드바에서 조건을 설정한 뒤 '리포트 생성' 버튼을 클릭하세요.")
