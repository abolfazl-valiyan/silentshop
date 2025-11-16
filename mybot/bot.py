import telebot
from mybot.config import Config
from mybot.handlers.start import StartHandler
from mybot.handlers.admin import AdminHandler
from mybot.handlers.commands import CommandHandlers
from mybot.handlers.contact_us import ContactAdmin
from mybot.buttons import Buttons

class TelegramBot:

    def __init__(self):
        self.bot = telebot.TeleBot(Config.BOT_TOKEN)
        Buttons.set_commands(self.bot)
        self.register_handlers()

    def register_handlers(self):
        StartHandler(self.bot)
        AdminHandler(self.bot)
        ContactAdmin(self.bot)
        CommandHandlers(self.bot)


    def run(self):
        print("✅ بات در حال اجراست...")
        self.bot.infinity_polling()

if __name__ == "__main__":
    bot_instance = TelegramBot()
    bot_instance.run()
