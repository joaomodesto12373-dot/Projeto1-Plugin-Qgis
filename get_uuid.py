from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from owslib.csw import CatalogueServiceWeb


CSW_URL = "https://bdgex.eb.mil.br/csw"


@dataclass
class BdgexRecord:
    uuid: str
    title: str
    references: list[str]


def _normalize_scale(value: str) -> str:
    return re.sub(r"\D", "", value or "")


def _matches_scale(title: str, scale: str | None) -> bool:
    if not scale:
        return True
    normalized_scale = _normalize_scale(scale)
    scale_candidates = re.findall(r"\d[\d\.]*", title or "")
    return any(_normalize_scale(candidate) == normalized_scale for candidate in scale_candidates)


def _record_references(record) -> list[str]:
    references = []
    for item in getattr(record, "references", []) or []:
        if isinstance(item, dict):
            url = item.get("url") or item.get("href")
            if url:
                references.append(url)
    return references


def _search_records(max_records: int = 200) -> list[BdgexRecord]:
    client = CatalogueServiceWeb(CSW_URL, timeout=60)

    start_position = 0
    page_size = min(max_records, 50)
    results: dict[str, BdgexRecord] = {}

    while len(results) < max_records:
        client.getrecords2(
            esn="full",
            maxrecords=page_size,
            startposition=start_position,
        )

        if not client.records:
            break

        for uuid, record in client.records.items():
            results[uuid] = BdgexRecord(
                uuid=uuid,
                title=getattr(record, "title", "") or "",
                references=_record_references(record),
            )
            if len(results) >= max_records:
                break

        next_record = getattr(client, "results", {}).get("nextrecord", 0)
        if not next_record or next_record <= start_position:
            break
        start_position = next_record

    return list(results.values())


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lista UUIDs do BDGEx."
    )
    parser.add_argument(
        "--max-records",
        type=int,
        default=200,
        help="Quantidade maxima de registros a consultar.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Imprime a saida em JSON.",
    )
    parser.add_argument(
        "--output",
        default="bdgex_uuids.json",
        help="Arquivo JSON de saida.",
    )
    parser.add_argument(
        "--scale",
        default=None,
        help="Filtra os resultados pela escala da carta. Ex.: 250000",
    )
    args = parser.parse_args()

    records = _search_records(max_records=args.max_records)
    records = [record for record in records if _matches_scale(record.title, args.scale)]
    output_path = Path(args.output)
    payload = [asdict(record) for record in records]

    output_path.write_text(
        json.dumps(payload, ensure_ascii=True, indent=2),
        encoding="utf-8",
    )

    if args.json:
        print(json.dumps(payload, ensure_ascii=True, indent=2))
        return 0

    print(f"JSON salvo em: {output_path.resolve()}\n")
    print(f"Encontrados {len(records)} registros do BDGEx.\n")
    for record in records:
        print(record.uuid)
        if record.title:
            print(f"  titulo: {record.title}")
        if record.references:
            print(f"  referencias: {len(record.references)}")
        print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
