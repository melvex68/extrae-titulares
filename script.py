import subprocess


def send_report_via_telegram(report_content: str) -> str:
    """
    Ejecuta el envío del reporte de noticias a Telegram usando la CLI de Hermes.
    """
    subject = "News Report"

    telegram_message = f"🇻🇪📰 **{subject}**\n\n{report_content}"

    # Escapar caracteres especiales para el shell
    escaped_content = telegram_message.replace('\\', '\\\\').replace('"', '\\"').replace(';', "\\;")

    # Comando de envío
    message_command = f"hermes send --to telegram \"{escaped_content}\""

    print(f"[INFO] ℹ️ Ejecutando comando de envío de Telegram: {message_command}")

    try:
        result = subprocess.run(
            message_command,
            shell=True,
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
        print("[SUCCESS] ✅ El reporte fue enviado exitosamente a Telegram.")
        if result.stdout:
            print(f"[DEBUG OUTPUT] stdout: {result.stdout}")
        return "Telegram Status: OK (Mensaje enviado exitosamente)."
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] ❌ Fallo al ejecutar la acción de Telegram. Código de salida: {e.returncode}")
        print(f"[DEBUG OUTPUT] stdout: {e.stdout}")
        print(f"[DEBUG ERROR] stderr: {e.stderr}")
        return f"Telegram Status: FALLIDO (Error de ejecución: {e.returncode})."
    except subprocess.TimeoutExpired:
        print("[ERROR] ❌ Fallo al ejecutar la acción de Telegram. Timeout excedido.")
        return "Telegram Status: FALLIDO (Timeout)."
    except Exception as e:
        print(f"[ERROR] ❌ Fallo desconocido al ejecutar Telegram: {type(e).__name__} - {e}")
        return f"Telegram Status: FALLIDO (Error desconocido: {type(e).__name__})."


def build_headlines_report(headlines: list[str]) -> str:
    """Construye el cuerpo del reporte de titulares."""
    if not headlines:
        return "No se encontraron titulares para enviar."
    return "\n".join(f"{idx}. {headline}" for idx, headline in enumerate(headlines, start=1))


def main() -> None:
    """Ejemplo simple de integración de envío de titulares por Telegram."""
    headlines = [
        "Titular de ejemplo 1",
        "Titular de ejemplo 2",
        "Titular de ejemplo 3",
    ]

    report_content = build_headlines_report(headlines)
    status = send_report_via_telegram(report_content)
    print(status)


if __name__ == "__main__":
    main()
