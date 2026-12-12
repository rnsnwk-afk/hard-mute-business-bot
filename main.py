"""
Hard Mute Business - мут через Telegram Business.

Бот получает business_message в момент прихода сообщения и удаляет его
у обоих. Premium не нужен: с обновления Bot API от 8 мая 2026 бизнес-боты
работают на обычных аккаунтах.

Настройка:
  1. @BotFather → /mybots → бот → Bot Settings → Secretary Mode (бывший
     Business mode) → включить
  2. Настройки → Telegram для бизнеса → Чат-боты → добавить бота
  3. Включить право «Удалять сообщения» (can_delete_all_messages)

Команды пишутся прямо в чат с человеком и сразу удаляются:
  .mute    - замутить этот чат
  .unmute  - снять мут
  .mutes   - список замученных с кнопками размута (придёт в чат с ботом)

Команды именно явные, а не переключатель: состояние чата по переписке не
видно, и тоггл вслепую с равной вероятностью включает и выключает.

Против переотправки: если у собеседника свой бот, который шлёт сообщение
заново после удаления, каждый дубль удаляется так же. Состояние держится
в памяти, на диск пишется отдельной задачей - на пути удаления нет ни
чтения файла, ни блокировок.

Разметка: все тексты идут в parse_mode=HTML. Полный набор тегов, которые
понимает Telegram, собран в html_cheatsheet() и показывается вживую по
команде /html в чате с ботом.
"""

import asyncio
import json
import logging
import os
import time
from html import escape
from typing import Any, Dict, List, Optional

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import (
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramNetworkError,
    TelegramRetryAfter,
)
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    BotCommand,
    BusinessConnection,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LinkPreviewOptions,
    Message,
)
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
STATE_PATH = os.getenv("STATE_PATH", "mutes.json")
MUTE_TEXT = os.getenv("MUTE_TEXT", "🔇 Ты замучен - сообщения сюда больше не дойдут.")
UNMUTE_TEXT = os.getenv("UNMUTE_TEXT", "🔊 Мут снят, можешь писать.")
# по умолчанию молча: объявление остаётся в чате, когда всё остальное
# удаляется, и само по себе провоцирует переотправку
ANNOUNCE = os.getenv("ANNOUNCE", "0") == "1"

COMMAND = ".mute"
UNMUTE_COMMAND = ".unmute"
LIST_COMMAND = ".mutes"
UNMUTE_CB = "um"         # префикс callback_data кнопки размута
LIST_BUTTONS = 12        # больше в одну клавиатуру не лезет по-человечески
RIGHTS_HINT = (
    "<blockquote>Настройки → Telegram для бизнеса → Чат-боты → включи право "
    "<b>«Удалять сообщения»</b></blockquote>"
)
FLOOD_WINDOW = 20        # секунд, за которые считаем попытки переотправки
FLOOD_ALERT = 8          # после скольких предупредить владельца
BURST_WINDOW = 0.12      # схлопываем очередь дублей в один запрос
DELETE_RETRIES = 3

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("hard_mute")

# ------------------------------------------------------------------ разметка
# Всё, что Telegram разбирает в parse_mode=HTML. Любой другой тег (<p>, <br>,
# <h1>, <ul>, <font>) - это 400 can't parse entities на весь текст, а не
# молча проигнорированная разметка, поэтому чужие имена и произвольный ввод
# обязательно прогонять через escape().


def html_cheatsheet(user_id: int) -> str:
    """Живая демонстрация: каждый тег и рядом его исходник. Ссылка на
    профиль ведёт на самого читателя, иначе tg://user?id проверить нечем."""
    return (
        "<b>Разметка Telegram - всё, что работает</b>\n\n"
        "<b>жирный</b> · <code>&lt;b&gt;</code> <code>&lt;strong&gt;</code>\n"
        "<i>курсив</i> · <code>&lt;i&gt;</code> <code>&lt;em&gt;</code>\n"
        "<u>подчёркнутый</u> · <code>&lt;u&gt;</code> <code>&lt;ins&gt;</code>\n"
        "<s>зачёркнутый</s> · <code>&lt;s&gt;</code> <code>&lt;strike&gt;</code> "
        "<code>&lt;del&gt;</code>\n"
        "<tg-spoiler>спойлер</tg-spoiler> · <code>&lt;tg-spoiler&gt;</code> "
        "<code>&lt;span class=\"tg-spoiler\"&gt;</code>\n"
        "<code>моноширинный</code> · <code>&lt;code&gt;</code>\n"
        "<b><i><u><s>всё сразу</s></u></i></b> · теги вкладываются\n\n"
        "<a href=\"https://core.telegram.org/bots/api#html-style\">ссылка</a> · "
        "<code>&lt;a href=\"…\"&gt;</code>\n"
        f"<a href=\"tg://user?id={user_id}\">упоминание по id</a> · "
        "<code>&lt;a href=\"tg://user?id=…\"&gt;</code>\n\n"
        "<blockquote>цитата · &lt;blockquote&gt;</blockquote>\n"
        "<blockquote expandable>раскрывающаяся цитата · "
        "<code>&lt;blockquote expandable&gt;</code>\nСворачивается после "
        "четырёх строк, поэтому длинные списки лучше отдавать так.\n"
        "Третья строка.\nЧетвёртая строка.\nПятая - её уже не видно, "
        "пока не развернёшь.</blockquote>\n"
        "<pre>блок кода · &lt;pre&gt;</pre>\n"
        "<pre><code class=\"language-python\">print(\"подсветка\")  "
        "# &lt;pre&gt;&lt;code class=\"language-python\"&gt;</code></pre>\n"
        "<b>Кастомные эмодзи</b> - тег есть, но доступен только ботам с "
        "купленным на Fragment юзернеймом, у остальных 400:\n"
        "<pre>&lt;tg-emoji emoji-id=\"5368324170671202286\"&gt;⭐&lt;/tg-emoji&gt;</pre>"
        "Экранировать в тексте нужно три символа: "
        "<code>&amp;lt;</code> <code>&amp;gt;</code> <code>&amp;amp;</code>."
    )


dp = Dispatcher()

# всё состояние держим в памяти: диск на пути удаления - это лишние
# миллисекунды, а тут выигрывает тот, кто удалил быстрее
STATE: Dict[str, Any] = {"connections": {}, "mutes": {}}
_save_task: Optional[asyncio.Task] = None
_dirty = False
# ключ - connection_id:chat_id: один и тот же человек может писать двум
# владельцам через этого же бота, счётчики флуда у них общими быть не должны
_attempts: Dict[str, List[float]] = {}
_pending: Dict[str, List[int]] = {}
_flushers: Dict[str, asyncio.Task] = {}


# -------------------------------------------------------------------- хранение

def _read_mutes(value: Any) -> Dict[int, str]:
    """До появления имён муты лежали списком id - такой файл читаем тоже,
    имя подтянется при следующем муте этого чата."""
    if isinstance(value, dict):
        return {int(k): str(v or "") for k, v in value.items()}
    return {int(x): "" for x in value or []}


def load_state():
    global STATE
    if not os.path.exists(STATE_PATH):
        return
    try:
        with open(STATE_PATH, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        if isinstance(data, dict):
            STATE = {
                "connections": data.get("connections", {}),
                "mutes": {k: _read_mutes(v) for k, v in data.get("mutes", {}).items()},
            }
    except (OSError, ValueError, TypeError) as e:
        logger.error("состояние не читается, начинаю с нуля: %s", e)


async def _write_state():
    global _dirty
    # крутимся, пока есть несохранённые изменения: иначе правка, сделанная
    # между записью файла и завершением задачи, не дожила бы до диска
    while _dirty:
        _dirty = False
        await asyncio.sleep(0.5)  # схлопываем частые изменения в одну запись
        try:
            temp_path = STATE_PATH + ".tmp"
            with open(temp_path, "w", encoding="utf-8") as handle:
                json.dump(STATE, handle, ensure_ascii=False, indent=2)
            os.replace(temp_path, STATE_PATH)
        except OSError as e:
            logger.error("не смог сохранить состояние: %s", e)


def schedule_save():
    global _save_task, _dirty
    _dirty = True
    if _save_task and not _save_task.done():
        return
    _save_task = asyncio.create_task(_write_state())


def muted_chats(connection_id: str) -> Dict[int, str]:
    """id → отображаемое имя (может быть пустым, если имя ещё не узнали)."""
    return STATE["mutes"].get(connection_id) or {}


def set_muted(connection_id: str, chat_id: int, muted: bool, title: str = "") -> bool:
    """Явная установка состояния вместо переключения: владелец пишет
    .mute/.unmute и получает то, что написал, независимо от того, помнит
    ли он текущее состояние. Возвращает True, если состояние изменилось."""
    current = dict(muted_chats(connection_id))
    if muted == (chat_id in current):
        return False
    if muted:
        current[chat_id] = title
    else:
        current.pop(chat_id, None)
    STATE["mutes"][connection_id] = dict(sorted(current.items()))
    schedule_save()
    return True


def chat_title(message: Message) -> str:
    """Имя собеседника в том виде, в каком владелец видит его в списке чатов."""
    chat = message.chat
    name = " ".join(p for p in (chat.first_name, chat.last_name) if p) or (chat.title or "")
    if chat.username:
        return f"{name} (@{chat.username})".strip() if name else f"@{chat.username}"
    return name.strip()


def chat_label(chat_id: int, title: str) -> str:
    """Имя ссылкой на профиль плюс id, по которому можно тапнуть и скопировать.
    Имя приходит от собеседника, так что экранируем: «<b>» в никнейме иначе
    развалит разбор всего сообщения."""
    if not title:
        return f"<code>{chat_id}</code>"
    return f'<a href="tg://user?id={chat_id}">{escape(title)}</a> · <code>{chat_id}</code>'


def label_for(connection_id: str, chat_id: int) -> str:
    return chat_label(chat_id, muted_chats(connection_id).get(chat_id, ""))


def mutes_listing(connection_id: str) -> str:
    chats = muted_chats(connection_id)
    if not chats:
        return (
            "🔇 <b>Замучено: 0</b>\n"
            f"<i>Никого.</i> Напиши <code>{COMMAND}</code> в чате с человеком."
        )
    rows = "\n".join(f"• {chat_label(c, t)}" for c, t in chats.items())
    # длинный список сворачиваем, чтобы он не занимал весь экран
    quote = "<blockquote expandable>" if len(chats) > 4 else "<blockquote>"
    return f"🔇 <b>Замучено: {len(chats)}</b>\n{quote}{rows}</blockquote>"


def short_name(chat_id: int, title: str, limit: int = 28) -> str:
    """Подпись кнопки: текст, а не HTML, поэтому без escape."""
    name = title or str(chat_id)
    return name if len(name) <= limit else name[: limit - 1] + "…"


def mutes_keyboard(connection_id: str) -> Optional[InlineKeyboardMarkup]:
    """Размут прямо из списка: иначе ради него надо открывать чат с человеком
    и вспоминать команду. Кнопки только в личке с ботом, так что собеседник
    их не увидит."""
    chats = muted_chats(connection_id)
    rows = []
    for chat_id, title in list(chats.items())[:LIST_BUTTONS]:
        data = f"{UNMUTE_CB}:{connection_id}:{chat_id}"
        if len(data.encode()) > 64:  # предел callback_data
            continue
        rows.append([InlineKeyboardButton(
            text=f"🔊 {short_name(chat_id, title)}", callback_data=data
        )])
    if len(chats) > LIST_BUTTONS:
        rows.append([InlineKeyboardButton(
            text=f"… и ещё {len(chats) - LIST_BUTTONS} - размут командой в чате",
            callback_data="noop",
        )])
    return InlineKeyboardMarkup(inline_keyboard=rows) if rows else None


def owner_of(connection_id: str) -> Optional[int]:
    return (STATE["connections"].get(connection_id) or {}).get("user_id")


# ---------------------------------------------------------------- удаление

async def _delete_chunk(bot: Bot, connection_id: str, chat_id: int, chunk: List[int]) -> bool:
    """Не больше 100 id за вызов - столько принимает API."""
    for attempt in range(DELETE_RETRIES):
        try:
            await bot.delete_business_messages(
                business_connection_id=connection_id, message_ids=chunk
            )
            return True
        except TelegramRetryAfter as e:
            # переотправщик легко загоняет бота в 429 - ждём и пробуем снова
            logger.warning("flood wait %s с, попытка %s", e.retry_after, attempt + 1)
            await asyncio.sleep(e.retry_after + 0.3)
        except TelegramNetworkError as e:
            # сеть моргнула: в отличие от отказа API повтор тут имеет смысл
            logger.warning("сеть недоступна, попытка %s: %s", attempt + 1, e)
            await asyncio.sleep(0.5 * (attempt + 1))
        except TelegramForbiddenError as e:
            # подключение отозвали или бота выгнали - повторять нечего
            logger.error("нет доступа к %s: %s", chat_id, e)
            return False
        except TelegramBadRequest as e:
            # обычно: нет права can_delete_all_messages либо сообщение уже удалено
            logger.error("удаление отклонено в %s: %s", chat_id, e)
            return False
    return False


async def delete_now(bot: Bot, connection_id: str, chat_id: int, message_ids: List[int]) -> bool:
    """Удаление с повторами, пачками по 100. Лишнее не выбрасываем: на флуде
    очередь легко перерастает лимит одного вызова."""
    ok = True
    for start in range(0, len(message_ids), 100):
        if not await _delete_chunk(bot, connection_id, chat_id, message_ids[start:start + 100]):
            ok = False
    return ok


def queue_delete(bot: Bot, connection_id: str, chat_id: int, message_id: int):
    """Первую пачку шлём немедленно, окно в 120 мс держим только после неё:
    одиночное сообщение не должно платить за защиту от флуда, а дубли,
    прилетевшие следом, всё равно схлопнутся в один вызов - иначе каждый
    дубль это отдельный запрос, и Telegram начинает отвечать 429.

    Флашер крутится, пока очередь не опустеет. Иначе всё, что пришло за
    время самого запроса (а с ретраями это секунды), ждало бы следующего
    сообщения - то есть на затихающем флуде последняя пачка оставалась бы
    висеть неудалённой."""
    key = f"{connection_id}:{chat_id}"
    _pending.setdefault(key, []).append(message_id)

    task = _flushers.get(key)
    if task and not task.done():
        return

    async def flush():
        try:
            while _pending.get(key):
                ids = _pending.pop(key)
                ok = await delete_now(bot, connection_id, chat_id, ids)
                if not ok:
                    await notify_owner(
                        bot,
                        connection_id,
                        f"⚠️ Не удалось удалить {len(ids)} сообщений: "
                        f"{label_for(connection_id, chat_id)}\n"
                        f"{RIGHTS_HINT}",
                    )
                if not _pending.get(key):
                    # очередь пуста - подождём догоняющие дубли, чтобы забрать
                    # их одной пачкой, а не отдельным вызовом на каждый
                    await asyncio.sleep(BURST_WINDOW)
        except Exception:
            # упавшая задача молчит по умолчанию, а это путь удаления - нужен след
            logger.exception("флашер упал на %s", key)
        finally:
            # между пустой очередью и этой строкой нет await, так что
            # ничего нового сюда попасть не успевает
            _pending.pop(key, None)
            _flushers.pop(key, None)

    _flushers[key] = asyncio.create_task(flush())


async def wipe_command(bot: Bot, message: Message, label: str):
    """Команда владельца доходит до собеседника и только потом удаляется.
    Если удалить не вышло (обычно нет права), она останется в переписке
    навсегда - молчать об этом нельзя, иначе владелец решит, что всё чисто."""
    connection_id = message.business_connection_id or ""
    if await delete_now(bot, connection_id, message.chat.id, [message.message_id]):
        return
    await notify_owner(
        bot,
        connection_id,
        "⚠️ <b>Команда осталась в чате</b> - удалить её не вышло.\n"
        f"{label} видит <code>{escape((message.text or '').strip())}</code> "
        "в переписке, сотри вручную.\n"
        f"{RIGHTS_HINT}",
    )


def note_attempt(connection_id: str, chat_id: int) -> int:
    """Считаем частоту сообщений - по ней видно бота-переотправщика."""
    key = f"{connection_id}:{chat_id}"
    now = time.monotonic()

    # чаты, которые давно замолчали, иначе оставались бы в словаре навсегда
    if len(_attempts) > 64:
        for stale in [k for k, v in _attempts.items() if v and now - v[-1] >= FLOOD_WINDOW]:
            del _attempts[stale]

    marks = [t for t in _attempts.get(key, []) if now - t < FLOOD_WINDOW]
    marks.append(now)
    _attempts[key] = marks
    return len(marks)


def forget_attempts(connection_id: str, chat_id: int):
    _attempts.pop(f"{connection_id}:{chat_id}", None)


def drop_connection_runtime(connection_id: str):
    """Подключение выключили - снимаем всё, что ещё крутится по нему.
    Иначе флашеры продолжают ретраить удаления в подключение, которого
    больше нет: каждая попытка это вызов API, гарантированно отказной."""
    prefix = f"{connection_id}:"
    for key in [k for k in _flushers if k.startswith(prefix)]:
        task = _flushers.pop(key)
        if not task.done():
            task.cancel()
    for key in [k for k in _pending if k.startswith(prefix)]:
        del _pending[key]
    for key in [k for k in _attempts if k.startswith(prefix)]:
        del _attempts[key]


async def say(
    bot: Bot,
    chat_id: int,
    text: str,
    connection_id: Optional[str] = None,
    markup: Optional[InlineKeyboardMarkup] = None,
) -> bool:
    """Отправка, которая не роняет вызвавший её обработчик: собеседник мог
    заблокировать бота, а сеть - моргнуть, и ни то ни другое не повод
    прерывать удаление."""
    try:
        await bot.send_message(
            chat_id,
            text,
            business_connection_id=connection_id,
            reply_markup=markup,
            link_preview_options=LinkPreviewOptions(is_disabled=True),
        )
        return True
    except (TelegramBadRequest, TelegramForbiddenError, TelegramNetworkError) as e:
        logger.error("не смог написать в %s: %s", chat_id, e)
        return False


async def notify_owner(
    bot: Bot, connection_id: str, text: str, markup: Optional[InlineKeyboardMarkup] = None
) -> bool:
    """False означает, что владелец ответа не увидел. Написать вместо этого
    в бизнес-чат нельзя - там сообщение прочитает собеседник, так что
    остаётся только громкий лог: команда уже удалена, и тишина в ответ
    неотличима от поломки."""
    connection = STATE["connections"].get(connection_id) or {}
    owner_chat = connection.get("user_chat_id")
    if not owner_chat:
        logger.error(
            "некому ответить по %s: чат владельца неизвестен, пусть напишет боту /start",
            connection_id,
        )
        return False
    if await say(bot, owner_chat, text, markup=markup):
        return True
    logger.error("ответ владельцу %s не доставлен, текст: %s", owner_chat, text)
    return False


# ---------------------------------------------------------------- хендлеры

@dp.business_connection()
async def on_business_connection(event: BusinessConnection, bot: Bot):
    rights = getattr(event, "rights", None)
    can_delete = bool(getattr(rights, "can_delete_all_messages", False)) if rights else False

    STATE["connections"][event.id] = {
        "user_id": event.user.id,
        "user_chat_id": event.user_chat_id,
        "is_enabled": bool(event.is_enabled),
        "can_delete_all": can_delete,
    }
    schedule_save()
    logger.info("подключение %s, удаление всех: %s", event.id, can_delete)

    if not event.is_enabled:
        # список замученных не трогаем: подключение могут включить обратно,
        # и терять из-за этого настройки владельца незачем
        drop_connection_runtime(event.id)
        logger.info("подключение %s выключено, очереди сняты", event.id)
        await say(
            bot,
            event.user_chat_id,
            "🔌 <b>Подключение выключено</b> - мут не работает.\n"
            f"<i>Список замученных сохранён</i> ({len(muted_chats(event.id))}), "
            "включишь обратно - продолжит с того же места.",
        )
        return

    if can_delete:
        text = (
            "✅ <b>Подключено.</b>\n\n"
            f"Пиши <code>{COMMAND}</code> в чате с человеком - его сообщения будут "
            "удаляться сразу при получении.\n"
            f"<code>{COMMAND}s</code> - список замученных.\n\n"
            "<blockquote>Регистр не важен, автозамена первой буквы на "
            f"<code>{COMMAND.capitalize()}</code> тоже сработает.</blockquote>"
        )
    else:
        text = (
            "⚠️ <b>Подключено, но без права «Удалять сообщения».</b>\n\n"
            f"{RIGHTS_HINT}"
            "Без него бот удаляет только свои сообщения - мут работать не будет."
        )
    await say(bot, event.user_chat_id, text)


@dp.business_message()
async def on_business_message(message: Message, bot: Bot):
    connection_id = message.business_connection_id
    if not connection_id:
        return

    chat_id = message.chat.id
    owner_id = owner_of(connection_id)
    is_owner = bool(message.from_user and owner_id and message.from_user.id == owner_id)

    # --- чужое сообщение: удаляем первым делом, разговоры потом
    if not is_owner:
        if chat_id not in muted_chats(connection_id):
            return
        queue_delete(bot, connection_id, chat_id, message.message_id)
        count = note_attempt(connection_id, chat_id)

        if count == FLOOD_ALERT:
            await notify_owner(
                bot,
                connection_id,
                f"🛡 <b>{count} сообщений за {FLOOD_WINDOW} с</b>: "
                f"{label_for(connection_id, chat_id)}\n"
                "Похоже на бота-переотправщика. Дубли удаляются, но если это не "
                "прекратится, надёжнее заблокировать.\n"
                "<blockquote>Обычная блокировка не даёт отправить вообще - "
                "удалять будет нечего.</blockquote>",
            )
        return

    # --- команды владельца
    # lower(): мобильная клавиатура автокапитализирует первую букву после
    # точки, и «.Mute» иначе не сработал бы - да ещё и остался в переписке
    text = (message.text or "").strip().lower()
    if text not in (COMMAND, UNMUTE_COMMAND, LIST_COMMAND):
        return

    title = chat_title(message)
    label = chat_label(chat_id, title)

    if text == LIST_COMMAND:
        await wipe_command(bot, message, label)
        await notify_owner(
            bot, connection_id, mutes_listing(connection_id), mutes_keyboard(connection_id)
        )
        return

    want_muted = text == COMMAND
    changed = set_muted(connection_id, chat_id, want_muted, title)
    if want_muted:
        forget_attempts(connection_id, chat_id)
    await wipe_command(bot, message, label)

    # объявляем только на самом переходе: повтор .mute по уже замученному
    # чату не должен слать человеку «ты замучен» второй раз
    if ANNOUNCE and changed:
        await say(
            bot,
            chat_id,
            MUTE_TEXT if want_muted else UNMUTE_TEXT,
            connection_id=connection_id,
        )

    if changed:
        head = "🔇 Замутил" if want_muted else "🔊 Размутил"
    else:
        head = "🔇 <i>Уже замучен</i>" if want_muted else "🔊 <i>И так не замучен</i>"
    await notify_owner(bot, connection_id, f"{head}: {label}")


@dp.edited_business_message()
async def on_edited(message: Message, bot: Bot):
    """Правка старого сообщения - тоже способ достучаться."""
    connection_id = message.business_connection_id
    if not connection_id:
        return
    owner_id = owner_of(connection_id)
    if message.from_user and owner_id and message.from_user.id == owner_id:
        return
    if message.chat.id not in muted_chats(connection_id):
        return
    queue_delete(bot, connection_id, message.chat.id, message.message_id)


@dp.callback_query(F.data.startswith(f"{UNMUTE_CB}:"))
async def on_unmute_click(query: CallbackQuery, bot: Bot):
    """Кнопка под списком: размут без захода в чат с человеком."""
    try:
        _, connection_id, raw = (query.data or "").split(":", 2)
        chat_id = int(raw)
    except ValueError:
        await query.answer("Кнопка испортилась, запроси список заново")
        return

    if not query.from_user or owner_of(connection_id) != query.from_user.id:
        # чужие кнопки: callback_data легко подделать своим клиентом
        await query.answer("Это не твоё подключение", show_alert=True)
        return

    title = muted_chats(connection_id).get(chat_id, "")
    if set_muted(connection_id, chat_id, False):
        forget_attempts(connection_id, chat_id)
        if ANNOUNCE:
            await say(bot, chat_id, UNMUTE_TEXT, connection_id=connection_id)
        await query.answer(f"🔊 Размучен: {short_name(chat_id, title)}")
    else:
        await query.answer("Уже размучен")

    if isinstance(query.message, Message):
        try:
            await query.message.edit_text(
                mutes_listing(connection_id), reply_markup=mutes_keyboard(connection_id)
            )
        except TelegramBadRequest as e:
            # сообщение старше 48 часов либо текст не изменился - не беда,
            # состояние уже поменяли, а ответ ушёл всплывашкой
            logger.info("список не перерисован: %s", e)


@dp.callback_query(F.data == "noop")
async def on_noop_click(query: CallbackQuery):
    await query.answer(f"Открой чат и напиши {UNMUTE_COMMAND}")


def bind_owner_chat(user_id: int, chat_id: int):
    """Личка с ботом - единственный канал для ответов владельцу. Если
    user_chat_id почему-то не сохранился при подключении, чинимся здесь."""
    for connection in STATE["connections"].values():
        if connection.get("user_id") == user_id and connection.get("user_chat_id") != chat_id:
            connection["user_chat_id"] = chat_id
            schedule_save()


def owner_connections(user_id: int) -> List[str]:
    return [
        cid for cid, c in STATE["connections"].items() if c.get("user_id") == user_id
    ]


COMMANDS_HELP = (
    f"<code>{COMMAND}</code> - замутить этот чат\n"
    f"<code>{UNMUTE_COMMAND}</code> - снять мут\n"
    f"<code>{LIST_COMMAND}</code> - список замученных, с кнопками размута\n"
    "<blockquote>Пишутся прямо в чате с человеком и сразу удаляются. "
    "Регистр не важен. Команды больше не переключают состояние: "
    f"<code>{COMMAND}</code> всегда мутит, <code>{UNMUTE_COMMAND}</code> "
    "всегда снимает.</blockquote>\n"
    "/status - что подключено и кто замучен\n"
    "/help - эта справка\n"
    "/html - шпаргалка по разметке"
)


@dp.message(CommandStart())
async def on_start(message: Message):
    if message.from_user:
        bind_owner_chat(message.from_user.id, message.chat.id)
    await message.answer(
        "<b>Hard Mute</b> - мут через Telegram Business. "
        "<i>Premium не нужен.</i>\n\n"
        "1. @BotFather → /mybots → этот бот → Bot Settings → <b>Secretary Mode</b>\n"
        "2. Настройки → Telegram для бизнеса → Чат-боты → добавить бота\n"
        "3. Включить право <b>«Удалять сообщения»</b>\n"
        f"4. Писать <code>{COMMAND}</code> в чате с тем, кого нужно замутить\n\n"
        f"{COMMANDS_HELP}"
    )


@dp.message(Command("help"))
async def on_help(message: Message):
    if message.from_user:
        bind_owner_chat(message.from_user.id, message.chat.id)
    await message.answer(f"<b>Команды</b>\n{COMMANDS_HELP}")


@dp.message(Command("status"))
async def on_status(message: Message):
    """Состояние, которое иначе видно только по тому, работает мут или нет."""
    if not message.from_user:
        return
    bind_owner_chat(message.from_user.id, message.chat.id)
    connections = owner_connections(message.from_user.id)
    if not connections:
        await message.answer(
            "🔌 <b>Бот не подключён.</b>\n"
            "Настройки → Telegram для бизнеса → Чат-боты → добавь его. "
            "Пошагово - /start"
        )
        return

    for connection_id in connections:
        connection = STATE["connections"][connection_id]
        enabled = connection.get("is_enabled")
        can_delete = connection.get("can_delete_all")
        head = (
            f"{'✅' if enabled else '🔌'} Подключение: "
            f"<b>{'включено' if enabled else 'выключено'}</b>\n"
            f"{'✅' if can_delete else '⚠️'} Право «Удалять сообщения»: "
            f"<b>{'есть' if can_delete else 'нет'}</b>\n"
            f"{'🔔' if ANNOUNCE else '🤫'} Объявлять мут собеседнику: "
            f"<b>{'да' if ANNOUNCE else 'нет'}</b>\n\n"
        )
        if not can_delete:
            head += RIGHTS_HINT
        await message.answer(
            head + mutes_listing(connection_id),
            reply_markup=mutes_keyboard(connection_id),
        )


@dp.message(Command("html"))
async def on_html(message: Message):
    await message.answer(
        html_cheatsheet(message.from_user.id if message.from_user else message.chat.id),
        link_preview_options=LinkPreviewOptions(is_disabled=True),
    )


async def main():
    if not BOT_TOKEN:
        raise SystemExit("BOT_TOKEN не задан - заполни .env")

    load_state()
    bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    me = await bot.get_me()
    logger.info("запуск @%s, подключений в памяти: %s", me.username, len(STATE["connections"]))
    try:
        # меню команд в клиенте: иначе о /status и /help можно узнать
        # только из текста приветствия
        await bot.set_my_commands([
            BotCommand(command="start", description="Как подключить"),
            BotCommand(command="status", description="Что подключено и кто замучен"),
            BotCommand(command="help", description="Команды"),
            BotCommand(command="html", description="Шпаргалка по разметке"),
        ])
    except (TelegramBadRequest, TelegramNetworkError) as e:
        logger.warning("меню команд не обновилось: %s", e)
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        # на выходе успеваем дописать состояние и закрыть сессию,
        # иначе последний мут может не дожить до диска
        if _save_task and not _save_task.done():
            await asyncio.shield(_save_task)
        await bot.session.close()
        logger.info("остановлен")


if __name__ == "__main__":
    asyncio.run(main())
