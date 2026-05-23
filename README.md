# extrae-titulares

Script para **extraer titulares desde un feed RSS** y **enviarlos por Telegram**.

## Configuración

Variables de entorno soportadas:

- `RSS_URL`
- `SOURCE_LABEL` (opcional, por defecto: `fuente`)
- `MAX_HEADLINES` (opcional, por defecto: `10`)
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

## Uso

```bash
python3 main.py \
  --rss-url "https://feeds.bbci.co.uk/news/world/rss.xml" \
  --source-label "BBC Mundo" \
  --max-headlines 5 \
  --telegram-bot-token "$TELEGRAM_BOT_TOKEN" \
  --telegram-chat-id "$TELEGRAM_CHAT_ID"
```

También puedes usar variables de entorno:

```bash
export RSS_URL="https://feeds.bbci.co.uk/news/world/rss.xml"
export SOURCE_LABEL="BBC Mundo"
export MAX_HEADLINES=5
export TELEGRAM_BOT_TOKEN="123456:ABC..."
export TELEGRAM_CHAT_ID="123456789"
python3 main.py
```
