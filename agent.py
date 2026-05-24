from google import genai
import os
from dotenv import load_dotenv
import time
from google.genai import types
import datetime

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# -----------------------------------
# SYSTEM PROMPT
# -----------------------------------
with open("system_prompt.txt", "r", encoding="utf-8") as f:
    system_prompt = f.read()

# ---------------------------------
# CONFIGURAÇÃO DO CACHE E CHAT
# ---------------------------------
MODEL_NAME = "gemini-2.5-flash"

print("Inicializando agente...")

try:
    print("Tentando criar cache de contexto...")
    cache_agente = client.caches.create(
        model=MODEL_NAME,
        config=types.CreateCachedContentConfig(
            contents=[system_prompt],
            ttl=datetime.timedelta(minutes=10)
        )
    )

    config = types.GenerateContentConfig(
        cached_content=cache_agente.name,
        temperature=0.7
    )
    print("Cache criado com sucesso e aplicado ao agente!")

except Exception as e:
    print(
        f"\n[AVISO] Não foi possível criar o cache (Provavelmente prompt < 32k tokens).")
    print("Usando o modo de execução padrão (Direct System Instruction)...")

    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=0.7
    )

chat = client.chats.create(
    model=MODEL_NAME,
    config=config
)

print("\nAgente iniciado. Digite 'sair' para encerrar.\n")

# ---------------------------------
# LOOP PRINCIPAL
# ---------------------------------
while True:
    entrada = input("Você: ").strip()
    if entrada.lower() == "sair":
        break

    if not entrada:
        continue

    tentativas = 3

    for i in range(tentativas):
        try:
            print("Gerando resposta...\n")
            response = chat.send_message(entrada)
            print("Gemini:", response.text)
            print("-" * 40)
            break
        except Exception as e:
            print(f"Erro na tentativa {i+1}: {e}")
            if i < tentativas - 1:
                print("Tentando novamente em 3 segundos...\n")
                time.sleep(3)
            else:
                print("Falha após várias tentativas.\n")
