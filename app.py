import streamlit as st
import google.generativeai as genai
import fitz  # PyMuPDF
import os

# 1. 페이지 레이아웃 및 제목 설정
st.set_page_config(page_title="대입 면접 마스터", layout="wide")
st.title("🎓 전 계열 대응 AI 대입 면접 마스터")
st.markdown("### 나이 님의 5단계 전문가 전략 시스템")

# 2. API 키 보안 설정 (Streamlit Secrets 활용)
# 배포 후 설정 화면에서 'GEMINI_API_KEY'라는 이름으로 키를 저장해야 합니다.
if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    # 로컬 테스트용 (배포 전에는 여기에 직접 키를 넣으셔도 됩니다)
    api_key = "여기에_새로_발급받은_키를_넣으세요"

genai.configure(api_key=api_key.strip())
model = genai.GenerativeModel('gemini-2.5-flash')

# 3. 세션 상태(기록 보관함) 초기화
if "chat_session" not in st.session_state:
    st.session_state.chat_session = model.start_chat(history=[])
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pdf_analyzed" not in st.session_state:
    st.session_state.pdf_analyzed = False

# 4. 사이드바: PDF 업로드 및 분석
with st.sidebar:
    st.header("📂 서류 제출")
    uploaded_file = st.file_uploader("학생부 PDF를 업로드하세요", type="pdf")
    
    if uploaded_file and not st.session_state.pdf_analyzed:
        with st.spinner("📄 학생부 내용을 정밀 분석 중입니다..."):
            doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
            full_text = ""
            for page in doc:
                full_text += page.get_text()
            
            # 나이 님의 5단계 전문가 로직 주입
            system_instruction = f"""
            당신은 대한민국 모든 계열을 섭렵한 대입 면접 마스터입니다.
            학생부 내용: {full_text[:10000]}

            [면접관의 5단계 사고 체계]
            1. 키워드 분석: 계열별 핵심 가치 도출
            2. 다각적 질문: 동기와 변화를 묻는 질문
            3. 비판적 검토: 논리적 오류와 과장 분석
            4. 맞춤형 피드백: 계열별 전문 언어를 사용한 가이드
            5. 성장 가능성 체크: 대학 학업과의 연결고리 질문
            """
            # 첫 질문 생성
            response = st.session_state.chat_session.send_message(system_instruction + "\n면접을 시작하는 첫 질문을 던져주세요.")
            st.session_state.messages.append({"role": "assistant", "content": response.text})
            st.session_state.pdf_analyzed = True
            st.success("✅ 분석 완료! 면접을 시작합니다.")

# 5. 메인 대화창 구현
st.divider()

# 대화 기록 표시
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 답변 입력 창
if prompt := st.chat_input("답변을 입력하세요 (종료하려면 '종료' 입력)"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 5단계 패턴을 유지하며 답변 생성
    with st.chat_message("assistant"):
        response = st.session_state.chat_session.send_message(prompt)
        st.markdown(response.text)
    st.session_state.messages.append({"role": "assistant", "content": response.text})

# 6. 리포트 생성 버튼
if st.button("📊 면접 종료 및 결과 리포트 생성"):
    st.subheader("🎯 최종 면접 평가")
    report_prompt = "지금까지의 면접 내용을 종합해서 진로, 학업, 공동체 역량을 평가하고 총평 리포트를 작성해줘."
    final_report = st.session_state.chat_session.send_message(report_prompt)
    st.info(final_report.text)