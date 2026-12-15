#!/usr/bin/env bash
# InvestMap — one-shot deployment script for Ubuntu EC2 (AWS Free Tier)
# Run on the instance:  bash deploy-ec2.sh
# With a domain (automatic HTTPS via Caddy + Let's Encrypt):
#   DOMAIN=investmap.duckdns.org bash deploy-ec2.sh
set -euo pipefail

REPO_URL="https://github.com/EN-NAQQACH/invest-map.git"
BRANCH="master"
APP_DIR="$HOME/invest-map"

echo "==> Installing Docker (if needed)"
if ! command -v docker >/dev/null 2>&1; then
  sudo apt-get update -y
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y docker.io docker-compose-v2 git openssl
  sudo systemctl enable --now docker
  sudo usermod -aG docker "$USER" || true
fi
DOCKER="docker"
docker info >/dev/null 2>&1 || DOCKER="sudo docker"

# Free Tier instances have ~1 GB RAM: add swap so image builds don't OOM
if [ ! -f /swapfile ]; then
  echo "==> Creating 2 GB swap file"
  sudo fallocate -l 2G /swapfile
  sudo chmod 600 /swapfile
  sudo mkswap /swapfile
  sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi

SCRIPT_BEFORE=$(md5sum "$APP_DIR/deploy-ec2.sh" 2>/dev/null | cut -d' ' -f1 || true)
echo "==> Fetching code (branch $BRANCH)"
if [ -d "$APP_DIR/.git" ]; then
  git -C "$APP_DIR" fetch origin "$BRANCH"
  git -C "$APP_DIR" checkout "$BRANCH"
  git -C "$APP_DIR" pull --ff-only origin "$BRANCH"
else
  git clone --branch "$BRANCH" "$REPO_URL" "$APP_DIR"
fi
cd "$APP_DIR"

# Bash reads this script incrementally: if git pull just updated it,
# restart so the new version runs from the top instead of skipping lines
SCRIPT_AFTER=$(md5sum deploy-ec2.sh | cut -d' ' -f1)
if [ -n "$SCRIPT_BEFORE" ] && [ "$SCRIPT_BEFORE" != "$SCRIPT_AFTER" ] && [ -z "${DEPLOY_REEXEC:-}" ]; then
  echo "==> Deploy script updated, restarting with the new version"
  DEPLOY_REEXEC=1 exec bash deploy-ec2.sh
fi

echo "==> Generating .env with random secrets (first run only)"
if [ ! -f .env ]; then
  cat > .env <<EOF
POSTGRES_USER=investmap
POSTGRES_PASSWORD=$(openssl rand -hex 24)
POSTGRES_DB=investmap
JWT_SECRET=$(openssl rand -hex 32)
DEMO_MODE=true
GROQ_API_KEY=
EOF
  chmod 600 .env
fi

# Domain for HTTPS: $DOMAIN wins, else reuse the one saved in .env
DOMAIN="${DOMAIN:-$(grep -E '^DOMAIN=' .env | cut -d= -f2- || true)}"
# Docker creates a directory at the bind-mount source if the file was
# missing during a previous compose up — remove it so we can write the file
[ -d Caddyfile ] && sudo rm -rf Caddyfile
if [ -n "$DOMAIN" ]; then
  grep -qE '^DOMAIN=' .env && sed -i "s|^DOMAIN=.*|DOMAIN=$DOMAIN|" .env || echo "DOMAIN=$DOMAIN" >> .env
  echo "==> Generating Caddyfile for https://$DOMAIN (Let's Encrypt)"
  cat > Caddyfile <<EOF
$DOMAIN {
    reverse_proxy frontend:80
}

:80 {
    reverse_proxy frontend:80
}
EOF
else
  echo "==> No DOMAIN set: HTTP only, by IP address"
  cat > Caddyfile <<'EOF'
:80 {
    reverse_proxy frontend:80
}
EOF
fi

# The host Nginx (default Ubuntu page) would block the frontend container
# from binding port 80 — the containerized Nginx replaces it.
if systemctl is-active --quiet nginx 2>/dev/null; then
  echo "==> Stopping host Nginx (replaced by the frontend container)"
  sudo systemctl disable --now nginx
fi

echo "==> Building and starting containers"
$DOCKER compose -f docker-compose.prod.yml up -d --build

echo "==> Waiting for the API health check"
for i in $(seq 1 30); do
  if curl -fs http://127.0.0.1/api/health >/dev/null 2>&1; then
    echo "OK: $(curl -s http://127.0.0.1/api/health)"
    break
  fi
  sleep 5
  [ "$i" = 30 ] && { echo "Health check timed out — logs:"; $DOCKER compose -f docker-compose.prod.yml logs --tail=50; exit 1; }
done

IMDS_TOKEN=$(curl -s --max-time 3 -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 60" || true)
PUBLIC_IP=$(curl -s --max-time 3 -H "X-aws-ec2-metadata-token: $IMDS_TOKEN" http://169.254.169.254/latest/meta-data/public-ipv4 || echo "<EC2-PUBLIC-IP>")
echo
[ -n "$DOMAIN" ] && echo "==> InvestMap is live:  https://$DOMAIN"
echo "==> InvestMap is live:  http://$PUBLIC_IP"
$DOCKER compose -f docker-compose.prod.yml ps
