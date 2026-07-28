from langchain_openai import ChatOpenAI

# Colab에서 발급받은 ngrok URL 주소
NGROK_URL = "https://bobbed-friend-jacket.ngrok-free.dev/v1"

# LangChain 기반 LLM 객체 생성
llm = ChatOpenAI(
    model="Qwen/Qwen2.5-7B-Instruct-AWQ",
    openai_api_base=NGROK_URL,
    openai_api_key="EMPTY",  # vLLM 기본 설정값
    temperature=0.2,
    max_tokens=2048
)

print("vLLM 서버로 요청을 보냅니다...")
# Multi-Agent 파이프라인 테스트
response = llm.invoke("RAG 파이프라인 검증용 테스트 메시지입니다.")
print("\n[응답 결과]:")
print(response.content)
