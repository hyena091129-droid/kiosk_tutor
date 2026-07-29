import streamlit as st
import google.generativeai as genai
from PIL import Image

# 1. API 키 설정 (.streamlit/secrets.toml 파일에서 불러옴)
try:
    genai.configure(api_key=st.secrets["GENAI_API_KEY"])
except Exception as e:
    st.error("🔑 .streamlit/secrets.toml 파일에서 GENAI_API_KEY를 찾을 수 없습니다.")
    st.stop()

# 2. 웹 페이지 기본 설정
st.set_page_config(page_title="키오스크 AI 도우미 (Gemini)", layout="centered")
st.title("📱 친절한 키오스크 AI 도우미")
st.write("키오스크 화면을 사진으로 찍어 올리시거나, 궁금한 점을 편하게 물어보세요!")

# 3. 대화 기록 메모리 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

# 4. 이미지 업로드 UI
uploaded_file = st.file_uploader("1. 키오스크 화면 사진을 올려주세요", type=["jpg", "jpeg", "png"])

if uploaded_file:
    st.image(uploaded_file, caption="내가 찍은 키오스크 화면", use_container_width=True)

# 5. 이전 대화 기록 화면에 출력
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# 6. Gemini AI 페르소나 및 모델 설정 (가장 안정적인 gemini-1.5-flash)
system_prompt = (
    "너는 디지털 기기 사용이 어려운 디지털 취약자들을 위한 키오스크 친절 가이드야. "
    "주어진 이미지를 꼼꼼히 분석해서, 사용자가 질문한 내용에 대해 아주 쉽고 단계별로 설명해 줘. "
    "바코드, 터치, 키오스크 같은 어려운 단어는 되도록 쉽게 풀어서 설명하고, "
    "버튼의 위치(예: 오른쪽 아래, 화면 중간)와 색상을 강조해서 말해줘. "
    "어르신 이라는 호칭 대신 사용자님이라는 호칭을 사용해. "
    "키오스크 화면이 필요한 질문이 있으면 키오스크 화면을 찍어 보여달라고 요청해."
)

model = genai.GenerativeModel(
    model_name="gemini-3.6-flash",
    system_instruction=system_prompt
)

# 7. 질문 입력창
prompt = st.chat_input("2. 무엇이 궁금하신가요? (예: 카드 결제 어떻게 해?)")

# 8. 사용자가 질문을 입력하고 엔터를 쳤을 때만 실행
if prompt:
    # (1) 사용자가 입력한 글 화면에 표시 및 저장
    with st.chat_message("user"):
        st.write(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # (2) AI에게 보낼 데이터(사진 + 대화 기록) 구성
    contents = []
    if uploaded_file:
        uploaded_file.seek(0)
        image = Image.open(uploaded_file)
        contents.append(image)

    for msg in st.session_state.messages:
        contents.append(f"{msg['role']}: {msg['content']}")

    # (3) AI 답변 생성
    with st.spinner("AI가 답변을 생성하고 있어요..."):
        try:
            response = model.generate_content(contents)
            ai_response = response.text

            # (4) 답변 화면에 표시 및 저장
            with st.chat_message("assistant"):
                st.write(ai_response)
            st.session_state.messages.append({"role": "assistant", "content": ai_response})

        except Exception as e:
            st.error(f"❌ 오류가 발생했습니다: {e}")
