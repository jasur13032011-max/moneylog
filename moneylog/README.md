# MoneyLog

**MoneyLog** — foydalanuvchilarning xarajatlarini kategoriyalar bo‘yicha qayd etish va tahlil qilishga mo‘ljallangan monorepo loyiha. Loyiha **Flask backend** (`flask_backend/`) va **Telegram bot** (`telegram_bot/`) modullaridan iborat.

## Loyiha tuzilmasi

```text
moneylog/
├── .gitignore
├── README.md
├── flask_backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   ├── static/
│   │   ├── templates/
│   │   └── ...
│   └── requirements.txt
└── telegram_bot/
    ├── bot.py
    └── requirements.txt
```

## Mahalliy ishga tushirish

### 1. Repozitoriyani klonlash va `.env` sozlash
```bash
git clone [https://github.com/](https://github.com/)<username>/moneylog.git
cd moneylog
```

### 2. Flask backend
```bash
cd flask_backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
flask --app app run --debug
```

### 3. Telegram bot
```bash
cd telegram_bot
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python bot.py
```

---

## Ma'lumotlar bazasi sxemasi (PostgreSQL / SQL)

Sxema `users`, `categories` va `expenses` jadvallaridan tashkil topgan.

```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    telegram_id BIGINT UNIQUE NOT NULL,
    username VARCHAR(64),
    full_name VARCHAR(128) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE categories (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(64) NOT NULL,
    kind VARCHAR(16) NOT NULL CHECK (kind IN ('expense', 'income')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, name, kind)
);

CREATE TABLE expenses (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category_id BIGINT REFERENCES categories(id) ON DELETE SET NULL,
    amount NUMERIC(10, 2) NOT NULL CHECK (amount > 0),
    currency VARCHAR(8) NOT NULL DEFAULT 'UZS',
    note TEXT,
    spent_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_expenses_user_spent_at ON expenses (user_id, spent_at DESC);
CREATE INDEX idx_expenses_category_id ON expenses (category_id);
```

### Nega pul summasi uchun `NUMERIC(10, 2)` ishlatiladi, `FLOAT` emas?

1. **Aniqlik (exact decimal vs. binary floating-point):** `NUMERIC(10, 2)` (ba'zi TIZIMlarda `DECIMAL(10, 2)`) o‘nli kasrni **aniq o‘nlik sanoq tizimida** saqlaydi (`10` — jami raqamlar soni, `2` — kasr qismidagi raqamlar soni; maksimal qiymat `99999999.99`). `FLOAT` / `DOUBLE PRECISION` esa IEEE 754 ikkilik suzuvchi nuqtali formatda ishlaydi va ko‘plab o‘nli kasrlarni aniq ifodalay olmaydi (masalan, `0.1 + 0.2` ikkilikda `0.30000000000000004` kabi kichik xatolik berishi mumkin).
2. **Yig‘indi va balans xatolarining oldini olish:** Moliyaviy hisob-kitoblarda yuzlab yoki minglab yozuvlarni qo‘shganda `FLOAT`dagi mikroskopik yaxlitlash xatolari jamlana boradi va hisobotlarda tiyin/sent tafovutlari paydo bo‘ladi. `NUMERIC(10, 2)` bunday yaxlitlash xatolarisiz aniq qo‘shish va ayirishni ta'minlaydi.
3. **Biznes qoidalariga moslik:** Pul miqdorida kasr qismi odatda 2 xonagacha (yoki valyuta qoidasiga ko‘ra belgilangan aniqlikda) qat'iy belgilanadi. `NUMERIC(10, 2)` sxema darajasida ortiqcha kasr xonalarini nazorat qilishga yordam beradi.