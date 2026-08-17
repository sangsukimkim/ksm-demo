import streamlit as st
import time
import pandas as pd
import numpy as np
import openai

# ==========================================
# ★ 여기에 발급받으신 OpenAI API Key를 입력하세요 ★
# ==========================================
OPENAI_API_KEY = st.secrets["OPENAI_API_KEY"]


# ==========================================
# 1. 페이지 디자인 및 설정
# ==========================================
st.set_page_config(
    page_title="KMA Cadet Socratic Mentor",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .main-banner { background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 100%); padding: 40px 30px; border-radius: 12px; color: white; text-align: center; margin-bottom: 30px; box-shadow: 0 10px 20px -5px rgba(0,0,0,0.2); animation: fadeInDown 0.8s ease-out; }
    .banner-title { font-size: 2.8rem; font-weight: 900; margin-bottom: 10px; letter-spacing: -1.5px; text-shadow: 2px 2px 4px rgba(0,0,0,0.4); }
    .banner-subtitle { font-size: 1.2rem; opacity: 0.9; font-weight: 300; }
    .card-box { background-color: #FFFFFF; border: 1px solid #E2E8F0; padding: 25px; border-radius: 12px; margin-bottom: 20px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); transition: all 0.3s ease; }
    .card-box:hover { transform: translateY(-3px); box-shadow: 0 12px 20px -5px rgba(0,0,0,0.1); border-color: #CBD5E1; }
    .metric-card { background: linear-gradient(135deg, #FFFFFF 0%, #F8FAFC 100%); border-top: 4px solid #1E3A8A; border-radius: 10px; padding: 20px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.05); transition: transform 0.2s; }
    .metric-card:hover { transform: scale(1.02); }
    .metric-title { color: #64748B; font-weight: 700; font-size: 0.9rem; letter-spacing: 0.5px;}
    .metric-value { font-size: 2.2rem; font-weight: 900; color: #0F172A; margin-top: 5px; }
    .alert-box { background-color: #FEF2F2; border-left: 5px solid #DC2626; padding: 25px; border-radius: 8px; animation: slideIn 0.5s ease-out; }
    .success-box { background-color: #F0FDF4; border-left: 5px solid #16A34A; padding: 25px; border-radius: 8px; animation: slideIn 0.5s ease-out; }
    .guide-box { background-color: #F0F9FF; border-left: 5px solid #0EA5E9; padding: 20px; border-radius: 8px; }
    .badge { display: inline-block; padding: 4px 10px; border-radius: 20px; font-size: 0.8rem; font-weight: bold; margin-right: 5px; }
    .badge-blue { background-color: #DBEAFE; color: #1D4ED8; }
    .badge-red { background-color: #FEE2E2; color: #B91C1C; }
    .badge-green { background-color: #DCFCE7; color: #15803D; }
    @keyframes slideIn { from { opacity: 0; transform: translateX(-20px); } to { opacity: 1; transform: translateX(0); } }
    @keyframes fadeInDown { from { opacity: 0; transform: translateY(-20px); } to { opacity: 1; transform: translateY(0); } }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. 로그인 및 명예제도 서약
# ==========================================
if 'user_email' not in st.session_state:
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
            <div class="main-banner">
                <div class="banner-title">육군사관학교 KSM</div>
                <div class="banner-subtitle">AI 산파술 기반 사상 연마 및 리더십 훈련 플랫폼 (OpenAI API 연동)</div>
            </div>
        """, unsafe_allow_html=True)
        
        st.info("👋 충성! 생도 통합 계정으로 로그인해 주십시오.")
        
        with st.form("login_form"):
            cadet_name = st.text_input("성명 (Name)", placeholder="예: 김화랑")
            col_s1, col_s2 = st.columns(2)
            with col_s1: cadet_grade = st.selectbox("학년", ["1학년", "2학년", "3학년", "4학년"])
            with col_s2: cadet_company = st.selectbox("소속", ["제1중대", "제2중대", "제3중대", "제4중대", "제5중대", "제6중대", "제7중대", "제8중대"])
            
            st.markdown("---")
            st.markdown("🔒 **[필수] AI 독서 윤리 사전 서약**")
            pledge_1 = st.checkbox("본인은 생성형 AI를 사색의 도구로만 활용하며, 주도적 판단의 주체임을 서약합니다.")
            pledge_2 = st.checkbox("본인은 AI의 답변을 무단 대필/복제하지 않으며, 육사 명예(Honor) 정신을 수호할 것을 서약합니다.")
            
            submitted = st.form_submit_button("🌐 보안 접속 및 세션 시작", use_container_width=True)
            if submitted:
                if not cadet_name: 
                    st.warning("성명을 입력해 주십시오.")
                elif not (pledge_1 and pledge_2): 
                    st.error("명예제도 준수를 위해 윤리 서약에 모두 체크해 주십시오.")
                else:
                    st.session_state['user_email'] = "cadet@kma.ac.kr"
                    st.session_state['cadet_name'] = cadet_name
                    st.session_state['cadet_grade'] = cadet_grade
                    st.session_state['cadet_company'] = cadet_company
                    st.rerun()
    st.stop()

# ==========================================
# 3. 사이드바 (네비게이션)
# ==========================================
with st.sidebar:
    st.markdown("### 🏛️ KSM 프로필")
    st.markdown(f"**🎖️ {st.session_state['cadet_name']} 생도**")
    st.caption(f"소속: {st.session_state['cadet_company']} / {st.session_state['cadet_grade']}")
    st.markdown("<span class='badge badge-green'>보안 세션 활성화</span>", unsafe_allow_html=True)
    
    st.divider()
    book_title = st.selectbox("📚 대상 도서 선택", ["전쟁론 (카를 폰 클라우제비츠)", "군주론 (니콜로 마키아벨리)", "펠로폰네소스 전쟁사 (투키디데스)", "정의란 무엇인가 (마이클 샌델)"])
    
    st.divider()
    menu_choice = st.radio("📌 학습 메뉴 이동", ["📊 종합 학습 대시보드", "📖 4단계 심층 AI 세션"])
    
    st.divider()
    if st.button("🚪 안전 로그아웃", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# API 클라이언트 초기화 함수
def get_openai_client():
    if not OPENAI_API_KEY or OPENAI_API_KEY == "여기에_발급받으신_API_키를_입력하세요": 
        return None
    try: 
        return openai.OpenAI(api_key=OPENAI_API_KEY)
    except: 
        return None

# ==========================================
# 4. 메인 화면: 대시보드
# ==========================================
if menu_choice == "📊 종합 학습 대시보드":
    st.markdown("""
        <div class="main-banner" style="padding: 30px;">
            <div class="banner-title" style="font-size: 2.2rem;">📊 개인별 종합 학습 대시보드</div>
            <div class="banner-subtitle">명예로운 아너스클럽 독서 이력 및 4대 지휘관 역량 분석 리포트</div>
        </div>
    """, unsafe_allow_html=True)
    
    m1, m2, m3, m4 = st.columns(4)
    with m1: st.markdown('<div class="metric-card"><div class="metric-title">📚 누적 완독 고전</div><div class="metric-value">4 권</div></div>', unsafe_allow_html=True)
    with m2: st.markdown('<div class="metric-card"><div class="metric-title">💬 AI 산파술 문답</div><div class="metric-value">24 회</div></div>', unsafe_allow_html=True)
    with m3: st.markdown('<div class="metric-card"><div class="metric-title">🚨 레드팀 방어 성공</div><div class="metric-value">9 건</div></div>', unsafe_allow_html=True)
    with m4: st.markdown('<div class="metric-card"><div class="metric-title">⚖️ 갈등 중재안 도출</div><div class="metric-value">12 회</div></div>', unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    col_db1, col_db2 = st.columns([1.3, 1])
    
    with col_db1:
        st.markdown('<div class="card-box"><h4>📈 월간 사상 연마 활동 추이 (마일리지)</h4></div>', unsafe_allow_html=True)
        chart_data = pd.DataFrame(np.array([[2, 5], [4, 8], [7, 12], [5, 18], [9, 24]]), columns=['에세이 제출(건)', '산파술 토론(회)'], index=['3월', '4월', '5월', '6월', '7월'])
        st.line_chart(chart_data, height=220)

    with col_db2:
        st.markdown('<div class="card-box"><h4>🎯 AI 기반 핵심 역량 진단</h4>', unsafe_allow_html=True)
        st.markdown("🧠 **전략적 사고력**")
        st.progress(90, text="상위 5% 수준")
        st.markdown("🛡️ **군사 윤리관**")
        st.progress(95, text="상위 2% 수준")
        st.markdown("🔍 **비판적 검증력**")
        st.progress(85, text="상위 15% 수준")
        st.markdown("⚖️ **다원적 중재력**")
        st.progress(78, text="상위 25% 수준")
        st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# 5. 메인 화면: 4단계 심층 독서 세션 (OpenAI 연동)
# ==========================================
else:
    st.markdown(f"""
        <div class="main-banner">
            <div class="banner-title">📖 {book_title}</div>
            <div class="banner-subtitle">인공지능과 함께 고전의 지혜를 파고드는 4단계 심층 튜터링</div>
        </div>
    """, unsafe_allow_html=True)
    
    client = get_openai_client()
    if not client:
        st.error("⚠️ 코드 상단의 OPENAI_API_KEY 변수에 유효한 API Key를 입력해야 실시간 AI 기능이 활성화됩니다.")
    
    tab1, tab2, tab3, tab4 = st.tabs(["🧭 1단계: 관전 가이드", "💬 2단계: AI 산파술", "🚨 3단계: 레드팀 비평", "⚖️ 4단계: 토론 중재"])

    # ------------------------------------------
    # [Tab 1] 배경 탐색
    # ------------------------------------------
    with tab1:
        st.markdown('<div class="guide-box"><b>임무 하달:</b> 탐구하고자 하는 야전 지휘관의 관점을 선택하면, AI 튜터가 실시간으로 분석 리포트를 생성합니다.</div><br>', unsafe_allow_html=True)
        focus_area = st.radio("🔍 튜터링 분석 관점 선택", ["전략/전술적 관점 (무력과 승리)", "군사 윤리적 관점 (명예와 정당성)", "지휘관 리더십 관점 (마찰 극복)"], horizontal=True)
        
        if st.button("🚀 선택한 관점으로 심층 가이드 생성", use_container_width=True):
            if not client: 
                st.warning("API Key 설정이 필요합니다.")
                st.stop()
            with st.spinner("AI가 국방 학술 DB 및 고전 원문을 실시간 분석 중입니다..."):
                sys_prompt = f"""당신은 육군사관학교 군사철학 교수입니다. 생도들이 '{book_title}'을 '{focus_area}' 관점에서 이해할 수 있도록 브리핑을 작성하세요.
                반드시 다음 3가지 소제목을 포함하여 작성하세요:
                1. 시대적 배경 및 지정학적 맥락
                2. 야전 지휘관 핵심 관전 포인트 (개조식으로 2개)
                3. 미래 전장 연계 생도 토론 주제 (질문 형태 1개)
                문체는 군대식 다나까 체를 혼용하여 진중하고 전문적으로 작성할 것."""
                
                try:
                    response = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role": "system", "content": sys_prompt}])
                    st.markdown(f"""
                        <div class='card-box'>
                            <h3 style='color:#1E3A8A; margin-top:0;'>📑 [{book_title}] - {focus_area} 브리핑</h3>
                            <hr style="border-color:#CBD5E1;">
                            {response.choices[0].message.content}
                        </div>
                    """, unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"API 호출 오류: {e}")

    # ------------------------------------------
    # [Tab 2] AI 튜터와의 대화(소크라테스식 산파술)
    # ------------------------------------------
    with tab2:
        st.markdown('<div class="guide-box"><b>AI 저자와의 대화:</b> AI 튜터는 귀관의 발언을 해체하여 끊임없이 반문할 것입니다. (실시간 OpenAI 챗봇)</div><br>', unsafe_allow_html=True)
        
        if "chat_messages" not in st.session_state or st.session_state.get('current_book') != book_title:
            st.session_state.chat_messages = [{"role": "assistant", "content": f"반갑다, {st.session_state['cadet_name']} 생도! 나는 귀관이 탐구 중인 도서 '{book_title}'의 저자이다. 귀관의 지론을 자유롭게 펼쳐보라."}]
            st.session_state['current_book'] = book_title

        chat_container = st.container(height=450)
        with chat_container:
            for msg in st.session_state.chat_messages:
                with st.chat_message(msg["role"], avatar="🧠" if msg["role"]=="assistant" else "🧑‍✈️"):
                    st.markdown(msg["content"])

        if user_input := st.chat_input("논리적 근거를 바탕으로 반론이나 의견을 입력하십시오..."):
            if not client: 
                st.warning("API Key 설정이 필요합니다.")
                st.stop()
            st.session_state.chat_messages.append({"role": "user", "content": user_input})
            with chat_container:
                with st.chat_message("user", avatar="🧑‍✈️"): 
                    st.markdown(user_input)
                with st.chat_message("assistant", avatar="🧠"):
                    with st.spinner("AI 저자가 생도의 논리를 분석하여 반론을 준비 중입니다..."):
                        sys_prompt = f"당신은 '{book_title}'의 저자입니다. 사관생도와 1:1 토론 중입니다. 소크라테스식 산파술을 사용하여 생도의 주장에 있는 허점이나 모순을 찌르는 예리한 질문을 던지세요. 절대 정답을 주지 말고, 스스로 생각하게 만드세요. 답변은 2~3문장 이내로, 군대식 다나까 또는 권위 있는 반말을 사용하세요."
                        messages = [{"role": "system", "content": sys_prompt}] + st.session_state.chat_messages[-5:]
                        try:
                            response = client.chat.completions.create(model="gpt-4o-mini", messages=messages)
                            reply = response.choices[0].message.content
                            st.markdown(reply)
                            st.session_state.chat_messages.append({"role": "assistant", "content": reply})
                        except Exception as e:
                            st.error(f"API 호출 오류: {e}")

    # ------------------------------------------
    # [Tab 3] 레드팀 비평 
    # ------------------------------------------
    with tab3:
        st.markdown('<div class="alert-box" style="border-left-color: #991B1B; background-color:#FEF2F2;"><b>🚨 레드팀 경고:</b> 귀관의 에세이 초안을 제출하십시오. AI 레드팀이 귀관의 논리적 취약점을 자비 없이 해체할 것입니다.</div><br>', unsafe_allow_html=True)
        intensity = st.select_slider("🔥 레드팀 논리 타격 강도 설정", options=["1단계: 일반 검토", "2단계: 날카로운 비평", "3단계: 무자비한 해체"], value="2단계: 날카로운 비평")
        draft_text = st.text_area("📝 생도 독서노트 초안 입력", height=180, placeholder="생도님의 주장을 3문장 이상 구체적으로 작성하십시오.")
        
        if st.button("💣 레드팀 논리 비평 시스템 가동", use_container_width=True):
            if not client: 
                st.warning("API Key 설정이 필요합니다.")
                st.stop()
            if len(draft_text.strip()) < 20: 
                st.warning("초안을 최소 20자 이상 작성해 주십시오.")
            else:
                with st.spinner(f"[{intensity}] 수준으로 생도의 논리를 정밀 타격 중입니다..."):
                    sys_prompt = f"""당신은 무자비하고 냉철한 군사철학 '레드팀'입니다. 생도가 제출한 에세이 초안을 '{intensity}' 강도로 비판하세요.
                    반드시 생도 논리의 치명적인 결함(예: 기술 만능주의, 윤리적 책임 공백, 지휘관 결심의 부재 등) 2가지를 찾아내어 지적하세요.
                    HTML 태그를 사용하지 말고, 마크다운 형식으로 '취약점 1:', '취약점 2:' 형태로 나누어 명확하고 날카롭게 작성하세요."""
                    try:
                        response = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role": "system", "content": sys_prompt}, {"role": "user", "content": f"생도 초안: {draft_text}"}])
                        st.markdown(f"""
                        <div class="card-box" style="border: 2px solid #DC2626;">
                            <h3 style="color: #DC2626; margin-top:0;">🎯 [레드팀 타격 보고서] 검출된 치명적 취약점</h3>
                            <hr style="border-color:#FCA5A5;">
                            {response.choices[0].message.content}
                        </div>
                        """, unsafe_allow_html=True)
                    except Exception as e: 
                        st.error(f"API 호출 오류: {e}")

    # ------------------------------------------
    # [Tab 4] 토론 중재 모더레이터
    # ------------------------------------------
    with tab4:
        st.markdown('<div class="guide-box" style="border-left-color: #16A34A; background-color:#F0FDF4;"><b>⚖️ 변증법적 종합(Synthesis):</b> 분임 토의에서 대립한 A/B 진영의 핵심 논거를 입력하십시오. AI가 양측을 융합한 대안을 실시간 도출합니다.</div><br>', unsafe_allow_html=True)
        col_d1, col_d2 = st.columns(2)
        with col_d1: op_a = st.text_area("A진영 논거", height=130, placeholder="예: 무인 타격 체계 도입으로 작전 템포 극대화")
        with col_d2: op_b = st.text_area("B진영 논거", height=130, placeholder="예: 치명적 타격 권한은 인간 지휘관이 통제해야 함")
            
        if st.button("✨ 변증법적 통합 대안(Synthesis) 생성", use_container_width=True):
            if not client: 
                st.warning("API Key 설정이 필요합니다.")
                st.stop()
            if op_a and op_b:
                with st.spinner("AI가 양측 논거를 분석하여 제3의 융합 대안을 수립 중입니다..."):
                    sys_prompt = f"""당신은 공정하고 통찰력 있는 군사 토론 모더레이터입니다. A진영과 B진영의 입장을 모두 수용하면서도 한계를 극복하는 '변증법적 제3의 대안(Synthesis)'을 제시하세요.
                    마크다운을 사용하여 다음 2가지를 작성하세요:
                    1. 융합의 핵심 (두 주장의 장점을 어떻게 결합할 것인가)
                    2. 미래 지휘관을 위한 행동 지침 (구체적인 결심 프레임워크)"""
                    try:
                        user_prompt = f"A진영: {op_a}\nB진영: {op_b}"
                        response = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}])
                        st.markdown(f"""
                        <div class="card-box" style="border: 2px solid #16A34A;">
                            <h3 style="color: #16A34A; margin-top:0;">💡 [모더레이터 제언] 제3의 통합 대안</h3>
                            <hr style="border-color:#86EFAC;">
                            {response.choices[0].message.content}
                        </div>
                        """, unsafe_allow_html=True)
                    except Exception as e: 
                        st.error(f"API 호출 오류: {e}")
            else:
                st.warning("분석을 위해 A진영과 B진영의 주장을 모두 입력해 주십시오.")