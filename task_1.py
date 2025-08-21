import os
import random
import string
from pathlib import Path
import glob

def make_file(path: Path) -> None:
    lines = []
    for _ in range(random.randint(5, 10)):            # 5–10 строк
        line_len = random.randint(10, 20)             # 10–20 символов
        lines.append(''.join(random.choices(string.ascii_letters, k=line_len)))
    path.write_text('\n'.join(lines), encoding='utf-8')

def create_dir_files(base: Path) -> None:
    folder_names = [f'folder_{i}' for i in range(1, 4)]
    file_names = [f'file_{i}.{ext}' for ext in ('txt', 'log') for i in range(1, 5)]

    base.mkdir(parents=True, exist_ok=True)

    for fname in file_names:
        make_file(base / fname)

    for folder in folder_names:
        fpath = base / folder
        fpath.mkdir(exist_ok=True)
        for fname in file_names:
            make_file(fpath / fname)

def rel_from_main_parent(p: Path, main_path: Path) -> str:
    return str(p.resolve().relative_to(main_path.parent.resolve()))

def print_section(title: str) -> None:
    print(f"\n=== {title} ===")

def list_with_os_walk(main_path: Path) -> None:
    print_section("Содержимое (os.walk)")
    for root, dirs, files in os.walk(main_path):
        root_path = Path(root)
        for d in sorted(dirs):
            p = root_path / d
            print(rel_from_main_parent(p, main_path) + "/")
        for f in sorted(files):
            p = root_path / f
            print(rel_from_main_parent(p, main_path))

def list_with_glob(main_path: Path) -> None:
    print_section("Содержимое (glob '**/*')")
    for item in sorted(glob.glob(str(main_path / "**/*"), recursive=True)):
        p = Path(item)
        suffix = "/" if p.is_dir() else ""
        print(rel_from_main_parent(p, main_path) + suffix)

def list_txt_and_log(main_path: Path) -> None:
    print_section("Список TXT (относительные пути от main/)")
    txt_files = sorted(main_path.rglob("*.txt"))
    for p in txt_files:
        print(rel_from_main_parent(p, main_path))

    print_section("Список LOG (относительные пути от main/)")
    log_files = sorted(main_path.rglob("*.log"))
    for p in log_files:
        print(rel_from_main_parent(p, main_path))

def main():
    main_path = Path("main").resolve()

    create_dir_files(main_path)

    list_with_os_walk(main_path)

    list_with_glob(main_path)

    list_txt_and_log(main_path)

if __name__ == "__main__":
    main()