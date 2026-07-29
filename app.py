
import streamlit as st
import google.generativeai as genai
from PIL import Image


#Scripts\activate.bat 가상환경 접속

# 1. 제미나이 API 키 설정 (자신의 API 키 입력)
GENAI_API_KEY = "AQ.Ab8RN6JCFwt03QVfvYmxGtAzsEco6eohMHeMcKbq5Dso5mHKAA"
genai.configure(api_key=st.secrets["GENAI_API_KEY"])

# 웹 페이지 설정
st.set_page_config(page_title="키오스크 AI 도우미 (Gemini)", layout="centered")
st.title("📱 친절한 키오스크 AI 도우미")
st.write("키오스크 화면을 사진으로 찍어 올리시거나, 궁금한 점을 편하게 물어보세요!")

# =========================================================
# [핵심 추가] 대화 기록을 저장할 빈 바구니(메모리) 만들기
# =========================================================
if "messages" not in st.session_state:
    st.session_state.messages = []

# 2. 이미지 업로드 UI
uploaded_file = st.file_uploader("1. 키오스크 화면 사진을 올려주세요", type=["jpg", "jpeg", "png"])

if uploaded_file:
    # 이미지를 화면에 표시
    st.image(uploaded_file, caption="내가 찍은 키오스크 화면", use_container_width=True)

# =========================================================
# [핵심 추가] 저장되어 있던 이전 대화 내용들을 화면에 모두 그리기
# =========================================================
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# 3. 채팅 입력 UI
user_input = st.chat_input("2. 무엇이 궁금하신가요? (예: 카드 결제 어떻게 해?)")

if user_input:
    # 사용자가 방금 입력한 질문을 화면에 즉시 보여주고, 저장소에 기록
    with st.chat_message("user"):
        st.write(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # 디지털 취약계층을 위한 AI 페르소나 설정
    system_prompt = (
        "너는 디지털 기기 사용이 어려운 디지털 취약자들을 위한 키오스크 친절 가이드야. "
        "주어진 이미지를 꼼꼼히 분석해서, 사용자가 질문한 내용에 대해 아주 쉽고 단계별로 설명해 줘. "
        "바코드, 터치, 키오스크 같은 어려운 단어는 되도록 쉽게 풀어서 설명하고, "
        "버튼의 위치(예: 오른쪽 아래, 화면 중간)와 색상을 강조해서 말해줘."
        "어르신 이라는 호칭 대신 사용자님이라는 호칭을 사용해"
        "키오스크 화면이 필요한 질문이 있으면 키오스크 화면을 찍어 보여달라고 요청해"
    )
    
    model = genai.GenerativeModel(
        model_name="gemini-3.5-flash",
        system_instruction=system_prompt
    )
    
    # AI에게 보낼 콘텐츠 묶음 생성
    contents = []
    
    # 사진이 있다면 사진을 최우선으로 참고하도록 추가
    if uploaded_file:
        image = Image.open(uploaded_file)
        contents.append(image)
        
    # [발전된 부분] 이전 대화의 흐름까지 AI가 파악할 수 있도록 대화 기록을 텍스트로 묶어서 전달
    for msg in st.session_state.messages:
        contents.append(f"{msg['role']}: {msg['content']}")
    
    # 5. AI 답변 생성 및 출력
    with st.spinner("AI가 답변을 생성하고 있어요..."):
        try:
            response = model.generate_content(contents)
            ai_response = response.text
            
            # AI의 답변을 화면에 즉시 보여주고, 저장소에 기록
            with st.chat_message("assistant"):
                st.write(ai_response)
            st.session_state.messages.append({"role": "assistant", "content": ai_response})
            
        except Exception as e:
            st.error("앗, 제미나이 AI와 통신 중 에러가 발생했어요. API 키를 확인해 주세요!")
            st.caption(f"오류 메시지: {e}")


try:
    # Gemini 모델 답변 생성하는 부분
    response = model.generate_content(...)
    st.write(response.text)

except Exception as e:
    if "429" in str(e):
        st.warning("⏳ 사용량이 잠시 초과되었습니다. 약 1분 후 다시 시도해 주세요!")
    else:
        st.error(f"오류가 발생했습니다: {e}")
