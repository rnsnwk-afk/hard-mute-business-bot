<p align="center">
  <a id="top"></a>
  <picture>
    <source media="(max-width: 576px) and (prefers-color-scheme: light)" srcset="docs/readme/compact-light.svg">
    <source media="(max-width: 576px)" srcset="docs/readme/compact.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/readme/cover-light.svg">
    <img src="docs/readme/cover.svg" alt="Hard Mute Business — Тишина в личных чатах" width="100%">
  </picture>
</p>

<p align="center">
  <a href="#start"><img src="docs/readme/start-rose.svg" alt="Запуск" width="112"></a> &nbsp;
  <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/archive/refs/heads/main.zip"><img src="docs/readme/zip.svg" alt="Скачать ZIP" width="147"></a> &nbsp;
  <a href="https://rnsnwk-afk.github.io/hard-mute-business-bot/"><img src="docs/showcase/site.svg" alt="Обзор" width="115"></a>
</p>

<p align="center"><strong>Мут собеседника в личке через Telegram Business: сообщения удаляются у обоих</strong></p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/aiogram-3.x-2CA5E0?logo=telegram&logoColor=white" alt="aiogram 3">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-View_and_Reference-lightgrey" alt="View and Reference License"></a>
</p>

<p align="center">
  <a href="#stats">Статистика</a> · <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/discussions">Обсуждения</a> · <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/releases">Релизы</a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/hard-mute-business-bot/#flow"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/demo-light.svg"><img src="docs/showcase/demo.svg" alt="Диалог → Мут → Тишина" width="100%"></picture></a>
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

<p align="center">
  <img src="docs/showcase/line.svg" alt="" width="100%">
</p>

<a id="stats"></a>

<details>
<summary><strong>Статистика проекта · языки, коммиты и календарь</strong></summary>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/stargazers"><img src="https://img.shields.io/github/stars/rnsnwk-afk/hard-mute-business-bot?style=flat&amp;label=%D0%B7%D0%B2%D1%91%D0%B7%D0%B4%D1%8B&amp;labelColor=202E3D&amp;color=ff93af" alt="Звёзды GitHub"></a>
  <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/forks"><img src="https://img.shields.io/github/forks/rnsnwk-afk/hard-mute-business-bot?style=flat&amp;label=%D1%84%D0%BE%D1%80%D0%BA%D0%B8&amp;labelColor=202E3D&amp;color=ff93af" alt="Форки GitHub"></a>
  <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/commits/main/"><img src="https://img.shields.io/github/last-commit/rnsnwk-afk/hard-mute-business-bot/main?style=flat&amp;label=%D0%BA%D0%BE%D0%BC%D0%BC%D0%B8%D1%82&amp;labelColor=202E3D&amp;color=ff93af" alt="Последнее изменение в main"></a>
  <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/tree/main"><img src="https://img.shields.io/github/repo-size/rnsnwk-afk/hard-mute-business-bot?style=flat&amp;label=%D1%80%D0%B0%D0%B7%D0%BC%D0%B5%D1%80&amp;labelColor=202E3D&amp;color=ff93af" alt="Размер репозитория"></a>
  <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/releases"><img src="https://img.shields.io/github/downloads/rnsnwk-afk/hard-mute-business-bot/total?style=flat&amp;label=%D0%B7%D0%B0%D0%B3%D1%80%D1%83%D0%B7%D0%BA%D0%B8&amp;labelColor=202E3D&amp;color=ff93af" alt="Загрузки вложений релизов"></a>
  <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/actions"><img src="https://github.com/rnsnwk-afk/hard-mute-business-bot/actions/workflows/pages/pages-build-deployment/badge.svg" alt="Публикация сайта"></a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/hard-mute-business-bot/#stats"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/chart-light.svg"><img src="docs/showcase/chart.svg" alt="6 коммитов в main. Языки проекта — Python, Shell" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/hard-mute-business-bot/#stats"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/grid-light.svg"><img src="docs/showcase/grid.svg" alt="Календарь активности. Активных дней — 2, рекорд подряд — 1" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/hard-mute-business-bot/#stats"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/events-light.svg"><img src="docs/showcase/events.svg" alt="Коммиты за последние 30 дней — 6" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/tree/main"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/terminal-light.svg"><img src="docs/showcase/terminal.svg" alt="Клонировать hard-mute-business-bot через Git" width="100%"></picture></a>
</p>

Данные на 19 декабря 2026 г. Учтены коммиты в [основной ветке](https://github.com/rnsnwk-afk/hard-mute-business-bot/commits/main/). Доли языков рассчитаны по объёму кода в GitHub Linguist.

<p align="center">
  <a href="https://rnsnwk-afk.github.io/hard-mute-business-bot/#stats">Статистика на сайте</a> · <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/activity">Активность</a> · <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/actions">Сборки</a> · <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/releases">Релизы</a>
</p>

</details>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/rnsnwk-afk/"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/chase-light.svg"><img src="docs/showcase/chase.svg" alt="Все проекты severom" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/discussions"><img src="docs/showcase/discuss.svg" alt="Обсудить" width="133"></a> &nbsp; <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/releases/tag/showcase-2026.12"><img src="docs/showcase/assets.svg" alt="Оформление" width="161"></a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/rnsnwk-afk/">Портфолио</a> · <a href="https://github.com/rnsnwk-afk/hard-mute-business-bot/releases">Релизы</a> · <a href="LICENSE">Лицензия</a> · <a href="docs/showcase/README.md">Об оформлении</a>
</p>

<p align="center">
  <a href="#top"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/footer-light.svg"><img src="docs/showcase/footer.svg" alt="Наверх" width="100%"></picture></a>
</p>
