import telebot
from telebot import types
from mybot.database import Database

CHANNEL_ID = "-1002651097666"
CHANNEL_LINK = "https://t.me/test_silentshop"

class StartHandler:
    def __init__(self, bot):
        self.bot = bot
        self.db = Database()
        self.register_handlers()

    def is_member(self, user_id):
        try:
            member = self.bot.get_chat_member(CHANNEL_ID, user_id)
            return member.status in ["creator", "administrator", "member"]
        except:
            return False

    def gen_subscription_markup(self):
        markup = types.InlineKeyboardMarkup()
        markup.add(
            types.InlineKeyboardButton("📢 عضویت در کانال", url=CHANNEL_LINK),
            types.InlineKeyboardButton("🔁 بررسی عضویت", callback_data="check_membership")
        )
        return markup

    def register_handlers(self):
        @self.bot.message_handler(commands=['start'])
        def send_welcome(message):
            user_id = message.from_user.id
            if not self.is_member(user_id):
                self.bot.send_message(
                    message.chat.id,
                    "❗️ برای استفاده از ربات، لطفاً ابتدا در کانال زیر عضو شوید:",
                    reply_markup=self.gen_subscription_markup()
                )
                return

            self.db.add_user(user_id)
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            markup.add(
                types.KeyboardButton("👀 دیدن محصولات"),
                types.KeyboardButton("🛒 سبد خرید"),
                types.KeyboardButton("🔍 جستجوی محصول")
            )

            self.bot.send_message(
                message.chat.id,
                "سلام! به فروشگاه ما خوش آمدید. برای مشاهده محصولات یا سبد خرید، یکی از دکمه‌ها را انتخاب کنید.",
                reply_markup=markup
            )

        @self.bot.callback_query_handler(func=lambda call: call.data == "check_membership")
        def check_membership(call):
            user_id = call.from_user.id
            if self.is_member(user_id):
                self.bot.send_message(call.message.chat.id, "✅ شما عضو کانال هستید. اکنون می‌توانید از ربات استفاده کنید.")
                send_welcome(call.message)
            else:
                self.bot.answer_callback_query(call.id, "❌ هنوز عضو کانال نیستید.")

        def only_members(func):
            def wrapper(message):
                if self.is_member(message.from_user.id):
                    func(message)
            return wrapper

        def only_members_callback(func):
            def wrapper(call):
                if self.is_member(call.from_user.id):
                    func(call)
            return wrapper

        @self.bot.message_handler(func=lambda message: message.text == "👀 دیدن محصولات")
        @only_members
        def show_products(message):
            categories = [
                "تکنولوژی و دیجیتال", "مد و پوشاک", "خانه و آشپزخانه",
                "سرگرمی و بازی", "زیبایی و سلامت", "خودرو و موتورسیکلت",
                "کتاب", "ورزش", "کودک", "سایر"
            ]
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
            for category in categories:
                markup.add(types.KeyboardButton(category))

            self.bot.send_message(message.chat.id, "لطفاً دسته بندی مورد نظر خود را انتخاب کنید:", reply_markup=markup)

        @self.bot.message_handler(func=lambda message: message.text in [
            "تکنولوژی و دیجیتال", "مد و پوشاک", "خانه و آشپزخانه",
            "سرگرمی و بازی", "زیبایی و سلامت", "خودرو و موتورسیکلت",
            "کتاب", "ورزش", "کودک", "سایر"
        ])
        @only_members
        def show_products_by_category(message):
            category = message.text
            products = self.db.get_products_by_category(category)

            if not products:
                self.bot.send_message(message.chat.id, "🚫 هیچ محصولی در این دسته بندی موجود نیست.")
                return

            for product in products:
                product_info = f"💰 قیمت: {product[4]} تومان\n📝 توضیحات: {product[3]}"
                self.bot.send_photo(
                    message.chat.id,
                    product[1],
                    caption=f"📦 {product[2]}\n{product_info}"
                )
                markup = types.InlineKeyboardMarkup()
                markup.add(types.InlineKeyboardButton("🛒 اضافه به سبد خرید", callback_data=f"add_to_cart_{product[0]}"))
                self.bot.send_message(message.chat.id, "برای افزودن این محصول به سبد خرید، دکمه زیر را فشار دهید.", reply_markup=markup)

        @self.bot.callback_query_handler(func=lambda call: call.data.startswith("add_to_cart_"))
        @only_members_callback
        def add_to_cart(call):
            product_id = int(call.data.split("_")[3])
            user_id = call.from_user.id
            self.db.add_to_cart(user_id, product_id, quantity=1)
            self.bot.answer_callback_query(call.id, "محصول به سبد خرید شما اضافه شد!")

        @self.bot.message_handler(func=lambda message: message.text == "🛒 سبد خرید")
        @only_members
        def view_cart(message):
            user_id = message.from_user.id
            cart_items = self.db.get_cart_items(user_id)

            if not cart_items:
                self.bot.send_message(message.chat.id, "سبد خرید شما خالی است.")
                return

            cart_info = ""
            total = 0
            for item in cart_items:
                _, title, price, qty = item
                cart_info += f"📦 {title} - {qty} عدد - {price} تومان\n"
                total += price * qty

            cart_info += f"\n💰 مجموع: {total} تومان"
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("✅ خرید", callback_data="confirm_purchase"))
            self.bot.send_message(message.chat.id, cart_info, reply_markup=markup)

        @self.bot.callback_query_handler(func=lambda call: call.data == "confirm_purchase")
        @only_members_callback
        def confirm_purchase(call):
            markup = types.InlineKeyboardMarkup()
            markup.add(
                types.InlineKeyboardButton("✅ بله", callback_data="finalize_purchase"),
                types.InlineKeyboardButton("❌ خیر", callback_data="cancel_purchase")
            )
            self.bot.send_message(call.message.chat.id, "آیا از خرید خود مطمئن هستید؟", reply_markup=markup)

        @self.bot.callback_query_handler(func=lambda call: call.data == "finalize_purchase")
        @only_members_callback
        def finalize_purchase(call):
            user_id = call.from_user.id
            cart_items = self.db.get_cart_items(user_id)

            if not cart_items:
                self.bot.send_message(call.message.chat.id, "سبد خرید شما خالی است.")
                return

            for item in cart_items:
                _, name, price, qty = item
                self.db.record_purchase(user_id, name, price, qty)

            self.db.empty_cart(user_id)
            self.bot.send_message(call.message.chat.id, "✅ خرید شما با موفقیت انجام شد!")

        @self.bot.callback_query_handler(func=lambda call: call.data == "cancel_purchase")
        @only_members_callback
        def cancel_purchase(call):
            self.bot.send_message(call.message.chat.id, "❌ خرید لغو شد.")

        @self.bot.message_handler(commands=['clear_cart'])
        @only_members
        def clear_cart(message):
            user_id = message.from_user.id
            self.db.clear_cart(user_id)
            self.bot.send_message(message.chat.id, "🗑 سبد خرید شما پاک شد.")

        @self.bot.message_handler(func=lambda message: message.text == "🔍 جستجوی محصول")
        @only_members
        def request_product_search(message):
            self.bot.send_message(message.chat.id, "لطفاً نام محصول مورد نظر را وارد کنید:")
            self.bot.register_next_step_handler(message, search_product_by_name)

        def search_product_by_name(message):
            if not self.is_member(message.from_user.id):
                return

            name = message.text
            products = self.db.search_products_by_name(name)

            if not products:
                self.bot.send_message(message.chat.id, "❌ محصولی با این نام یافت نشد.")
                return

            for product in products:
                product_info = f"💰 قیمت: {product[4]} تومان\n📝 توضیحات: {product[3]}"
                self.bot.send_photo(message.chat.id, product[1], caption=f"📦 {product[2]}\n{product_info}")
                markup = types.InlineKeyboardMarkup()
                markup.add(types.InlineKeyboardButton("🛒 اضافه به سبد خرید", callback_data=f"add_to_cart_{product[0]}"))
                self.bot.send_message(message.chat.id, "برای افزودن این محصول به سبد خرید، دکمه زیر را فشار دهید.", reply_markup=markup)
