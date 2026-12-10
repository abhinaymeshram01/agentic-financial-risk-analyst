from config.llm import get_llm

llm = get_llm()

response = llm.invoke(
    "Explain credit risk in one sentence."
)

print("Gemini Connection Sucessfull")
print(response.content[0]['text'])