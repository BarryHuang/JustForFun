"""Jarvis: Telegram <-> Claude Code bot with heartbeat and a daily summary."""

import asyncio
import datetime as dt
import json
import logging
import os
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("jarvis")

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
MODEL = os.getenv("CLAUDE_MODEL", "")  # empty = Claude Code default
HEARTBEAT_MODEL = os.getenv("HEARTBEAT_MODEL", "haiku")
TASK_TIMEOUT = int(os.getenv("TASK_TIMEOUT", "600"))
SESSION_IDLE_HOURS = float(os.getenv("SESSION_IDLE_HOURS", "6"))

APP_DIR = Path(__file__).resolve().parent.parent
DATA = Path(os.getenv("JARVIS_DATA", "/data"))
MEMORY = DATA / "memory"
WORKSPACE = DATA / "workspace"
STATE_FILE = DATA / "state.json"
TZ = ZoneInfo("Asia/Taipei")
DAILY_TIME = dt.time(14, 52, tzinfo=TZ)
TG_LIMIT = 4000

# One Claude run at a time: chat, heartbeat and summary share the same files.
claude_lock = asyncio.Lock()


def now() -> dt.datetime:
    return dt.datetime.now(TZ)


def today_log() -> Path:
    return MEMORY / f"{now():%Y-%m-%d}.md"


def load_state() -> dict:
    try:
        return json.loads(STATE_FILE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2))


def tail(path: Path, max_chars: int) -> str:
    try:
        text = path.read_text()
    except FileNotFoundError:
        return "(空)"
    return text[-max_chars:] if len(text) > max_chars else text


def system_prompt() -> str:
    identity = (APP_DIR / "IDENTITY.md").read_text()
    user = (APP_DIR / "USER.md").read_text()
    return f"""{identity}

{user}

# 記憶與檔案
你的工作目錄是 {DATA}：
- memory/MEMORY.md：長期記憶（偏好、決定、待辦）。值得記的事請自己更新這個檔案。
- memory/YYYY-MM-DD.md：每日日誌。Bot 會自動記下每段對話，你也可以補充。
- workspace/：你的工作區，產出的檔案放這裡。

現在時間：{now():%Y-%m-%d %H:%M (%a)} Asia/Taipei

## 目前的長期記憶 (memory/MEMORY.md)
{tail(MEMORY / "MEMORY.md", 8000)}

## 今天的日誌 (尾端)
{tail(today_log(), 4000)}
"""


def run_claude(prompt: str, session_id: str | None = None, model: str = "") -> tuple[str, str | None]:
    """Run `claude -p` and return (reply, session_id)."""
    cmd = [
        "claude", "-p",
        "--output-format", "json",
        "--permission-mode", "bypassPermissions",
        "--append-system-prompt", system_prompt(),
    ]
    if model:
        cmd += ["--model", model]
    if session_id:
        cmd += ["--resume", session_id]

    try:
        proc = subprocess.run(
            cmd, input=prompt, capture_output=True, text=True,
            cwd=DATA, timeout=TASK_TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        return f"⏱ 超過 {TASK_TIMEOUT // 60} 分鐘沒做完，先停下來了。", session_id

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        if session_id:
            # The session may be gone (e.g. fresh volume); start a new one.
            log.warning("resume %s failed, starting fresh: %s", session_id, proc.stderr[-500:])
            return run_claude(prompt, None, model)
        log.error("claude failed (rc=%s): %s", proc.returncode, proc.stderr[-2000:])
        return f"⚠️ Claude 執行失敗：\n{(proc.stderr or proc.stdout)[-1500:]}", None

    reply = (data.get("result") or "").strip() or "（完成，沒有文字輸出）"
    if data.get("is_error"):
        reply = f"⚠️ {reply}"
    return reply, data.get("session_id")


async def ask_claude(prompt: str, session_id: str | None = None, model: str = "") -> tuple[str, str | None]:
    async with claude_lock:
        return await asyncio.to_thread(run_claude, prompt, session_id, model)


def append_log(heading: str, body: str) -> None:
    MEMORY.mkdir(parents=True, exist_ok=True)
    path = today_log()
    if not path.exists():
        path.write_text(f"# {now():%Y-%m-%d}\n")
    with path.open("a") as f:
        f.write(f"\n### {now():%H:%M} {heading}\n{body.strip()}\n")


def chunks(text: str) -> list[str]:
    return [text[i:i + TG_LIMIT] for i in range(0, len(text), TG_LIMIT)] or [""]


async def send(app: Application, text: str) -> None:
    for part in chunks(text):
        await app.bot.send_message(chat_id=CHAT_ID, text=part)


async def authorized(update: Update) -> bool:
    chat_id = str(update.effective_chat.id)
    if not CHAT_ID:
        log.warning("TELEGRAM_CHAT_ID not set; message from chat id %s ignored", chat_id)
        await update.effective_message.reply_text(
            f"Jarvis 還沒綁定主人。你的 chat id 是 {chat_id}\n"
            "請用 flyctl secrets set TELEGRAM_CHAT_ID=... 設定後再試。"
        )
        return False
    if chat_id != CHAT_ID:
        log.warning("ignored message from unknown chat id %s", chat_id)
        return False
    return True


async def keep_typing(chat, stop: asyncio.Event) -> None:
    while not stop.is_set():
        try:
            await chat.send_action(ChatAction.TYPING)
        except Exception:  # typing indicator is best-effort
            pass
        try:
            await asyncio.wait_for(stop.wait(), timeout=4)
        except asyncio.TimeoutError:
            pass


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await authorized(update):
        return
    text = update.message.text

    stop = asyncio.Event()
    typing = asyncio.create_task(keep_typing(update.effective_chat, stop))
    try:
        # Read the session inside the lock so back-to-back messages chain correctly.
        async with claude_lock:
            state = load_state()
            session_id = state.get("chat_session")
            last = state.get("chat_last")
            if last and (now() - dt.datetime.fromisoformat(last)).total_seconds() > SESSION_IDLE_HOURS * 3600:
                session_id = None  # long idle: start fresh, memory files carry continuity
            reply, session_id = await asyncio.to_thread(run_claude, text, session_id, MODEL)
            state = load_state()
            state.update(chat_session=session_id, chat_last=now().isoformat())
            save_state(state)
            append_log("對話", f"**Barry**: {text}\n\n**Jarvis**: {reply[:1500]}")
    finally:
        stop.set()
        await typing

    for part in chunks(reply):
        await update.message.reply_text(part)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if await authorized(update):
        await update.message.reply_text(
            "我是 Jarvis 👋 直接傳訊息給我就好。\n"
            "/new 開新對話\n/summary 立刻產生今日摘要\n/status 狀態"
        )


async def cmd_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"chat id: {update.effective_chat.id}")


async def cmd_new(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await authorized(update):
        return
    state = load_state()
    state.pop("chat_session", None)
    save_state(state)
    await update.message.reply_text("🆕 開了新對話（長期記憶還在）。")


async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await authorized(update):
        return
    state = load_state()
    files = sum(1 for p in WORKSPACE.rglob("*") if p.is_file())
    await update.message.reply_text(
        f"🟢 在線\n"
        f"對話 session：{(state.get('chat_session') or '無')[:8]}\n"
        f"上次 heartbeat：{state.get('heartbeat_last', '尚未執行')}\n"
        f"workspace 檔案數：{files}\n"
        f"忙碌中：{'是' if claude_lock.locked() else '否'}"
    )


async def cmd_summary(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if await authorized(update):
        await daily_summary(context)


def changed_files(since: float) -> list[str]:
    return sorted(
        str(p.relative_to(WORKSPACE))
        for p in WORKSPACE.rglob("*")
        if p.is_file() and not p.name.startswith(".") and p.stat().st_mtime > since
    )


async def heartbeat(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Every 30 min. Calls Claude only when workspace/ changed; stays silent on HEARTBEAT_OK."""
    state = load_state()
    since = state.get("heartbeat_ts", 0.0)
    started = now()
    changed = changed_files(since)
    state.update(heartbeat_ts=started.timestamp(), heartbeat_last=f"{started:%m-%d %H:%M}")
    save_state(state)

    if not changed:
        log.info("heartbeat: nothing changed")
        return

    listing = "\n".join(f"- workspace/{f}" for f in changed[:50])
    prompt = (
        "這是 HEARTBEAT 檢查（每 30 分鐘）。自上次檢查後 workspace/ 有這些檔案新增或修改：\n"
        f"{listing}\n\n"
        "看一下內容。如果有 Barry 需要知道或處理的事，用 1-3 行告訴他，並在今天的日誌寫一句觀察。\n"
        "如果沒什麼值得打擾的，只回覆 HEARTBEAT_OK。"
    )
    reply, _ = await ask_claude(prompt, None, HEARTBEAT_MODEL)
    log.info("heartbeat: %s", reply[:200])
    if "HEARTBEAT_OK" not in reply and CHAT_ID:
        await send(context.application, f"💓 {reply}")


async def daily_summary(context: ContextTypes.DEFAULT_TYPE) -> None:
    if not CHAT_ID:
        return
    prompt = (
        f"產生今天（{now():%Y-%m-%d}）的每日摘要，給 Barry 在手機上看：\n"
        "1. 今天聊了/做了什麼（根據今天的日誌）\n"
        "2. memory/MEMORY.md 裡還沒完成的待辦\n"
        "3. 明天建議先做的一件事\n"
        "總共不超過 12 行。最後把這份摘要也附加到今天的日誌。"
    )
    reply, _ = await ask_claude(prompt, None, MODEL)
    await send(context.application, f"📋 每日摘要 {now():%m/%d}\n\n{reply}")


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.exception("unhandled error", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message and CHAT_ID:
        await update.effective_message.reply_text(f"⚠️ 出錯了：{context.error}")


async def post_init(app: Application) -> None:
    for d in (MEMORY, WORKSPACE):
        d.mkdir(parents=True, exist_ok=True)
    mem = MEMORY / "MEMORY.md"
    if not mem.exists():
        mem.write_text("# MEMORY\n\n## 偏好\n\n## 決定\n\n## 待辦\n")

    jq = app.job_queue
    jq.run_repeating(heartbeat, interval=1800, first=60, name="heartbeat")
    jq.run_daily(daily_summary, time=DAILY_TIME, name="daily_summary")

    if CHAT_ID:
        await app.bot.send_message(chat_id=CHAT_ID, text=f"🟢 Jarvis 上線了（{now():%m/%d %H:%M}）")
    else:
        log.warning("TELEGRAM_CHAT_ID not set: send the bot any message to see your chat id")


def main() -> None:
    app = ApplicationBuilder().token(TOKEN).post_init(post_init).concurrent_updates(True).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("id", cmd_id))
    app.add_handler(CommandHandler("new", cmd_new))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("summary", cmd_summary))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_error_handler(on_error)
    log.info("Jarvis starting, data dir %s", DATA)
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
