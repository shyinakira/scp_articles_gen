import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

load_dotenv()

YANDEX_CLOUD_FOLDER = os.environ.get("YANDEX_CLOUD_FOLDER")
YANDEX_CLOUD_MODEL = f"gpt://{YANDEX_CLOUD_FOLDER}/deepseek-v4-flash/latest"
API_KEY = os.environ.get("YANDEX_API_KEY") 

llm = ChatOpenAI(
    model=YANDEX_CLOUD_MODEL,
    base_url="https://ai.api.cloud.yandex.net/v1",
    api_key=SecretStr(API_KEY or ""),
    default_headers={"OpenAI-Project": YANDEX_CLOUD_FOLDER or ""} 
)