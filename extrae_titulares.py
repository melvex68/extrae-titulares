#!/usr/bin/env python3
"""Extrae titulares de elmundo.es desde su feed RSS y los imprime en consola."""

from __future__ import annotations

import argparse
import html
import sys
import xml.etree.ElementTree as ET
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

RSS_URL = "https://e00-elmundo.uecdn.es/elmundo/rss/portada.xml"


def obtener_titulares(url: str, limite: int = 10) -> list[tuple[str, str]]:
    """Conecta al RSS y devuelve una lista de (título, enlace)."""
    req = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; TitularesElMundoBot/1.1)",
            "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
        },
    )

    with urlopen(req, timeout=15) as resp:
        contenido = resp.read()

    raiz = ET.fromstring(contenido)
    items = raiz.findall("./channel/item")

    titulares: list[tuple[str, str]] = []
    for item in items:
        titulo = html.unescape((item.findtext("title") or "").strip())
        enlace = (item.findtext("link") or "").strip()

        if titulo and enlace:
            titulares.append((titulo, enlace))
        if len(titulares) >= limite:
            break

    return titulares


def construir_parser() -> argparse.ArgumentParser:
    """Crea y configura el parser de argumentos CLI."""
    parser = argparse.ArgumentParser(
        description="Extrae titulares del feed RSS principal de elmundo.es."
    )
    parser.add_argument(
        "-n",
        "--limite",
        type=int,
        default=10,
        help="Número máximo de titulares a mostrar (por defecto: 10).",
    )
    parser.add_argument(
        "--url",
        default=RSS_URL,
        help="URL del feed RSS a consultar.",
    )
    return parser


def main() -> int:
    """Punto de entrada principal."""
    parser = construir_parser()
    args = parser.parse_args()

    if args.limite <= 0:
        print("ERROR: --limite debe ser mayor que 0.", file=sys.stderr)
        return 2

    print("-> Iniciando extracción de titulares de El Mundo...")

    try:
        titulares = obtener_titulares(args.url, limite=args.limite)
    except HTTPError as exc:
        print(f"ERROR: el servidor respondió con HTTP {exc.code}: {exc.reason}", file=sys.stderr)
        return 1
    except URLError as exc:
        print(f"ERROR: fallo de red al consultar el RSS: {exc.reason}", file=sys.stderr)
        return 1
    except ET.ParseError as exc:
        print(f"ERROR: el contenido RSS no es XML válido: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"ERROR: no se pudo obtener titulares: {exc}", file=sys.stderr)
        return 1

    if not titulares:
        print("ADVERTENCIA: no se encontraron titulares en el feed RSS.", file=sys.stderr)
        return 1

    print("\n=========================================================")
    print("📰 TITULARES DE EL MUNDO (Feed RSS)")
    print("=========================================================")

    for i, (titulo, enlace) in enumerate(titulares, start=1):
        print(f"\n{i:02d}. {titulo}")
        print(f"    🔗 {enlace}")

    print("\n===================================================")
    print(f"✅ Éxito: se procesaron {len(titulares)} titulares.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
