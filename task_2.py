from pathlib import Path

def stats_for(paths: list[Path]) -> dict[str, int]:
    file_count = len(paths)
    lines_total = 0
    chars_total = 0

    for p in paths:
        with p.open("r", encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                lines_total += 1
                chars_total += len(line)

    return {"files": file_count, "lines": lines_total, "chars": chars_total}

def main():
    main_path = Path("main").resolve()
    if not main_path.exists():
        raise FileNotFoundError(
            "Не найдена папка 'main/'. Сначала запусти задание 1, чтобы создать структуру."
        )

    txt_paths = sorted(main_path.rglob("*.txt"))
    log_paths = sorted(main_path.rglob("*.log"))

    txt_stats = stats_for(txt_paths)
    log_stats = stats_for(log_paths)

    print("=== Итоги по TXT ===")
    print(f"Файлов:   {txt_stats['files']}")
    print(f"Строк:    {txt_stats['lines']}")
    print(f"Символов: {txt_stats['chars']} (включая символы перехода строки)")

    print("\n=== Итоги по LOG ===")
    print(f"Файлов:   {log_stats['files']}")
    print(f"Строк:    {log_stats['lines']}")
    print(f"Символов: {log_stats['chars']} (включая символы перехода строки)")

    def preview(label: str, lst: list[Path], n: int = 2):
        print(f"\nПримеры {label} путей:")
        for p in lst[:n]:
            print(str(p.resolve().relative_to(main_path.parent.resolve())))
        if len(lst) > n:
            print(f"... и ещё {len(lst)-n} файл(ов).")

    preview("TXT", txt_paths)
    preview("LOG", log_paths)

if __name__ == "__main__":
    main()