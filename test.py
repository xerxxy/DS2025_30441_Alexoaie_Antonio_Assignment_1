from groq import Groq
import os
API_KEY = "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"
if not API_KEY or API_KEY.startswith("gsk_...") is False:
    pass 

try:
    print("1. Connecting to Groq...")
    client = Groq(api_key=API_KEY)

    print("2. Sending test message...")
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": "Hello! Say a short fun fact about electricity."
            }
        ],
        model="llama-3.1-8b-instant", 
    )

    response = chat_completion.choices[0].message.content
    print("\n✅ SUCCESS! Response received:\n")
    print(f"AI: {response}")

except Exception as e:
    print(f"\n❌ ERROR: Something went wrong.\n{e}")