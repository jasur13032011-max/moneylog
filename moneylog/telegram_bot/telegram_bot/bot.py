import os
from dotenv import load_dotenv

load_dotenv()


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN topilmadi. .env faylni tekshiring.")
    print("MoneyLog Telegram bot ishga tushirishga tayyor.")


if __name__ == "__main__":
    main()