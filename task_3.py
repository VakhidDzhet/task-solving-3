from __future__ import annotations
from pathlib import Path
import random
import string
import sys

PATHS_TXT = Path("paths.txt")
FILES_PER_DIR_AT_LEAST = 3
LINES_PER_FILE = 5
MIN_LINE_LEN = 10
MAX_LINE_LEN = 20

def parse_paths_file(path_file: Path) -> list[tuple[int, str]]:
    if not path_file.exists():
        raise FileNotFoundError(f"Не найден файл с описанием структуры: {path_file}")

    nodes: list[tuple[int, str]] = []
    for lineno, raw in enumerate(path_file.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
        if not raw.strip():
            continue
        s = raw.expandtabs(2)  # табы -> 2 пробела
        leading = len(s) - len(s.lstrip(" "))
        if leading % 2 != 0:
            print(f"[warn] Строка {lineno}: нечётное количество пробелов в начале ({leading}). "
                  f"Округляю вниз до уровня {leading // 2}.")
        level = leading // 2
        name = s.strip()
        if "/" in name or "\\" in name:
            raise ValueError(f"Строка {lineno}: имя директории не должно содержать '/' или '\\': {name!r}")
        if not name:
            continue
        nodes.append((level, name))
    if not nodes:
        raise ValueError("В файле нет ни одной валидной строки с именем директории.")
    return nodes

def build_directories(nodes: list[tuple[int, str]], base_dir: Path | None = None) -> list[Path]:
    created: list[Path] = []
    stack: list[Path] = []

    for level, name in nodes:
        if level == 0:
            cur = (base_dir / name) if base_dir else Path(name)
        else:
            if level - 1 >= len(stack):
                raise ValueError(f"Нарушен порядок уровней: встретился уровень {level}, "
                                 f"но родительского уровня {level-1} ещё нет.")
            cur = stack[level - 1] / name

        cur.mkdir(parents=True, exist_ok=True)
        if level < len(stack):
            stack[level] = cur
            stack[:] = stack[: level + 1]
        else:
            stack.append(cur)
        created.append(cur)

    return created

def random_line(rng: random.Random, min_len: int, max_len: int) -> str:
    L = rng.randint(min_len, max_len)
    return "".join(rng.choices(string.ascii_letters, k=L))

def ensure_minimum_files_in_dir(d: Path, at_least: int, lines_per_file: int,
                                min_len: int, max_len: int, seed: int | None = None) -> int:
    rng = random.Random(seed)
    existing = [p for p in d.iterdir() if p.is_file()]
    to_create = max(0, at_least - len(existing))
    created = 0

    i = 1
    while created < to_create:
        candidate = d / f"file_{i}.txt"
        i += 1
        if candidate.exists():
            continue
        lines = [random_line(rng, min_len, max_len) for _ in range(lines_per_file)]
        candidate.write_text("\n".join(lines) + "\n", encoding="utf-8")
        created += 1
    return created

def main():
    paths_txt = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else PATHS_TXT
    base_dir = Path(sys.argv[2]).expanduser() if len(sys.argv) > 2 else None

    nodes = parse_paths_file(paths_txt)
    dirs = build_directories(nodes, base_dir=base_dir)

    total_created = 0
    for d in dirs:
        c = ensure_minimum_files_in_dir(
            d,
            at_least=FILES_PER_DIR_AT_LEAST,
            lines_per_file=LINES_PER_FILE,
            min_len=MIN_LINE_LEN,
            max_len=MAX_LINE_LEN,
            seed=None,
        )
        total_created += c

    parent = (base_dir or Path.cwd()).resolve()
    print("\n[ok] Структура создана/обновлена. Список директорий:")
    for d in dirs:
        rel = d.resolve().relative_to(parent)
        print(f"  {rel}/")
    print(f"\nСоздано новых файлов: {total_created}")

if __name__ == "__main__":
    main()