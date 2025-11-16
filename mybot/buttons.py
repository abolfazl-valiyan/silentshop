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

# import telebot
# from telebot import types
# from mybot.database import Database

# class StartHandler:
#     def __init__(self, bot):
#         self.bot = bot
#         self.db = Database()
#         self.register_handlers()
#
#     def register_handlers(self):
#         @self.bot.message_handler(commands=['start'])
#         def send_welcome(message):
#             user_id = message.from_user.id
#             self.db.add_user(user_id)
#             markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
#             view_products_button = types.KeyboardButton("👀 دیدن محصولات")
#             view_cart_button = types.KeyboardButton("🛒 سبد خرید")
#             search_button = types.KeyboardButton("🔍 جستجوی محصول")
#             markup.add(view_products_button, view_cart_button,search_button)
#
#             self.bot.send_message(message.chat.id,
#                                   "سلام! به فروشگاه ما خوش آمدید. برای مشاهده محصولات یا سبد خرید، یکی از دکمه‌ها را انتخاب کنید.",
#                                   reply_markup=markup)
#
#         @self.bot.message_handler(func=lambda message: message.text == "👀 دیدن محصولات")
#         def show_products(message):
#             categories = ["تکنولوژی و دیجیتال", "مد و پوشاک", "خانه و آشپزخانه", "سرگرمی و بازی",
#                           "زیبایی و سلامت", "خودرو و موتورسیکلت", "کتاب", "ورزش", "کودک", "سایر"]
#
#             markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
#             for category in categories:
#                 category_button = types.KeyboardButton(category)
#                 markup.add(category_button)
#
#             self.bot.send_message(message.chat.id, "لطفاً دسته بندی مورد نظر خود را انتخاب کنید:",
#                                   reply_markup=markup)
#
#         @self.bot.message_handler(func=lambda message: message.text in
#                                   ["تکنولوژی و دیجیتال", "مد و پوشاک", "خانه و آشپزخانه",
#                                    "سرگرمی و بازی", "زیبایی و سلامت", "خودرو و موتورسیکلت",
#                                    "کتاب", "ورزش", "کودک", "سایر"])
#         def show_products_by_category(message):
#             category = message.text
#             products = self.db.get_products_by_category(category)
#
#             if not products:
#                 self.bot.send_message(message.chat.id, "🚫 هیچ محصولی در این دسته بندی موجود نیست.")
#                 return
#
#             for product in products:
#                 product_info = f"💰 قیمت: {product[4]} تومان\n"  # قیمت محصول
#                 product_info += f"📝 توضیحات: {product[3]}\n"  # توضیحات محصول
#
#                 # ارسال عکس محصول
#                 self.bot.send_photo(
#                     message.chat.id,
#                     product[1],  # آیدی عکس که در دیتابیس ذخیره شده است (photo_id)
#                     caption=f"📦 {product[2]}\n{product_info}"  # اطلاعات محصول شامل عنوان، قیمت و توضیحات
#                 )
#
#                 # دکمه اضافه به سبد خرید
#                 markup = types.InlineKeyboardMarkup()
#                 add_to_cart_button = types.InlineKeyboardButton("🛒 اضافه به سبد خرید", callback_data=f"add_to_cart_{product[0]}")
#                 markup.add(add_to_cart_button)
#
#                 self.bot.send_message(message.chat.id, "برای افزودن این محصول به سبد خرید، دکمه زیر را فشار دهید.",
#                                       reply_markup=markup)
#
#         @self.bot.callback_query_handler(func=lambda call: call.data.startswith("add_to_cart_"))
#         def add_to_cart(call):
#             product_id = int(call.data.split("_")[3])
#             user_id = call.from_user.id  # استفاده از ID کاربر
#
#             self.db.add_to_cart(user_id=user_id, product_id=product_id, quantity=1)
#
#             self.bot.answer_callback_query(call.id, "محصول به سبد خرید شما اضافه شد!")
#
#         @self.bot.message_handler(func=lambda message: message.text == "🛒 سبد خرید")
#
#         @self.bot.message_handler(func=lambda message: message.text == "🛒 سبد خرید")
#         def view_cart(message):
#             user_id = message.from_user.id
#             cart_items = self.db.get_cart_items(user_id)
#
#             if not cart_items:
#                 self.bot.send_message(message.chat.id, "سبد خرید شما خالی است.")
#                 return
#
#             cart_info = ""
#             total_price = 0
#             for item in cart_items:
#                 product_id, title, price, quantity = item
#                 cart_info += f"📦 {title} - {quantity} عدد - {price} تومان\n"
#                 total_price += price * quantity
#
#             cart_info += f"\n💰 مجموع: {total_price} تومان"
#
#             markup = types.InlineKeyboardMarkup()
#             buy_button = types.InlineKeyboardButton("✅ خرید", callback_data="confirm_purchase")
#             markup.add(buy_button)
#
#             self.bot.send_message(message.chat.id, cart_info, reply_markup=markup)
#
#         @self.bot.callback_query_handler(func=lambda call: call.data == "confirm_purchase")
#         def confirm_purchase(call):
#             markup = types.InlineKeyboardMarkup()
#             yes_button = types.InlineKeyboardButton("✅ بله", callback_data="finalize_purchase")
#             no_button = types.InlineKeyboardButton("❌ خیر", callback_data="cancel_purchase")
#             markup.add(yes_button, no_button)
#
#             self.bot.send_message(call.message.chat.id, "آیا از خرید خود مطمئن هستید؟", reply_markup=markup)
#
#         @self.bot.callback_query_handler(func=lambda call: call.data == "finalize_purchase")
#         def finalize_purchase(call):
#             user_id = call.from_user.id
#             cart_items = self.db.get_cart_items(user_id)
#
#             if not cart_items:
#                 self.bot.send_message(call.message.chat.id, "سبد خرید شما خالی است.")
#                 return
#
#             for item in cart_items:
#                 _, product_name, product_price, quantity = item  # product_id را حذف کن
#                 self.db.record_purchase(user_id, product_name, product_price,
#                                         quantity)  # حالا فقط ۴ آرگومان ارسال می‌شود
#
#             self.db.empty_cart(user_id)  # پاک کردن سبد خرید بعد از خرید موفق
#
#             self.bot.send_message(call.message.chat.id, "✅ خرید شما با موفقیت انجام شد! سپاس از خرید شما.")
#
#         @self.bot.callback_query_handler(func=lambda call: call.data == "cancel_purchase")
#         def cancel_purchase(call):
#             self.bot.send_message(call.message.chat.id, "❌ خرید لغو شد.")
#
#
#         @self.bot.message_handler(commands=['clear_cart'])
#         def clear_cart(message):
#             user_id = message.from_user.id
#             self.db.clear_cart(user_id)
#
#             self.bot.send_message(message.chat.id, "سبد خرید شما پاک شد!")
#         @self.bot.message_handler(func=lambda message: message.text == "🔍 جستجوی محصول")
#         def request_product_search(message):
#             self.bot.send_message(message.chat.id, "لطفاً نام محصول مورد نظر خود را وارد کنید:")
#             self.bot.register_next_step_handler(message, search_product_by_name)
#
#         def search_product_by_name(message):
#             product_name = message.text
#             products = self.db.search_products_by_name(product_name)
#
#             if not products:
#                 self.bot.send_message(message.chat.id, "❌ محصولی با این نام یافت نشد.")
#                 return
#
#             for product in products:
#                 product_info = f"💰 قیمت: {product[4]} تومان\n"  # قیمت محصول
#                 product_info += f"📝 توضیحات: {product[3]}\n"  # توضیحات محصول
#
#                 self.bot.send_photo(
#                     message.chat.id,
#                     product[1],
#                     caption=f"📦 {product[2]}\n{product_info}"
#                 )
#
#                 markup = types.InlineKeyboardMarkup()
#                 add_to_cart_button = types.InlineKeyboardButton("🛒 اضافه به سبد خرید", callback_data=f"add_to_cart_{product[0]}")
#                 markup.add(add_to_cart_button)
#
#                 self.bot.send_message(message.chat.id, "برای افزودن این محصول به سبد خرید، دکمه زیر را فشار دهید.",
#                                       reply_markup=markup)
#
#
#
#
#
#
#
#
#
# from telebot import TeleBot
# from telebot.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
# from mybot.config import Config
#
# from mybot.database import Database
# class ContactAdmin:
#     def __init__(self, bot: TeleBot):
#         self.bot = bot
#         self.db = Database()
#         self.register_handlers()
#
#     def forward_to_admin(self, message: Message):
#         try:
#             if self.db.is_user_blocked(message.from_user.id):
#                 self.bot.send_message(message.chat.id, "❌ شما بلاک شده‌اید و نمی‌توانید با ادمین ارتباط برقرار کنید.")
#                 return
#
#             user = message.from_user
#             username = f"@{user.username}" if user.username else f"(User ID: {user.id})"
#             text = f"📩 پیام جدید از {username}:\n\n{message.text}"
#
#             markup = InlineKeyboardMarkup()
#             reply_button = InlineKeyboardButton("🔄 ریپلای کردن", callback_data=f"reply_{message.chat.id}")
#
#             if self.db.is_user_blocked(message.from_user.id):
#                 block_button = InlineKeyboardButton("🔓 انبلاک کردن", callback_data=f"unblock_{message.chat.id}")
#             else:
#                 block_button = InlineKeyboardButton("🚫 بلاک کردن", callback_data=f"block_{message.chat.id}")
#
#             markup.add(reply_button, block_button)
#
#             for admin_id in Config.ADMINS:
#                 self.bot.send_message(admin_id, text, reply_markup=markup)
#
#             self.bot.send_message(message.chat.id, "📨 پیام شما به ادمین ارسال شد. لطفاً منتظر پاسخ باشید.")
#         except Exception as e:
#             self.bot.send_message(message.chat.id, f"⚠️ خطا در ارسال پیام: {e}")
#
#     def reply_to_user(self, message: Message, message_chat_id):
#         try:
#             self.bot.send_message(message_chat_id, f"📢 پاسخ ادمین:\n{message.text}")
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
#
#         @self.bot.message_handler(commands=["contact_us"])
#         def ask_for_message(message: Message):
#             if self.db.is_user_blocked(message.from_user.id):
#                 self.bot.send_message(message.chat.id, "❌ شما بلاک شده‌اید و نمی‌توانید با ادمین ارتباط برقرار کنید.")
#                 return
#
#             if message.from_user.id in Config.ADMINS:
#                 self.bot.send_message(message.chat.id, "⚠️ ادمین نمی‌تواند به خودش پیام بفرستد!")
#                 return
#
#             self.bot.send_message(message.chat.id, "✍️ لطفاً پیام خود را بنویسید و ارسال کنید.")
#             self.bot.register_next_step_handler(message, self.forward_to_admin)
#
#         @self.bot.callback_query_handler(func=lambda call: call.data.startswith("reply_"))
#         def handle_reply_button(call):
#             message_chat_id = int(call.data.split("_")[1])
#
#             self.bot.send_message(call.message.chat.id, "✍️ لطفاً پیام خود را بنویسید تا به کاربر ارسال شود.")
#             self.bot.register_next_step_handler(call.message, self.reply_to_user, message_chat_id)
#
#         @self.bot.callback_query_handler(func=lambda call: call.data.startswith("block_"))
#         def handle_block_button(call):
#             user_chat_id = int(call.data.split("_")[1])
#             self.block_user(user_chat_id)
#             self.bot.send_message(call.message.chat.id, "🚫 کاربر بلاک شد.")
#
#             markup = InlineKeyboardMarkup()
#             unblock_button = InlineKeyboardButton("🔓 انبلاک کردن", callback_data=f"unblock_{user_chat_id}")
#             markup.add(unblock_button)
#             self.bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=markup)
#
#         @self.bot.callback_query_handler(func=lambda call: call.data.startswith("unblock_"))
#         def handle_unblock_button(call):
#             user_chat_id = int(call.data.split("_")[1])
#             self.unblock_user(user_chat_id)
#             self.bot.send_message(call.message.chat.id, "🔓 کاربر انبلاک شد.")
#
#             markup = InlineKeyboardMarkup()
#             block_button = InlineKeyboardButton("🚫 بلاک کردن", callback_data=f"block_{user_chat_id}")
#             markup.add(block_button)
#             self.bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=markup)
