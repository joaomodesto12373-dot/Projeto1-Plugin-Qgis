from __future__ import annotations

import json
import re
from pathlib import Path

import requests


LOGIN_URL = "https://bdgex.eb.mil.br/mediador/?modulo=Login&acao=VisitanteExterno"
DOWNLOAD_URL = (
    "https://bdgex.eb.mil.br/mediador/index.php"
    "?modulo=download&acao=baixar&identificador={uuid}"
)


def sanitize_filename(value: str) -> str:
    sanitized = re.sub(r'[<>:"/\\|?*]+', "_", value).strip()
    return sanitized or "resposta_bdgex"


def detect_extension(response: requests.Response) -> str:
    content_type = (response.headers.get("Content-Type") or "").lower()

    if "json" in content_type:
        return ".json"
    if "html" in content_type:
        return ".html"

    text = response.text.lstrip()
    if text.startswith("{") or text.startswith("["):
        return ".json"
    if "<html" in text.lower() or "<script" in text.lower():
        return ".html"
    return ".txt"


def save_response(uuid: str) -> Path:
    session = requests.Session()
    session.get(LOGIN_URL, timeout=60)
    session.post(LOGIN_URL, timeout=60)

    response = session.get(DOWNLOAD_URL.format(uuid=uuid), timeout=120)
    response.raise_for_status()

    extension = detect_extension(response)
    output_path = Path(f"{sanitize_filename(uuid)}{extension}")

    if extension == ".json":
        try:
            payload = response.json()
            output_path.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except ValueError:
            output_path.write_text(response.text, encoding="utf-8")
    else:
        output_path.write_text(response.text, encoding="utf-8")

    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('Content-Type', '')}")
    print(f"Arquivo salvo em: {output_path.resolve()}")
    return output_path


def main() -> int:
    uuid = input("Digite o UUID do produto BDGEx: ").strip()
    if not uuid:
        print("Nenhum UUID informado.")
        return 1

    try:
        save_response(uuid)
    except Exception as exc:  # pylint: disable=broad-except
        print(f"Erro ao consultar a API: {exc}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
