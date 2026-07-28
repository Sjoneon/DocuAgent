# Google Colab vLLM 서버 구동 및 연동 가이드

Google Colab GPU (T4 16GB) 환경에서 `vLLM` 인퍼런스 엔진을 구동하고 ngrok 터널링을 통해 로컬 DocuAgent 시스템과 통신하기 위한 전용 서버 구동 스크립트 가이드입니다.

---

## 1. Google Colab vLLM 서버 구동 전용 코드 (Copy & Paste용)

Google Colab 파이썬 셀에 아래 코드를 복사하여 실행합니다:

```python
import os
import subprocess
import time
from pyngrok import ngrok

# 1. C++ 멀티프로세스 생성 방식 지정 (Colab 환경 필수 설정)
os.environ["VLLM_WORKER_MULTIPROCESS_METHOD"] = "spawn"

# 2. ngrok 기존 터널 정리 및 재연결
ngrok.kill()
NGROK_TOKEN = "YOUR_NGROK_AUTHTOKEN"
ngrok.set_auth_token(NGROK_TOKEN)

try:
    for t in ngrok.get_tunnels():
        ngrok.disconnect(t.public_url)
except Exception:
    pass

# ngrok 포트 8000 연결
public_url = ngrok.connect(8000)
print("=" * 60)
print(f"🚀 [로컬 클라이언트 연결용 URL] {public_url.public_url}/v1")
print("=" * 60)

# 3. vLLM 서버 구동 (Qwen2.5-7B-Instruct-AWQ)
cmd = (
    "python3 -m vllm.entrypoints.openai.api_server "
    "--model Qwen/Qwen2.5-7B-Instruct-AWQ "
    "--port 8000 "
    "--max-model-len 4096 "
    "--gpu-memory-utilization 0.70"
)

process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

print("⏳ vLLM 서버 로딩 중... 실시간 로그를 확인합니다:\n")

start_time = time.time()
while True:
    line = process.stdout.readline()
    if line:
        print(line.strip())
        if "Application startup complete" in line or "Uvicorn running" in line:
            print("\n✅ vLLM 서버 구동 완료! 로컬 클라이언트 연결이 가능합니다.")
            break

    if process.poll() is not None:
        remaining_output, _ = process.communicate()
        if remaining_output:
            print(remaining_output.strip())
        print("\n❌ vLLM 서버 실행 실패.")
        break

    if time.time() - start_time > 180:
        print("\n⏳ 모델 가중치 로딩 중입니다. 백그라운드 구동을 유지합니다...")
        break
```

---

## 2. 로컬 클라이언트 연동 정보

- **Base URL**: `https://<발급받은-ngrok-id>.ngrok-free.dev/v1` (예: `https://bobbed-friend-jacket.ngrok-free.dev/v1`)
- **API Key**: `EMPTY`
- **Model**: `Qwen/Qwen2.5-7B-Instruct-AWQ`
- **Max Model Len**: `4096`
