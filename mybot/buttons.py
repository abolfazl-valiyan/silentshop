from telebot import types


class Buttons:
    @staticmethod
    def set_commands(bot):
        bot.set_my_commands([
            types.BotCommand("/start", "شروع ربات 🚀"),
            types.BotCommand("/contact_us","ارتباط با ما 📨"),
            types.BotCommand("/help", "راهنما 🆘"),
            types.BotCommand("/about", "درباره ما ℹ️"),
            types.BotCommand("/admin","ادمین 😶‍🌫️")
        ])

