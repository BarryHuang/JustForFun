# Jarvis

住在 Fly.io 上的個人助理。用 Telegram 跟它對話，大腦是 Claude Code。

- 💬 **對話**：傳訊息給 bot，它會用 Claude Code 回覆，可以讀寫檔案、跑指令。連續對話會接續同一個 session，閒置 6 小時後自動開新 session。
- 🧠 **記憶**：`memory/MEMORY.md` 放長期記憶，`memory/YYYY-MM-DD.md` 是每日日誌，每段對話都會自動寫進去。
- 💓 **Heartbeat**：每 30 分鐘檢查 `workspace/`。沒有變化就不呼叫 Claude；有變化才用 haiku 看一下，沒事不打擾你。
- 📋 **每日摘要**：每天 14:52（台北時間）推送。

## 指令

| 指令 | 作用 |
|---|---|
| `/new` | 開新對話（長期記憶保留） |
| `/summary` | 立刻產生今日摘要 |
| `/status` | 看狀態 |
| `/id` | 顯示 chat id |

## 第一次部署（只需要做一次，要用電腦）

**1. 建 Telegram bot**

在 Telegram 找 @BotFather，傳 `/newbot`，拿到 `TELEGRAM_TOKEN`。

**2. 建 Fly app 和 volume**

```bash
cd jarvis
fly launch --no-deploy --copy-config --name barry-jarvis
fly volumes create jarvis_data --region nrt --size 1
```

**3. 設定 secrets**

Claude 的認證二選一：

```bash
# A. 用 Claude 訂閱（Pro/Max）：先在自己電腦上執行 `claude setup-token` 拿 token
fly secrets set CLAUDE_CODE_OAUTH_TOKEN=xxx TELEGRAM_TOKEN=xxx

# B. 用 API key 按量計費
fly secrets set ANTHROPIC_API_KEY=sk-ant-xxx TELEGRAM_TOKEN=xxx
```

**4. 部署並綁定自己**

```bash
fly deploy
```

部署好後傳任何訊息給 bot，它會回你的 chat id。在綁定之前，它不會幫任何人做事。拿到 chat id 後執行：

```bash
fly secrets set TELEGRAM_CHAT_ID=123456789
```

設定 secret 會自動重啟。重啟後你會收到「🟢 Jarvis 上線了」。

**5. 之後改 code 自動部署（可選）**

```bash
fly tokens create deploy -a barry-jarvis
```

把輸出的 token 存成 GitHub repo secret `FLY_API_TOKEN`。之後只要 push 到 `main`，並且有動到 `jarvis/`，就會自動部署。在手機上改 code 也可以。

## 可調整的環境變數

| 變數 | 預設 | 說明 |
|---|---|---|
| `CLAUDE_MODEL` | Claude Code 預設 | 對話和摘要用的模型，例如 `sonnet`、`opus` |
| `HEARTBEAT_MODEL` | `haiku` | heartbeat 用的模型 |
| `TASK_TIMEOUT` | `600` | 單一任務的秒數上限 |
| `SESSION_IDLE_HOURS` | `6` | 閒置多久後開新 session |

## 常用維運

```bash
fly logs                 # 看 log
fly ssh console          # 進 VM，資料在 /data
fly machine restart      # 重啟
```
