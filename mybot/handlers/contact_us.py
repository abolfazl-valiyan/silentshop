# from telebot import TeleBot
# from telebot.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
# from mybot.config import Config
# from mybot.database import Database
#
# CHANNEL_ID = "-1002651097666"
# CHANNEL_LINK = "https://t.me/test_silentshop"
#
# class ContactAdmin:
#     def __init__(self, bot: TeleBot):
#         self.bot = bot
#         self.db = Database()
#         self.register_handlers()
#
#     def is_member(self, user_id):
#         try:
#             member = self.bot.get_chat_member(CHANNEL_ID, user_id)
#             return member.status in ["creator", "administrator", "member"]
#         except:
#             return False
#
#     def gen_subscription_markup(self):
#         markup = InlineKeyboardMarkup()
#         markup.add(
#             InlineKeyboardButton("📢 عضویت در کانال", url=CHANNEL_LINK),
#             InlineKeyboardButton("🔁 بررسی عضویت", callback_data="check_membership_contact")
#         )
#         return markup
#
#     def forward_to_admin(self, message: Message):
#         try:
#             if self.db.is_user_blocked(message.from_user.id):
#                 self.bot.send_message(message.chat.id, "❌ شما بلاک شده‌اید و نمی‌توانید با ادمین ارتباط برقرار کنید.")
#                 return
#
#             if not self.is_member(message.from_user.id):
#                 self.bot.send_message(
#                     message.chat.id,
#                     "❗️ برای استفاده از این بخش، لطفاً ابتدا در کانال زیر عضو شوید:",
#                     reply_markup=self.gen_subscription_markup()
#                 )
#                 return
#
#             user = message.from_user
#             username = f"@{user.username}" if user.username else f"(User ID: {user.id})"
#             text = f"📩 پیام جدید از {username}:\n\n{message.text}"
#
#             markup = InlineKeyboardMarkup()
#             reply_button = InlineKeyboardButton("🔄 ریپلای کردن", callback_data=f"reply_{user.id}")
#             if self.db.is_user_blocked(user.id):
#                 block_button = InlineKeyboardButton("🔓 انبلاک کردن", callback_data=f"unblock_{user.id}")
#             else:
#                 block_button = InlineKeyboardButton("🚫 بلاک کردن", callback_data=f"block_{user.id}")
#             markup.add(reply_button, block_button)
#
#             for admin_id in Config.ADMINS:
#                 self.bot.send_message(admin_id, text, reply_markup=markup)
#
#             self.bot.send_message(message.chat.id, "📨 پیام شما به ادمین ارسال شد. لطفاً منتظر پاسخ باشید.")
#         except Exception as e:
#             self.bot.send_message(message.chat.id, f"⚠️ خطا در ارسال پیام: {e}")
#
#     def reply_to_user(self, message: Message, user_id):
#         try:
#             self.bot.send_message(user_id, f"📢 پاسخ ادمین:\n{message.text}")
#             self.bot.reply_to(message, "✅ پاسخ شما ارسال شد.")
#         except Exception as e:
#             self.bot.reply_to(message, f"⚠️ خطا در ارسال پاسخ: {e}")
#
#     def block_user(self, user_id):
#         self.db.block_user(user_id)
#
#     def unblock_user(self, user_id):
#         self.db.unblock_user(user_id)
#
#     def register_handlers(self):
#         @self.bot.message_handler(commands=["contact_us"])
#         def ask_for_message(message: Message):
#             if self.db.is_user_blocked(message.from_user.id):
#                 self.bot.send_message(message.chat.id, "❌ شما بلاک شده‌اید و نمی‌توانید با ادمین ارتباط برقرار کنید.")
#                 return
#
#             if not self.is_member(message.from_user.id):
#                 self.bot.send_message(
#                     message.chat.id,
#                     "❗️ برای استفاده از این بخش، لطفاً ابتدا در کانال زیر عضو شوید:",
#                     reply_markup=self.gen_subscription_markup()
#                 )
#                 return
#
#             if message.from_user.id in Config.ADMINS:
#                 self.bot.send_message(message.chat.id, "⚠️ ادمین نمی‌تواند به خودش پیام بفرستد!")
#                 return
#
#             self.bot.send_message(message.chat.id, "✍️ لطفاً پیام خود را بنویسید و ارسال کنید.")
#             self.bot.register_next_step_handler(message, self.forward_to_admin)
#
#         @self.bot.callback_query_handler(func=lambda call: call.data == "check_membership_contact")
#         def check_membership_contact(call):
#             if self.is_member(call.from_user.id):
#                 self.bot.send_message(call.message.chat.id, "✅ شما عضو کانال هستید. لطفاً دوباره دستور /contact_us را ارسال کنید.")
#             else:
#                 self.bot.answer_callback_query(call.id, "❌ هنوز عضو کانال نیستید.")
#
#         @self.bot.callback_query_handler(func=lambda call: call.data.startswith("reply_"))
#         def handle_reply_button(call):
#             user_id = int(call.data.split("_")[1])
#             self.bot.send_message(call.message.chat.id, "✍️ لطفاً پیام خود را بنویسید تا به کاربر ارسال شود.")
#             self.bot.register_next_step_handler(call.message, self.reply_to_user, user_id)
#
#         @self.bot.callback_query_handler(func=lambda call: call.data.startswith("block_"))
#         def handle_block_button(call):
#             user_id = int(call.data.split("_")[1])
#             self.block_user(user_id)
#             self.bot.send_message(call.message.chat.id, "🚫 کاربر بلاک شد.")
#
#             markup = InlineKeyboardMarkup()
#             unblock_button = InlineKeyboardButton("🔓 انبلاک کردن", callback_data=f"unblock_{user_id}")
#             markup.add(unblock_button)
#             self.bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=markup)
#
#         @self.bot.callback_query_handler(func=lambda call: call.data.startswith("unblock_"))
#         def handle_unblock_button(call):
#             user_id = int(call.data.split("_")[1])
#             self.unblock_user(user_id)
#             self.bot.send_message(call.message.chat.id, "🔓 کاربر انبلاک شد.")
#
#             markup = InlineKeyboardMarkup()
#             block_button = InlineKeyboardButton("🚫 بلاک کردن", callback_data=f"block_{user_id}")
#             markup.add(block_button)
#             self.bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=markup)
from telebot import TeleBot
from telebot.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from mybot.config import Config

from mybot.database import Database
class ContactAdmin:
    def __init__(self, bot: TeleBot):
        self.bot = bot
        self.db = Database()
        self.register_handlers()

    def forward_to_admin(self, message: Message):
        try:
            if self.db.is_user_blocked(message.from_user.id):
                self.bot.send_message(message.chat.id, "❌ شما بلاک شده‌اید و نمی‌توانید با ادمین ارتباط برقرار کنید.")
                return

            user = message.from_user
            username = f"@{user.username}" if user.username else f"(User ID: {user.id})"
            text = f"📩 پیام جدید از {username}:\n\n{message.text}"

            markup = InlineKeyboardMarkup()
            reply_button = InlineKeyboardButton("🔄 ریپلای کردن", callback_data=f"reply_{message.chat.id}")

            if self.db.is_user_blocked(message.from_user.id):
                block_button = InlineKeyboardButton("🔓 انبلاک کردن", callback_data=f"unblock_{message.chat.id}")
            else:
                block_button = InlineKeyboardButton("🚫 بلاک کردن", callback_data=f"block_{message.chat.id}")

            markup.add(reply_button, block_button)

            for admin_id in Config.ADMINS:
                self.bot.send_message(admin_id, text, reply_markup=markup)

            self.bot.send_message(message.chat.id, "📨 پیام شما به ادمین ارسال شد. لطفاً منتظر پاسخ باشید.")
        except Exception as e:
            self.bot.send_message(message.chat.id, f"⚠️ خطا در ارسال پیام: {e}")

    def reply_to_user(self, message: Message, message_chat_id):
        try:
            self.bot.send_message(message_chat_id, f"📢 پاسخ ادمین:\n{message.text}")
            self.bot.reply_to(message, "✅ پاسخ شما ارسال شد.")
        except Exception as e:
            self.bot.reply_to(message, f"⚠️ خطا در ارسال پاسخ: {e}")

    def block_user(self, user_id):
        self.db.block_user(user_id)

    def unblock_user(self, user_id):
        self.db.unblock_user(user_id)

    def register_handlers(self):

        @self.bot.message_handler(commands=["contact_us"])
        def ask_for_message(message: Message):
            if self.db.is_user_blocked(message.from_user.id):
                self.bot.send_message(message.chat.id, "❌ شما بلاک شده‌اید و نمی‌توانید با ادمین ارتباط برقرار کنید.")
                return

            if message.from_user.id in Config.ADMINS:
                self.bot.send_message(message.chat.id, "⚠️ ادمین نمی‌تواند به خودش پیام بفرستد!")
                return

            self.bot.send_message(message.chat.id, "✍️ لطفاً پیام خود را بنویسید و ارسال کنید.")
            self.bot.register_next_step_handler(message, self.forward_to_admin)

        @self.bot.callback_query_handler(func=lambda call: call.data.startswith("reply_"))
        def handle_reply_button(call):
            message_chat_id = int(call.data.split("_")[1])

            self.bot.send_message(call.message.chat.id, "✍️ لطفاً پیام خود را بنویسید تا به کاربر ارسال شود.")
            self.bot.register_next_step_handler(call.message, self.reply_to_user, message_chat_id)

        @self.bot.callback_query_handler(func=lambda call: call.data.startswith("block_"))
        def handle_block_button(call):
            user_chat_id = int(call.data.split("_")[1])
            self.block_user(user_chat_id)
            self.bot.send_message(call.message.chat.id, "🚫 کاربر بلاک شد.")

            markup = InlineKeyboardMarkup()
            unblock_button = InlineKeyboardButton("🔓 انبلاک کردن", callback_data=f"unblock_{user_chat_id}")
            markup.add(unblock_button)
            self.bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=markup)

        @self.bot.callback_query_handler(func=lambda call: call.data.startswith("unblock_"))
        def handle_unblock_button(call):
            user_chat_id = int(call.data.split("_")[1])
            self.unblock_user(user_chat_id)
            self.bot.send_message(call.message.chat.id, "🔓 کاربر انبلاک شد.")

            markup = InlineKeyboardMarkup()
            block_button = InlineKeyboardButton("🚫 بلاک کردن", callback_data=f"block_{user_chat_id}")
            markup.add(block_button)
            self.bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=markup)
