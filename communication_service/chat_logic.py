import os
from groq import Groq

API_KEY = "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"
client = None

if API_KEY:
    try:
        client = Groq(api_key=API_KEY)
        print("INFO: Groq AI configured successfully.")
    except Exception as e:
        print(f"ERROR: Failed to configure Groq AI: {e}")
else:
    print("WARNING: GROQ_API_KEY not found. AI features will be disabled.")

class ChatBot:
    def __init__(self):
        self.rules = {
            "hello": "Hello! How can I help you with your energy consumption today?",
            "hi": "Hi there! Welcome to the Energy Management System.",
            "help": "I can help you monitor your energy usage. You can ask about 'bills', 'devices', or 'consumption'.",
            "contact": "You can contact support at admin@ems-system.com or +40-700-123-456.",
            "price": "Current energy price is 0.80 RON/kWh.",
            "admin": "An admin has been notified of your request.",
            "hours": "Support hours are Mon-Fri, 9:00 AM to 5:00 PM.",
            "location": "We are located at Faculty of Automation and Computer Science, Cluj-Napoca.",
            "login": "If you have issues logging in, please contact admin to reset your password.",
            "device": "To add a device, go to the Admin Dashboard."
        }

    async def process_message(self, message: str) -> str:
        msg_lower = message.lower().strip()

        for keyword, response in self.rules.items():
            if keyword in msg_lower:
                return f"[Rule-Bot]: {response}"

        if client:
            try:
                chat_completion = client.chat.completions.create(
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a helpful energy management assistant. Keep answers short and concise."
                        },
                        {
                            "role": "user",
                            "content": message
                        }
                    ],
                    model="llama-3.1-8b-instant", 
                )
                return f"[AI-Assistant]: {chat_completion.choices[0].message.content}"
            except Exception as e:
                print(f"AI Error: {e}")
                return f"I'm having trouble connecting to my AI brain right now. {e}"
        
        return "I'm sorry, I don't understand that command and AI is offline."

chatbot = ChatBot()