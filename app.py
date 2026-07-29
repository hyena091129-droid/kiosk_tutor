import streamlit as st
from openai import OpenAI
import base64

# 1. OpenAI 클라이언트 초기화 (자신의 API 키 입력)
# 실제 서비스할 때는 환경변수나 st.secrets를 사용하는 것이 안전해!
client = OpenAI(api_key="YOUR_OPENAI_API_KEY")

# 이미지를 AI가 읽을 수 있는 base64 형태로 변환하는 함수
def encode_image(image_file):
    return base64.b64encode(image_file.read()).decode('utf-8')

# 웹 페이지 제목 및 안내
st.set_page_config(page_title="키오스크 AI 튜터", layout="centered")
st.title("📱 친절한 키오스크 AI 튜터")
st.write("키오스크 화면을 사진으로 찍어 올리고, 궁금한 점을 편하게 물어보세요!")

# 2. 이미지 업로드 UI
uploaded_file = st.file_uploader("1. 키오스크 화면 사진을 올려주세요", type=["jpg", "jpeg", "png"])

if uploaded_file:
    # 업로드된 이미지를 화면에 큼직하게 보여줌
    st.image(uploaded_file, caption="내가 찍은 키오스크 화면", use_container_width=True)

# 3. 채팅 입력 UI
user_input = st.chat_input("2. 무엇이 궁금하신가요? (예: 카드 결제 어디서 해?)")

if user_input:
    # 디지털 취약계층을 위한 AI 페르소나(역할) 설정
    system_prompt = (
        "너는 디지털 기기 사용이 어려운 어르신들을 위한 인오스크(키오스크) 친절 가이드야. "
        "전해진 이미지를 꼼꼼히 분석해서, 사용자가 질문한 내용에 대해 아주 쉽고 단계별로 설명해 줘. "
        "바코드, 터치, 키오스크 같은 어려운 단어는 되도록 쉽게 풀어서 설명하고, "
        "버튼의 위치(예: 오른쪽 아래, 화면 중간)와 색상을 강조해서 말해줘."
    )
    
    messages = [
        {"role": "system", "content": system_prompt}
    ]
    
    # 이미지가 업로드되었다면 이미지와 텍스트를 함께 AI에게 전달
    if uploaded_file:
        base64_image = encode_image(uploaded_file)
        messages.append({
            "role": "user",
            "content": [
                {"type": "text", "text": user_input},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
            ]
        })
    else:
        # 이미지가 없다면 질문 텍스트만 전달
        messages.append({"role": "user", "content": user_input})
        
    # 4. AI에게 답변 요청 및 출력
    with st.spinner("AI 튜터가 화면을 살펴보고 있어요..."):
        try:
            response = client.chat.completions.create(
                model="gpt-4o",  # 이미지 분석이 가능한 멀티모달 모델
                messages=messages,
                max_tokens=600
            )
            
            # AI의 답변을 채팅 말풍선으로 화면에 표시
            st.chat_message("assistant").write(response.choices[0].message.content)
            
        except Exception as e:
            st.error(
                "앗, AI와 연결 중에 문제가 생겼어요. API 키를 확인하거나 잠시 후 다시 시도해 주세요!"
            )