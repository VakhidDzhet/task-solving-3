from __future__ import annotations
from pathlib import Path
from typing import List, Tuple, Optional
import re
import sys

import pandas as pd
from bs4 import BeautifulSoup, Tag

HTML_PATH = Path("cities.html")
DEBUG = "--debug" in sys.argv

NAME_KEYS = {"город", "города", "city", "name", "название", "населённый пункт", "населенный пункт"}
POP_KEYS  = {"население", "population", "жителей", "численность", "жители", "people"}

def dprint(*args):
    if DEBUG:
        print(*args)

def load_soup(path: Path) -> BeautifulSoup:
    text = path.read_text(encoding="utf-8", errors="ignore")
    try:
        return BeautifulSoup(text, "lxml")
    except Exception:
        return BeautifulSoup(text, "html.parser")

def table_to_df(tbl: Tag) -> pd.DataFrame:
    rows = tbl.find_all("tr")
    if not rows:
        return pd.DataFrame()

    def cells(tr: Tag):
        return [(" ".join(c.get_text(" ", strip=True).split())) for c in tr.find_all(["th", "td"])]

    data = [cells(r) for r in rows if r.find_all(["th", "td"])]
    if not data:
        return pd.DataFrame()

    header = None
    if rows[0].find_all("th"):
        header, body = data[0], data[1:]
    else:
        looks_like_header = any(any(k in (cell or "").lower() for k in NAME_KEYS | POP_KEYS) for cell in data[0])
        if looks_like_header:
            header, body = data[0], data[1:]
        else:
            body = data

    df = pd.DataFrame(body)
    if header and len(header) == df.shape[1]:
        df.columns = [str(h).strip() or f"col_{i}" for i, h in enumerate(header)]
    else:
        df.columns = [f"col_{i}" for i in range(df.shape[1])]

    empty_cols = [c for c in df.columns if (df[c].astype(str).str.strip() == "").all()]
    df = df.drop(columns=empty_cols, errors="ignore")
    return df

def extract_tables(soup: BeautifulSoup) -> List[pd.DataFrame]:
    dfs = []
    for i, t in enumerate(soup.find_all("table")):
        df = table_to_df(t)
        if not df.empty:
            dprint(f"[debug] Таблица #{i}: shape={df.shape}, cols={list(df.columns)}")
            dfs.append(df)
    return dfs

def parse_population(value: str) -> Optional[int]:
    if value is None:
        return None
    s = str(value).strip().lower().replace("\u00a0", " ")
    s = re.sub(r"\s+", " ", s)

    m = re.search(r"([\d\.,]+)\s*(млн|миллион|million|mn|m)\b", s)
    if m:
        num = m.group(1).replace(",", ".")
        try:
            return int(float(num) * 1_000_000)
        except ValueError:
            pass
    m = re.search(r"([\d\.,]+)\s*(тыс|тысяч|thous|k)\b", s)
    if m:
        num = m.group(1).replace(",", ".")
        try:
            return int(float(num) * 1_000)
        except ValueError:
            pass
    # просто число
    digits = re.sub(r"[^\d]", "", s)
    if digits.isdigit():
        try:
            return int(digits)
        except ValueError:
            return None
    return None

def col_score_city(series: pd.Series) -> float:
    s = series.astype(str).str.strip()
    if len(s) == 0:
        return 0.0
    non_empty = s != ""
    s = s[non_empty]
    if s.empty:
        return 0.0
    has_digit = s.str.contains(r"\d")
    alpha_ratio = 1.0 - has_digit.mean()  # доля строк без цифр
    mean_len = s.str.len().mean() / 20.0
    return 0.7 * alpha_ratio + 0.3 * min(1.0, mean_len)

def col_score_pop(series: pd.Series) -> float:
    vals = series.map(parse_population)
    ok = vals.notna().mean()
    if ok == 0:
        return 0.0
    mean_v = vals.dropna().astype(int).mean() if ok > 0 else 0
    scale = min(1.0, float(mean_v) / 10_000_000.0)
    return 0.7 * ok + 0.3 * scale

def guess_tables(dfs: List[pd.DataFrame]) -> Tuple[Optional[pd.DataFrame], Optional[pd.DataFrame]]:
    name_df = None
    pop_df = None

    candidates = []
    for idx, df in enumerate(dfs):
        cols = list(df.columns)
        cols_l = [str(c).lower() for c in cols]
        has_name = any(any(k in c for k in NAME_KEYS) for c in cols_l)
        has_pop = any(any(k in c for k in POP_KEYS) for c in cols_l)

        city_scores = {c: col_score_city(df[c]) for c in df.columns}
        pop_scores  = {c: col_score_pop(df[c]) for c in df.columns}
        best_city_col = max(city_scores, key=city_scores.get)
        best_pop_col  = max(pop_scores, key=pop_scores.get)

        candidates.append({
            "idx": idx,
            "df": df,
            "has_name": has_name,
            "has_pop": has_pop,
            "best_city_col": best_city_col,
            "best_city_score": city_scores[best_city_col],
            "best_pop_col": best_pop_col,
            "best_pop_score": pop_scores[best_pop_col],
        })
        dprint(f"[debug] Таблица #{idx}: best_city={best_city_col}({city_scores[best_city_col]:.2f}), "
               f"best_pop={best_pop_col}({pop_scores[best_pop_col]:.2f}), has_name={has_name}, has_pop={has_pop}")

    for c in candidates:
        if (c["has_name"] or c["best_city_score"] >= 0.55) and (c["has_pop"] or c["best_pop_score"] >= 0.55):
            df = c["df"]
            city_col = next((col for col in df.columns if any(k in str(col).lower() for k in NAME_KEYS)), c["best_city_col"])
            pop_col  = next((col for col in df.columns if any(k in str(col).lower() for k in POP_KEYS)), c["best_pop_col"])
            name_df = df[[city_col]].rename(columns={city_col: "city"}).reset_index(drop=True)
            pop_df  = df[[city_col, pop_col]].rename(columns={city_col: "city", pop_col: "population"}).reset_index(drop=True)
            return name_df, pop_df

    best_city = max(candidates, key=lambda x: x["best_city_score"])
    best_pop  = max(candidates, key=lambda x: x["best_pop_score"])

    dfc = best_city["df"]
    city_col = next((col for col in dfc.columns if any(k in str(col).lower() for k in NAME_KEYS)), best_city["best_city_col"])
    name_df = dfc[[city_col]].rename(columns={city_col: "city"}).reset_index(drop=True)

    dfp = best_pop["df"]
    pop_col = next((col for col in dfp.columns if any(k in str(col).lower() for k in POP_KEYS)), best_pop["best_pop_col"])
    maybe_city_in_pop = next((col for col in dfp.columns if any(k in str(col).lower() for k in NAME_KEYS)), None)
    if maybe_city_in_pop is None:
        tmp = dfp[[pop_col]].rename(columns={pop_col: "population"}).reset_index(drop=True)
        n = min(len(name_df), len(tmp))
        pop_df = pd.concat([name_df.iloc[:n].copy(), tmp.iloc[:n].copy()], axis=1)
    else:
        pop_df = dfp[[maybe_city_in_pop, pop_col]].rename(columns={maybe_city_in_pop: "city", pop_col: "population"}).reset_index(drop=True)

    return name_df, pop_df

def main():
    path = HTML_PATH if len(sys.argv) <= 1 or sys.argv[1].startswith("--") else Path(sys.argv[1])
    if not path.exists():
        raise FileNotFoundError(f"Не найден файл {path.resolve()}")

    soup = load_soup(path)
    dfs = extract_tables(soup)
    if not dfs:
        raise RuntimeError("В HTML не найдено ни одной таблицы (<table>).")

    name_df, pop_df = guess_tables(dfs)

    if name_df is None or pop_df is None:
        df0 = dfs[0]
        if name_df is None and df0.shape[1] >= 1:
            name_df = df0.iloc[:, [0]].rename(columns={df0.columns[0]: "city"})
        if pop_df is None and df0.shape[1] >= 2:
            pop_df = df0.iloc[:, [0, 1]].rename(columns={df0.columns[0]: "city", df0.columns[1]: "population"})
        if name_df is None or pop_df is None:
            raise RuntimeError("Не удалось определить таблицу с названиями/населением даже по резервному пути.")

    pop_df["population_clean"] = pop_df["population"].map(parse_population)

    name_df.to_csv("cities_names.csv", index=False)
    pop_df.to_csv("cities_population.csv", index=False)

    print("[ok] Таблицы подготовлены и сохранены:")
    print(" - cities_names.csv   (city)")
    print(" - cities_population.csv  (city, population, population_clean)")

    if DEBUG:
        print("\n[debug] Превью:")
        print(name_df.head())
        print(pop_df.head())

if __name__ == "__main__":
    main()