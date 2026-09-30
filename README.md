# 🛍️ SilentShop Telegram Store Bot

[![pyTelegramBotAPI](https://img.shields.io/badge/pyTelegramBotAPI-4.26.0-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://github.com/eternnoir/pyTelegramBotAPI)
[![Flask](https://img.shields.io/badge/Flask-3.1.0-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![scikit-learn](https://img.shields.io/badge/ML-scikit--learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

A fully featured **Telegram Store Bot** for an online shop. Built using **pyTelegramBotAPI 4.x**, **Flask**, and **scikit-learn**, this bot manages everything from gated channel-membership onboarding, category-based product browsing, shopping cart management, and guest checkout to a full admin panel, ML-assisted price suggestions, announcement broadcasting, and Excel sales exports.

Designed with clear separation of concerns in mind, each capability is encapsulated as a dedicated module under the `mybot` package, keeping the codebase readable and easy to extend.

---

## 🗺️ System Architecture & Domain Modeling

This project follows a lightweight single-package architecture backed by a single SQLite database. You can review the core entity map below:

```mermaid
erDiagram
    USER ||--o{ CART : "owns"
    USER ||--o{ PURCHASE : "makes"
    USER {
        int id
        bool blocked
    }

    PRODUCT ||--o{ CART : "added as"
    PRODUCT {
        string photo_id
        string title
        string description
        int price
        string category
    }

    CART {
        int user_id
        int product_id
        int quantity
    }

    PURCHASE {
        int user_id
        string product_name
        int product_price
        int quantity
        datetime purchase_date
    }

    ANNOUNCEMENT {
        string description
        string photo_id
    }
```

---

## 🚀 Key Modules & Capabilities

### 🛍️ 1. Storefront & Product Catalog (`handlers/start.py`)
* **Category Browsing**: Pre-configured Farsi product categories (`تکنولوژی و دیجیتال`, `مد و پوشاک`, `خانه و آشپزخانه`, `سرگرمی و بازی`, `زیبایی و سلامت`, `خودرو و موتورسیکلت`, `کتاب`, `ورزش`, `کودک`, `سایر`).
* **Rich Product Cards**: Photos rendered with title, description and price captions, plus a one-tap "add to cart" action.
* **Product Search**: Name-based search (`LIKE`) across the entire catalog.

### 🛒 2. Shopping Cart & Checkout (`database.py`)
* **Cart Management**: Per-user carts with quantity tracking, item removal, and live total computation.
* **Purchase Flow**: Confirmation dialog (`✅ بله` / `❌ خیر`), finalized orders recorded with timestamps, and cart cleanup via `/clear_cart`.

### 🔐 3. Channel Membership Gate (`handlers/start.py`)
* **Membership Enforcement**: The bot verifies channel membership (`get_chat_member`) before unlocking any store feature.
* **Join & Verify**: Inline buttons to join the channel and re-check membership with one tap.

### 👑 4. Admin Panel (`handlers/admin.py`)
* **Product CRUD**: Step-by-step wizards for adding (photo → title → description → price → category), editing (title / description / price / photo) and deleting products.
* **ML Price Suggestions**: The price predictor auto-suggests a price as soon as the admin enters the product title.
* **Announcements**: Create text + photo announcements and broadcast them to every registered user.

### 📊 5. Sales Analytics (`database.py`)
* **Purchase History**: Every order stored with product name, price, quantity and purchase date.
* **Excel Export**: All purchases exported into a self-formatted `.xlsx` sheet (`Purchases`).
* **Monthly Chart**: Matplotlib line chart of monthly purchase volume sent directly into the chat.

### 🤖 6. ML Price Prediction (`predictor.py`)
* **Model**: TF-IDF vectorizer + Ridge regression pipeline built with scikit-learn.
* **Training Data**: Trained on the `Online Retail.xlsx` dataset inside `Train_Price_Predictor.ipynb`.
* **Inference**: `predict_price(title)` returns a dollar-denominated suggested price during product creation.

### 📩 7. Contact & Moderation (`handlers/contact_us.py`)
* **Direct Contact**: `/contact_us` forwards user messages to every configured admin.
* **Admin Toolkit**: Reply directly to any user, and block/unblock users with one tap from the forwarded message.

---

## 🛠️ Tech Stack & Dependencies

* **Core Engine**: pyTelegramBotAPI (`4.26.0`) & Python (`3.12`)
* **Web Layer**: Flask (`3.1.0`) with Jinja2 templates for the public announcements page
* **Database**: Built-in SQLite (`shop.db`) with auto-created tables on startup
* **Machine Learning**: scikit-learn (`1.7.0rc1`) with a TF-IDF + Ridge price-prediction pipeline serialized as `price_predictor.pkl`
* **Data & Analytics**: pandas (`2.2.3`), numpy (`2.2.4`), matplotlib (`3.10.1`) & openpyxl (`3.1.5`) for exports and charts
* **Configuration**: python-dotenv (`1.0.1`) loading `BOT_TOKEN` & `ADMINS` from `.env`
* **HTTP Client**: requests (`2.32.3`) resolving announcement photo paths through the Telegram API
* **Localization**: Fully Farsi interface paired with a right-to-left (RTL) dark-themed web page

---

## 📂 Project Structure

```text
silentshop/
├── mybot/                        # Main bot package
│   ├── handlers/                 # Bot flows: start, admin, contact, commands
│   │   ├── start.py              # Membership gate, catalog & cart flows
│   │   ├── admin.py              # Admin panel, product CRUD & announcements
│   │   ├── contact_us.py         # Contact admin, replies & block/unblock
│   │   └── commands.py           # /help & /about handlers
│   ├── templates/                # Jinja2 templates
│   │   └── announcements.html    # RTL Farsi announcements page
│   ├── app.py                    # Flask announcements web server
│   ├── bot.py                    # Bot bootstrap & handler registration
│   ├── buttons.py                # Telegram commands & menu definitions
│   ├── config.py                 # .env-based configuration loader
│   ├── database.py               # SQLite data layer & analytics helpers
│   ├── predictor.py              # ML price prediction inference
│   ├── price_predictor.pkl       # Trained TF-IDF + Ridge model
│   ├── Train_Price_Predictor.ipynb    # Model training notebook
│   ├── Online Retail.xlsx        # Training dataset
│   └── shop.db                   # Runtime SQLite database
└── requirements.txt              # PIP dependencies manifest
```

---

## ⚡ Getting Started

### Option A: Local Setup (Native Python & SQLite)

1. **Clone the repository and create a virtual environment**:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Environment Variables**:
   Create a `mybot/.env` file and configure your bot credentials and admin list:
   ```ini
   BOT_TOKEN=your_telegram_bot_token
   ADMINS=123456789,987654321
   ```

4. **Run the bot**:
   ```bash
   python -m mybot.bot
   ```
   *The bot starts polling Telegram updates and prints `✅ بات در حال اجراست...` on success.*

---

### Option B: Announcements Web Page (Flask)

To serve the public announcements page that mirrors the photo announcements published by admins:

1. **Start the Flask server from inside the `mybot` directory**:
   ```bash
   cd mybot
   python app.py
   ```

2. **Open the page**:
   *Access the announcements feed at [http://127.0.0.1:5000/](http://127.0.0.1:5000/)*

The Flask app resolves each announcement photo through the Telegram Bot API (`getFile`) and renders a dark, RTL Farsi page listing all announcements.

---

## 📡 Telegram Commands & Interaction Flow

With the bot running, start a private chat with your bot and send `/start`.

### 1. Channel Membership Gate

The bot refuses to open the store until the user joins the channel, offering an inline menu:

```text
📢 عضویت در کانال      ->  Open the channel join link
🔁 بررسی عضویت          ->  Re-check membership status
```

### 2. Catalog, Cart & Checkout Flow

```text
/start
├─ 👀 دیدن محصولات ─> pick a category ─> 🛒 اضافه به سبد خرید
├─ 🛒 سبد خرید ──> live total ─> ✅ خرید ─> ✅ بله (finalize) / ❌ خیر (cancel)
└─ 🔍 جستجوی محصول ─> enter a product name
```

### 3. Admin Panel

Send `/admin` to open the management panel:

```text
➕ افزودن محصول              Step-by-step creation with ML price suggestion
❌ حذف محصول                 Remove a product from the catalog
✏️ ویرایش محصول              Edit title / description / price / photo
📢 افزودن اعلامیه            Create and broadcast an announcement
📂 دریافت فایل خریدها        Download all purchases as an Excel file
📊 مشاهده نمودار خرید ماهیانه Get the monthly purchase chart
```

---

## 🧪 Localization & Time

Designed for Farsi-speaking customers:
* **Language**: The entire bot interface and the announcements web page are localized in Farsi (`fa`), with a right-to-left (RTL) dark-themed layout.
* **Commands**: Registered with friendly Farsi titles (e.g. `شروع ربات 🚀` for `/start`).
* **Timestamps**: Purchase records are timestamped automatically with SQLite's `CURRENT_TIMESTAMP`.

---

## 📝 License

No license has been specified for this project, and no LICENSE file is included in the repository. Please contact the author for usage permissions.