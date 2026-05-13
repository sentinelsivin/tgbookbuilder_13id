from pathlib import Path


def read_text(path: str) -> str | None:
    p = Path(path)
    if p.exists():
        return p.read_text(encoding="utf-8").strip()
    return None


def write_secret_if_missing(path: str, value: str) -> None:
    p = Path(path)
    if not p.exists():
        p.write_text(value.strip(), encoding="utf-8")


def get_credentials() -> tuple[int, str]:
    api_id = read_text("api_id.txt") or input("api_id: ").strip()
    api_hash = read_text("api_hash.txt") or input("api_hash: ").strip()
    if not api_id.isdigit():
        raise SystemExit("api_id должен быть числом")
    write_secret_if_missing("api_id.txt", api_id)
    write_secret_if_missing("api_hash.txt", api_hash)
    return int(api_id), api_hash
