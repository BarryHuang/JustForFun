#!/bin/sh
# The volume mounts as root; fix ownership, then drop to the unprivileged
# `node` user (Claude Code refuses bypassPermissions as root).
set -e
mkdir -p /data/home /data/memory /data/workspace
chown -R 1000:1000 /data
exec setpriv --reuid=1000 --regid=1000 --init-groups python3 /app/bot/main.py
