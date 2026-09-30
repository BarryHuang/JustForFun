FROM node:22-bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive TZ=Asia/Taipei PYTHONUNBUFFERED=1
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv git curl ca-certificates tzdata ripgrep jq \
 && rm -rf /var/lib/apt/lists/*

RUN npm install -g @anthropic-ai/claude-code && npm cache clean --force

RUN python3 -m venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN chmod +x entrypoint.sh

# /data is the Fly volume: memory, workspace, Claude Code sessions (~/.claude)
ENV JARVIS_DATA=/data HOME=/data/home DISABLE_AUTOUPDATER=1
CMD ["/app/entrypoint.sh"]
