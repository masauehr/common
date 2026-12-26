#!/usr/bin/env python3
"""日本の祝日と年末年始（12/29〜1/3）の一覧 holidays.txt（1行1日・YYYY-MM-DD）を作る。quiet_run.sh が「祝日・年末年始は止めない」判定に使う。

標準ライブラリだけ。祝日法の規則から計算する（春分・秋分は1980〜2099年の近似式）。
  python3 make_holidays.py [開始年] [終了年]     既定 2026〜2040
法改正や、規則に当てはまらない臨時の祝日があれば、内閣府の「国民の祝日」と照らして holidays.txt を直す。
"""
import datetime as dt
import math
import sys
from pathlib import Path


def nth_monday(y, m, n):
    d = dt.date(y, m, 1)
    d += dt.timedelta(days=(0 - d.weekday()) % 7 + 7 * (n - 1))
    return d


def equinox(y, spring):
    c = 20.8431 if spring else 23.2488
    return int(c + 0.242194 * (y - 1980) - ((y - 1980) // 4))


def holidays(y):
    h = {
        dt.date(y, 1, 1): "元日", nth_monday(y, 1, 2): "成人の日", dt.date(y, 2, 11): "建国記念の日", dt.date(y, 2, 23): "天皇誕生日",
        dt.date(y, 3, equinox(y, True)): "春分の日", dt.date(y, 4, 29): "昭和の日", dt.date(y, 5, 3): "憲法記念日",
        dt.date(y, 5, 4): "みどりの日", dt.date(y, 5, 5): "こどもの日", nth_monday(y, 7, 3): "海の日", dt.date(y, 8, 11): "山の日",
        nth_monday(y, 9, 3): "敬老の日", dt.date(y, 9, equinox(y, False)): "秋分の日", nth_monday(y, 10, 2): "スポーツの日",
        dt.date(y, 11, 3): "文化の日", dt.date(y, 11, 23): "勤労感謝の日",
    }
    # 国民の休日: 前後が祝日の平日（例: 敬老の日と秋分の日の間）
    for d in sorted(h):
        mid = d + dt.timedelta(days=1)
        if mid not in h and mid + dt.timedelta(days=1) in h and mid.weekday() != 6:
            h[mid] = "国民の休日"
    # 振替休日: 日曜の祝日は、その後で最初の祝日でない日
    for d in sorted(h):
        if d.weekday() == 6:
            t = d + dt.timedelta(days=1)
            while t in h:
                t += dt.timedelta(days=1)
            h[t] = "振替休日"
    # 年末年始（12/29〜1/3）は通勤が無いので、祝日ではないが同じく止めない扱いにする
    for d in range(29, 32):
        h.setdefault(dt.date(y, 12, d), "年末年始")
    for d in (2, 3):
        h.setdefault(dt.date(y, 1, d), "年末年始")
    return h


def main():
    y0 = int(sys.argv[1]) if len(sys.argv) > 1 else 2026
    y1 = int(sys.argv[2]) if len(sys.argv) > 2 else 2040
    days = {}
    for y in range(y0, y1 + 1):
        days.update(holidays(y))
    out = Path(__file__).resolve().parent / "holidays.txt"
    out.write_text("\n".join(d.isoformat() for d in sorted(days)) + "\n", encoding="utf-8")
    print(f"{len(days)}日 → {out}")


if __name__ == "__main__":
    main()
