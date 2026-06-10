from langchain.chat_models import init_chat_model
from langchain_google_genai import ChatGoogleGenerativeAI
from google import genai 
from dotenv import load_dotenv
load_dotenv()
llm = init_chat_model("google_genai:gemini-2.5-flash-lite")
llm = ChatGoogleGenerativeAI(model = "gemini-2.5-flash-lite")
response = llm.invoke([{"role": "system", "content": "You are a helpful assistant."}, {"role": "user", "content": "What is the capital of France?"}])
print(response)