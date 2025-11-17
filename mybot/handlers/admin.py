import telebot
from telebot import types
from mybot.config import Config
from mybot.database import Database
from mybot.predictor import *

class AdminHandler:
    def __init__(self, bot: telebot.TeleBot):
        self.bot = bot
        self.db = Database()
        self.admin_states = {}
        self.register_handlers()

    # def is_admin(self, user_id):
    #     return int(user_id) in Config.ADMINS

    def register_handlers(self):

        @self.bot.message_handler(commands=['admin'])
        def admin_panel(message):
            # if not self.is_admin(message.from_user.id):
            #     self.bot.send_message(message.chat.id, "❌ شما دسترسی ادمین ندارید!")
            #     return

            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            markup.add(
                types.KeyboardButton("➕ افزودن محصول"),
                types.KeyboardButton("❌ حذف محصول"),
                types.KeyboardButton("✏️ ویرایش محصول"),
                types.KeyboardButton("📢 افزودن اعلامیه"),
                types.KeyboardButton("📂 دریافت فایل خریدها"),
                types.KeyboardButton("📊 مشاهده نمودار خرید ماهیانه"),
            )
            self.bot.send_message(
                message.chat.id,
                "✅ خوش آمدید ادمین عزیز!\nلطفاً یکی از گزینه‌های زیر را انتخاب کنید:",
                reply_markup=markup
            )
        @self.bot.message_handler(content_types=['photo'])
        def photo_handler(message):
            user_id = message.from_user.id

            if user_id not in self.admin_states:
                return

            step = self.admin_states[user_id]["step"]

            if step == "awaiting_photo":
                return receive_product_photo(message)

            if step == "editing_photo":
                return edit_photo(message)

            if step == "announcement_photo":
                return get_announcement_photo(message)

        @self.bot.message_handler(func=lambda m: m.text == "➕ افزودن محصول")
        def add_product_start(message):
            # if not self.is_admin(message.from_user.id):
            #     return
            self.admin_states[message.from_user.id] = {"step": "awaiting_photo"}
            self.bot.send_message(message.chat.id, "📸 لطفاً عکس محصول را ارسال کنید.")

        @self.bot.message_handler(content_types=['photo'])
        def receive_product_photo(message):
            if message.from_user.id not in self.admin_states or self.admin_states[message.from_user.id]["step"] != "awaiting_photo":
                return

            photo_id = message.photo[-1].file_id
            self.admin_states[message.from_user.id]["photo_id"] = photo_id
            self.admin_states[message.from_user.id]["step"] = "awaiting_title"
            self.bot.send_message(message.chat.id, "✏️ لطفاً عنوان محصول را وارد کنید.")

        @self.bot.message_handler(func=lambda m: m.from_user.id in self.admin_states and self.admin_states[m.from_user.id]["step"] == "awaiting_title")
        def receive_product_title(message):
            title = message.text
            self.admin_states[message.from_user.id]["title"] = title
            self.admin_states[message.from_user.id]["step"] = "awaiting_description"

            suggested_price = predict_price(title)
            if suggested_price:
                self.bot.send_message(message.chat.id, f"💡 قیمت پیشنهادی: {suggested_price:.0f} دلار")
            else:
                self.bot.send_message(message.chat.id, "⚠️ پیش‌بینی قیمت ناموفق بود.")

            self.bot.send_message(message.chat.id, "📝 لطفاً توضیحات محصول را وارد کنید.")

        @self.bot.message_handler(func=lambda m: m.from_user.id in self.admin_states and self.admin_states[m.from_user.id]["step"] == "awaiting_description")
        def receive_product_description(message):
            self.admin_states[message.from_user.id]["description"] = message.text
            self.admin_states[message.from_user.id]["step"] = "awaiting_price"
            self.bot.send_message(message.chat.id, "💰 لطفاً قیمت محصول را وارد کنید (به تومان).")

        @self.bot.message_handler(
            func=lambda m: m.from_user.id in self.admin_states and self.admin_states[m.from_user.id][
                "step"] == "awaiting_price")
        def receive_product_price(message):
            try:
                price = int(message.text)
                self.admin_states[message.from_user.id]["price"] = price
                self.admin_states[message.from_user.id]["step"] = "awaiting_category"

                markup = types.InlineKeyboardMarkup()
                categories = [
                    "تکنولوژی و دیجیتال", "مد و پوشاک", "خانه و آشپزخانه", "سرگرمی و بازی", "زیبایی و سلامت",
                    "خودرو و موتورسیکلت", "کتاب", "ورزش", "کودک", "سایر"
                ]
                for category in categories:
                    markup.add(types.InlineKeyboardButton(text=category, callback_data=f"category_{category}"))

                self.bot.send_message(message.chat.id, "📂 لطفاً دسته‌بندی محصول را انتخاب کنید:", reply_markup=markup)
            except ValueError:
                self.bot.send_message(message.chat.id, "❌ لطفاً قیمت را به عدد وارد کنید.")

        @self.bot.callback_query_handler(func=lambda call: call.data.startswith("category_"))
        def receive_product_category(call):
            if call.from_user.id not in self.admin_states or self.admin_states[call.from_user.id][
                "step"] != "awaiting_category":
                return

            category = call.data.split("category_")[1]
            data = self.admin_states.pop(call.from_user.id)
            self.db.add_product(data["photo_id"], data["title"], data["description"], data["price"], category)

            self.bot.send_photo(
                call.message.chat.id,
                data["photo_id"],
                caption=f"✅ محصول جدید اضافه شد!\n📌 نام: {data['title']}\n📝 توضیحات: {data['description']}\n💰 قیمت: {data['price']} تومان\n📂 دسته‌بندی: {category}"
            )
            self.bot.answer_callback_query(call.id, "✅ دسته‌بندی ثبت شد!")

        @self.bot.message_handler(func=lambda m: m.text == "❌ حذف محصول")
        def remove_product_start(message):
            # if not self.is_admin(message.from_user.id):
            #     return

            products = self.db.get_all_products()
            if not products:
                self.bot.send_message(message.chat.id, "📭 لیست محصولات خالی است.")
                return

            markup = types.InlineKeyboardMarkup()
            for p in products:
                markup.add(types.InlineKeyboardButton(
                    text=f"🗑 {p[2]} - {p[4]} تومان", callback_data=f"delete_{p[0]}"
                ))

            self.bot.send_message(message.chat.id, "❌ محصول موردنظر را برای حذف انتخاب کنید:", reply_markup=markup)

        @self.bot.callback_query_handler(func=lambda call: call.data.startswith("delete_"))
        def delete_product(call):
            # if not self.is_admin(call.from_user.id):
            #     return
            pid = int(call.data.split("_")[1])
            self.db.delete_product(pid)
            self.bot.answer_callback_query(call.id, "✅ محصول حذف شد.")
            self.bot.send_message(call.message.chat.id, "🗑 محصول با موفقیت حذف شد! 🚀")

        @self.bot.message_handler(func=lambda m: m.text == "✏️ ویرایش محصول")
        def edit_product_start(message):
            # if not self.is_admin(message.from_user.id):
            #     return

            products = self.db.get_all_products()
            if not products:
                self.bot.send_message(message.chat.id, "📭 لیست محصولات خالی است.")
                return

            markup = types.InlineKeyboardMarkup()
            for p in products:
                markup.add(types.InlineKeyboardButton(
                    text=f"🖊 {p[2]} - {p[4]} تومان", callback_data=f"edit_{p[0]}"
                ))

            self.bot.send_message(message.chat.id, "✏️ محصول موردنظر برای ویرایش را انتخاب کنید:", reply_markup=markup)

        @self.bot.callback_query_handler(func=lambda call: call.data.startswith("edit_"))
        def edit_product_select(call):
            # if not self.is_admin(call.from_user.id):
            #     return

            pid = int(call.data.split("_")[1])
            product = self.db.get_product_by_id(pid)
            if not product:
                self.bot.answer_callback_query(call.id, "❌ محصول یافت نشد.")
                return

            self.admin_states[call.from_user.id] = {"step": "editing", "product_id": pid}
            self.bot.answer_callback_query(call.id)
            self.bot.send_message(call.message.chat.id, "➤ یکی از گزینه‌های ویرایش را ارسال کنید(عدد گزینه را وارد کنید):\n\n1. تغییر عنوان\n2. تغییر توضیحات\n3. تغییر قیمت\n4. تغییر عکس")

        @self.bot.message_handler(func=lambda m: m.from_user.id in self.admin_states and self.admin_states[m.from_user.id]["step"] == "editing")
        def edit_product(message):
            # if not self.is_admin(message.from_user.id):
            #     return

            if message.text == "1":
                self.admin_states[message.from_user.id]["step"] = "editing_title"
                self.bot.send_message(message.chat.id, "✏️ لطفاً عنوان جدید را ارسال کنید.")
            elif message.text == "2":
                self.admin_states[message.from_user.id]["step"] = "editing_description"
                self.bot.send_message(message.chat.id, "📝 لطفاً توضیحات جدید را ارسال کنید.")
            elif message.text == "3":
                self.admin_states[message.from_user.id]["step"] = "editing_price"
                self.bot.send_message(message.chat.id, "💰 لطفاً قیمت جدید را ارسال کنید.")
            elif message.text == "4":
                self.admin_states[message.from_user.id]["step"] = "editing_photo"
                self.bot.send_message(message.chat.id, "📸 لطفاً عکس جدید را ارسال کنید.")
            else:
                self.bot.send_message(message.chat.id, "❌ گزینه معتبر نیست.")

        @self.bot.message_handler(func=lambda m: m.from_user.id in self.admin_states and self.admin_states[m.from_user.id]["step"] == "editing_title")
        def edit_title(message):
            self.db.update_product_title(self.admin_states[message.from_user.id]["product_id"], message.text)
            self.bot.send_message(message.chat.id, "✅ عنوان با موفقیت تغییر کرد.")
            self.admin_states.pop(message.from_user.id)

        @self.bot.message_handler(func=lambda m: m.from_user.id in self.admin_states and self.admin_states[m.from_user.id]["step"] == "editing_description")
        def edit_description(message):
            self.db.update_product_description(self.admin_states[message.from_user.id]["product_id"], message.text)
            self.bot.send_message(message.chat.id, "✅ توضیحات با موفقیت تغییر کرد.")
            self.admin_states.pop(message.from_user.id)

        @self.bot.message_handler(func=lambda m: m.from_user.id in self.admin_states and self.admin_states[m.from_user.id]["step"] == "editing_price")
        def edit_price(message):
            try:
                price = int(message.text)
                self.db.update_product_price(self.admin_states[message.from_user.id]["product_id"], price)
                self.bot.send_message(message.chat.id, "✅ قیمت با موفقیت تغییر کرد.")
                self.admin_states.pop(message.from_user.id)
            except ValueError:
                self.bot.send_message(message.chat.id, "❌ قیمت باید عدد باشد.")

        @self.bot.message_handler(
            func=lambda m: m.from_user.id in self.admin_states and self.admin_states[m.from_user.id][
                "step"] == "editing_photo")
        def edit_photo(message):
            print(f"Received message from {message.from_user.id}")

            if not message.photo:
                self.bot.send_message(message.chat.id, "❌ لطفاً عکس ارسال کنید.")
                print("No photo received!")
                return

            photo_id = message.photo[-1].file_id

            product_id = self.admin_states[message.from_user.id]["product_id"]
            self.db.update_product_photo(product_id, photo_id)

            self.bot.send_message(message.chat.id, "✅ عکس با موفقیت تغییر کرد.")
            self.admin_states.pop(message.from_user.id)

        @self.bot.message_handler(func=lambda m: m.text == "📢 افزودن اعلامیه")
        def add_announcement_start(message):
            # if not self.is_admin(message.from_user.id):
            #     return
            self.bot.send_message(message.chat.id, "لطفاً توضیحات اعلامیه را وارد کنید.")
            self.bot.register_next_step_handler(message, get_announcement_description)

        def get_announcement_description(message):
            description = message.text
            self.bot.send_message(message.chat.id, "لطفاً عکس اعلامیه را ارسال کنید.")
            self.bot.register_next_step_handler(message, get_announcement_photo, description)

        def get_announcement_photo(message, description):
            if message.photo:
                photo_id = message.photo[-1].file_id
                save_announcement(description, photo_id)
                self.bot.send_message(message.chat.id,
                                      "اعلامیه با موفقیت ثبت شد. حالا برای ارسال به همه کاربران آماده است.")
                send_announcement_to_all(description, photo_id)
            else:
                self.bot.send_message(message.chat.id, "لطفاً یک عکس ارسال کنید.")

        def save_announcement(description, photo_id):
            self.db.add_announcement(description, photo_id)

        def send_announcement_to_all(description, photo_id):
            all_users = self.db.get_all_users()
            for user in all_users:
                try:
                    self.bot.send_photo(user[0], photo_id, caption=description)
                except Exception as e:
                    print(f"Error sending announcement to user {user[0]}: {e}")

        @self.bot.message_handler(func=lambda message: message.text == "📂 دریافت فایل خریدها")
        def send_purchases_excel(message):
            # if not self.is_admin(message.from_user.id):
            #     return

            file_path = self.db.export_purchases_to_excel()
            if file_path:
                with open(file_path, 'rb') as file:
                    self.bot.send_document(message.chat.id, file)
            else:
                self.bot.send_message(message.chat.id, "⛔ هیچ خریدی ثبت نشده است!")

        @self.bot.message_handler(func=lambda message: message.text == "📊 مشاهده نمودار خرید ماهیانه")
        def send_monthly_purchase_chart(message):
            self.db.send_monthly_purchase_chart(self.bot, message)