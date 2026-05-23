#!/usr/bin/env python3
"""Extrae titulares desde un RSS y los envía por Telegram."""

from __future__ import annotations

import argparse
import os
import sys
import textwrap
from typing import List
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

TELEGRAM_API_BASE = "https://api.telegram.org"
DEFAULT_MAX_HEADLINES = 10


def fetch_headlines_from_rss(rss_url: str, max_headlines: int = DEFAULT_MAX_HEADLINES) -> List[str]:
    """Obtiene una lista de titulares a partir de una URL RSS."""
    req = Request(rss_url, headers={"User-Agent": "extrae-titulares/1.0"})
    with urlopen(req, timeout=20) as response:
        payload = response.read()

    root = ET.fromstring(payload)

    items = root.findall("./channel/item")
    if not items:
        # Compatibilidad básica con feeds Atom.
        atom_ns = {"atom": "http://www.w3.org/2005/Atom"}
        items = root.findall("./atom:entry", atom_ns)

    headlines: List[str] = []
    for item in items[:max_headlines]:
        title = item.findtext("title")
        if not title:
            # Atom title con namespace.
            title = item.findtext("{http://www.w3.org/2005/Atom}title")
        if title:
            headlines.append(" ".join(title.split()))

    return headlines


def build_message(headlines: List[str], source_label: str) -> str:
    if not headlines:
        return f"🗞️ No se encontraron titulares para {source_label}."

    lines = [f"🗞️ Titulares ({source_label}):"]
    for idx, headline in enumerate(headlines, 1):
        lines.append(f"{idx}. {headline}")
    return "\n".join(lines)


def send_telegram_message(bot_token: str, chat_id: str, text: str) -> None:
    endpoint = f"{TELEGRAM_API_BASE}/bot{bot_token}/sendMessage"
    data = urlencode({"chat_id": chat_id, "text": text}).encode("utf-8")
    req = Request(endpoint, data=data, method="POST")

    with urlopen(req, timeout=20) as response:
        resp_body = response.read().decode("utf-8", errors="replace")

    if '"ok":true' not in resp_body:
        raise RuntimeError(f"Respuesta inesperada de Telegram: {resp_body}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extrae titulares de un RSS y los envía por Telegram."
    )
    parser.add_argument("--rss-url", default=os.getenv("RSS_URL"), help="URL del feed RSS")
    parser.add_argument(
        "--source-label",
        default=os.getenv("SOURCE_LABEL", "fuente"),
        help="Etiqueta visible en el mensaje",
    )
    parser.add_argument(
        "--max-headlines",
        type=int,
        default=int(os.getenv("MAX_HEADLINES", DEFAULT_MAX_HEADLINES)),
        help="Cantidad máxima de titulares",
    )
    parser.add_argument(
        "--telegram-bot-token",
        default=os.getenv("TELEGRAM_BOT_TOKEN"),
        help="Token del bot de Telegram",
    )
    parser.add_argument(
        "--telegram-chat-id",
        default=os.getenv("TELEGRAM_CHAT_ID"),
        help="Chat ID de destino",
    )
    return parser.parse_args()


def validate_args(args: argparse.Namespace) -> List[str]:
    errors = []
    if not args.rss_url:
        errors.append("Falta --rss-url (o RSS_URL)")
    if not args.telegram_bot_token:
        errors.append("Falta --telegram-bot-token (o TELEGRAM_BOT_TOKEN)")
    if not args.telegram_chat_id:
        errors.append("Falta --telegram-chat-id (o TELEGRAM_CHAT_ID)")
    if args.max_headlines <= 0:
        errors.append("--max-headlines debe ser mayor que 0")
    return errors


def main() -> int:
    args = parse_args()
    validation_errors = validate_args(args)
    if validation_errors:
        print("\n".join(validation_errors), file=sys.stderr)
        return 2

    try:
        headlines = fetch_headlines_from_rss(args.rss_url, args.max_headlines)
        message = build_message(headlines, args.source_label)
        # Telegram permite hasta 4096 caracteres por mensaje.
        if len(message) > 4096:
            message = textwrap.shorten(message, width=4080, placeholder="... [truncado]")
        send_telegram_message(args.telegram_bot_token, args.telegram_chat_id, message)
    except Exception as exc:  # noqa: BLE001 - mensaje claro de error al CLI.
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("Titulares enviados por Telegram correctamente.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
