from __future__ import annotations
from pathlib import Path
from datetime import datetime
import re
import shutil

def today_token() -> str:
    now = datetime.now()
    return f"{now.day}{now.strftime('%b').lower()}{now.year}"

def rename_rule(src_name: str, date_token: str) -> str:
    p = Path(src_name)
    stem, suf = p.stem, p.suffix
    if re.search(r"_3$", stem):
        new_stem = re.sub(r"_3$", f".{date_token}", stem)
    else:
        new_stem = stem.replace("_", "")
    return new_stem + suf

def unique_target(dst: Path) -> Path:
    if not dst.exists():
        return dst
    stem, suf = dst.stem, dst.suffix
    i = 2
    while True:
        candidate = dst.with_name(f"{stem}_{i}{suf}")
        if not candidate.exists():
            return candidate
        i += 1

def main():
    main_dir = Path("main").resolve()
    if not main_dir.exists():
        raise FileNotFoundError("Не найдена директория 'main/'. Сначала выполните задачу 1 (создание структуры).")

    base_parent = main_dir.parent  # сюда положим целевые папки
    txt_dir = (base_parent / "main_txt")
    logs_copy_dir = (base_parent / "main_logs_copy")
    txt_dir.mkdir(exist_ok=True)
    logs_copy_dir.mkdir(exist_ok=True)

    txt_files = list(main_dir.rglob("*.txt"))
    log_files = list(main_dir.rglob("*.log"))

    dt = today_token()
    moved_txt = 0
    copied_log = 0

    for src in txt_files:
        new_name = rename_rule(src.name, dt)
        dst = unique_target(txt_dir / new_name)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        moved_txt += 1

    for src in log_files:
        new_name = rename_rule(src.name, dt)
        dst = unique_target(logs_copy_dir / new_name)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(src), str(dst))
        copied_log += 1

    rel_txt = [str(p.resolve().relative_to(base_parent)) for p in sorted(txt_dir.glob("*"))]
    rel_logs = [str(p.resolve().relative_to(base_parent)) for p in sorted(logs_copy_dir.glob("*"))]

    print(f"[ok] TXT перенесено: {moved_txt} → папка: {txt_dir}")
    print(f"[ok] LOG скопировано: {copied_log} → папка: {logs_copy_dir}")

    if rel_txt:
        print("\nПримеры TXT:")
        print("  " + "\n  ".join(rel_txt[:5]))
        if len(rel_txt) > 5:
            print(f"  ... и ещё {len(rel_txt) - 5} файл(ов)")
    if rel_logs:
        print("\nПримеры LOG:")
        print("  " + "\n  ".join(rel_logs[:5]))
        if len(rel_logs) > 5:
            print(f"  ... и ещё {len(rel_logs) - 5} файл(ов)")

if __name__ == "__main__":
    main()