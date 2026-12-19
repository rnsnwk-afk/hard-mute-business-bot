<p align="center">
  <picture>
    <source media="(max-width: 576px)" srcset="docs/readme/compact.svg">
    <img src="docs/readme/cover.svg" width="100%" alt="Hard Mute Business — Тишина в личных чатах">
  </picture>
</p>

<p align="center">
  <a href="#start"><img src="docs/readme/start-rose.svg" alt="Запуск" width="112"></a> &nbsp;
  <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/archive/refs/heads/main.zip"><img src="docs/readme/zip.svg" alt="Скачать ZIP" width="147"></a>
</p>

<p align="center"><strong>Мут собеседника в личке через Telegram Business: сообщения удаляются у обоих</strong></p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/aiogram-3.x-2CA5E0?logo=telegram&logoColor=white" alt="aiogram 3">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-View_and_Reference-lightgrey" alt="View and Reference License"></a>
</p>

## <a><img src="docs/readme/mute.svg" width="35" alt="" align="absmiddle"></a>О проекте

Мут любого собеседника в личке через **Telegram Business**: бот получает `business_message` в момент прихода сообщения и сразу удаляет его у обоих. Premium не нужен: с обновления Bot API от 8 мая 2026 бизнес-боты работают на обычных аккаунтах.

## <a><img src="docs/readme/chat.svg" width="35" alt="" align="absmiddle"></a>Команды

Пишутся прямо в чат с человеком и сразу удаляются:

| Команда | Что делает |
|---|---|
| `.mute` | замутить этот чат |
| `.unmute` | снять мут |
| `.mutes` | список замученных с кнопками размута (придёт в чат с ботом) |

Если у собеседника свой бот, который переотправляет сообщения после удаления, каждый дубль удаляется так же.

## <a><img src="docs/readme/gear.svg" width="35" alt="" align="absmiddle"></a>Настройка

1. @BotFather → /mybots → бот → Bot Settings → Secretary Mode → включить.
2. Настройки Telegram → Telegram для бизнеса → Чат-боты → добавить бота.
3. Дать боту право «Удалять сообщения».

<a id="start"></a>

## <a><img src="docs/readme/terminal.svg" width="35" alt="" align="absmiddle"></a>Запуск

```sh
pip install -r requirements.txt
cp .env.example .env   # BOT_TOKEN
python main.py
```

---

<p align="center">
  <a href="https://t.me/cunemu"><img src="docs/readme/dm-rose.svg" alt="Написать в Telegram" width="222"></a>
</p>

[Портфолио severom](https://github.com/rnsnwk-afk) · [Лицензия](LICENSE)
