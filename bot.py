import json
import os
import time
import urllib.request
import urllib.error

MENU = {
    "keyboard": [
        [{"text": "🎨 Создать изображение"},
         {"text": "🖼 Редактировать фото"}],
        [{"text": "ℹ️ Помощь"}]
    ],
    "resize_keyboard": True
}

def reply(message):
    text = (message.get("text") or "").strip()

    if text == "/start":
        return "Привет! Я Adamantium AI. Добро пожаловать!"

    if text in ("/help", "ℹ️ Помощь"):
        return "Отправь описание изображения или фотографию."

    if text == "🎨 Создать изображение":
        return "Опиши изображение, которое хочешь создать."

    if text == "🖼 Редактировать фото":
        return "Прикрепи фотографию и напиши, что изменить."

    if message.get("photo"):
        return "Фото получено! Генерация пока отключена."

    if text:
        return "Запрос получен! Сейчас работает тестовый режим."

    return "Отправь текст или фотографию."

def api(token, method, **params):
    data = json.dumps(params).encode()
    url = f"https://api.telegram.org/bot{token}/{method}"
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=45) as response:
        return json.load(response)["result"]

def run():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN")

    offset = 0
    print("Adamantium AI started", flush=True)

    while True:
        try:
            updates = api(
                token, "getUpdates",
                offset=offset, timeout=25,
                allowed_updates=["message"]
            )

            for update in updates:
                message = update.get("message", {})
                chat = message.get("chat", {})

                if chat.get("type") == "private":
                    api(
                        token, "sendMessage",
                        chat_id=chat["id"],
                        text=reply(message),
                        reply_markup=MENU
                    )

                offset = update["update_id"] + 1

        except Exception:
            time.sleep(5)

if __name__ == "__main__":
    run()
