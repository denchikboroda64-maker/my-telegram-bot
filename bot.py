import telebot
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SECRET_PASSWORD = os.getenv("SECRET_PASSWORD")

client = Groq(api_key=GROQ_API_KEY)
bot = telebot.TeleBot(BOT_TOKEN)
authenticated_chats = set()

def ask_groq_ai(prompt_text):
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "Ты — опытный ИИ-ассистент под управлением BorodaDen. Отвечай кратко, четко, строго на русском языке и по делу. Пиши живой и естественный текст без лишней воды."},
                {"role": "user", "content": prompt_text}
            ],
            temperature=0.6,
            max_tokens=500
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        return f"Ошибка обращения к ИИ: {e}. Попробуйте еще раз!"

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    chat_id = message.chat.id
    user_text = message.text.strip()

    if chat_id not in authenticated_chats:
        if user_text == SECRET_PASSWORD:
            authenticated_chats.add(chat_id)
            bot.reply_to(message, "🔓 Пароль принят! Ваш личный ИИ на базе Llama 3.3 успешно подключен. Сделайте любой запрос!")
        else:
            bot.reply_to(message, "🔒 Доступ ограничен. Этот ИИ-агент заблокирован. Чтобы начать работу, введите секретный пароль:")
        return

    bot.send_chat_action(chat_id, 'typing')
    ai_response = ask_groq_ai(user_text)
    bot.reply_to(message, ai_response)

if __name__ == "__main__":
    bot.infinity_polling()
