<div align="center">

# Hard Mute Business

**Мут собеседника в личке через Telegram Business: сообщения удаляются у обоих**

![Python](https://img.shields.io/badge/Python%203.11+-3776AB?logo=python&logoColor=white)
![aiogram 3](https://img.shields.io/badge/aiogram%203-2CA5E0?logo=telegram&logoColor=white)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

</div>

## О проекте

Мут любого собеседника в личке через **Telegram Business**: бот получает `business_message` в момент прихода сообщения и сразу удаляет его у обоих. Premium не нужен: с обновления Bot API от 8 мая 2026 бизнес-боты работают на обычных аккаунтах.

## Команды

Пишутся прямо в чат с человеком и сразу удаляются:

| Команда | Что делает |
|---|---|
| `.mute` | замутить этот чат |
| `.unmute` | снять мут |
| `.mutes` | список замученных с кнопками размута (придёт в чат с ботом) |

Если у собеседника свой бот, который переотправляет сообщения после удаления, каждый дубль удаляется так же.

## Настройка

1. @BotFather → /mybots → бот → Bot Settings → Secretary Mode → включить.
2. Настройки Telegram → Telegram для бизнеса → Чат-боты → добавить бота.
3. Дать боту право «Удалять сообщения».

## Запуск

```sh
pip install -r requirements.txt
cp .env.example .env   # BOT_TOKEN
python main.py
```

---

<p align="center">Автор: <b>severom</b> · нужен похожий бот? Пишите в Telegram <a href="https://t.me/cunemu"><b>@cunemu</b></a></p>
