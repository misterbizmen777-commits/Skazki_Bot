#!/usr/bin/env bash
# Установка и обновление сказочного бота на сервере (Ubuntu).
# Использование: bash setup.sh <адрес git-репозитория>
set -euo pipefail

REPO="${1:?Укажите адрес репозитория}"
DIR=/opt/skazki

if ! command -v docker >/dev/null; then
  echo ">> Ставлю Docker..."
  curl -fsSL https://get.docker.com | sh
fi
command -v git >/dev/null || (apt-get update && apt-get install -y git)

if [ -d "$DIR/.git" ]; then
  echo ">> Обновляю код..."
  git -C "$DIR" pull
else
  git clone "$REPO" "$DIR"
fi
cd "$DIR"
mkdir -p data

if [ ! -f .env ]; then
  echo ">> Вставьте ключи (они сохранятся только на этом сервере)."
  read -rp "BOT_TOKEN (от @BotFather): " BOT_TOKEN
  read -rp "ANTHROPIC_API_KEY (Claude): " ANTHROPIC_API_KEY
  read -rp "GEMINI_API_KEY (Google): " GEMINI_API_KEY
  read -rp "Ваш Telegram ID (от @userinfobot), можно пропустить: " ADMIN_IDS
  read -rp "Ваш ник для поддержки, например @maksim: " SUPPORT_CONTACT
  cat > .env <<EOF
BOT_TOKEN=$BOT_TOKEN
ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY
GEMINI_API_KEY=$GEMINI_API_KEY
ADMIN_IDS=$ADMIN_IDS
SUPPORT_CONTACT=$SUPPORT_CONTACT
EOF
  chmod 600 .env
fi

echo ">> Собираю и запускаю бота..."
docker build -t skazki-bot .
docker rm -f skazki-bot >/dev/null 2>&1 || true
docker run -d --name skazki-bot --restart always --env-file .env -v "$DIR/data:/data" skazki-bot
sleep 5
docker logs --tail 20 skazki-bot
echo ">> Готово! Откройте бота в Telegram и нажмите Start."
