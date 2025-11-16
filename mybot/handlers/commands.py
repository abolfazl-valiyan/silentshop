from telebot import TeleBot

class CommandHandlers:
    def __init__(self, bot: TeleBot):
        self.bot = bot
        self.register_handlers()
    def register_handlers(self):
        @self.bot.message_handler(commands=['help'])
        def send_help(message):
            self.bot.send_message(
                message.chat.id,
                "📌 راهنمای استفاده از ربات:\n\n🔹 برای شروع روی دکمه 'شروع 🔥' کلیک کنید."
            )
        @self.bot.message_handler(commands=['about'])
        def send_about(message):
            self.bot.send_message(
                message.chat.id,
                "ℹ️ این ربات توسط ابوالفضل ولیان توسعه داده شده است."
            )
