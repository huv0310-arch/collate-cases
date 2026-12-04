#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""band_046_048 · 离线一键复算（纯 stdlib，零联网）。

数据口径：`data/synthetic_rule_model_ledger.jsonl` 为 **合成数据**——按本地真实账本
的汇总读数形态（下方参数）现场生成，真实账本不复制进本 demo、不出本地。
本脚本演示复算方法：筛分歧行 → 置信分布 → 方向单向性 → 带界统计。

分布参数（汇总读数形态，非真实行）：
  总行数 137；一致 130；分歧 7（全部单向 rule=准入 → model=警戒）
  分歧置信值与频次：0.467×2, 0.478×1, 0.483×2, 0.486×2
  带界：0.46 <= v <= 0.48 → 带内 3 行、带外同型 4 行
"""
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")
DATA = os.path.join(DATA_DIR, "synthetic_rule_model_ledger.jsonl")

TOTAL = 137
DIVERGENCE = [(0.467, 2), (0.478, 1), (0.483, 2), (0.486, 2)]
BAND = (0.46, 0.48)
TIERS = ("准入", "警戒", "拒入")
AGREE_REP = {"准入": 0.05, "警戒": 0.42, "拒入": 0.93}


def synth_rows():
    rows, k = [], 0
    n_div = sum(c for _, c in DIVERGENCE)
    for i in range(TOTAL - n_div):
        t = TIERS[i % 3]
        rows.append({"id": k, "synthetic": True, "rule_tier": t,
                     "model_verdict": t,
                     "model_rep": round(AGREE_REP[t] + 0.001 * (i % 7), 4),
                     "agree_rule": True})
        k += 1
    for v, c in DIVERGENCE:
        for _ in range(c):
            rows.append({"id": k, "synthetic": True, "rule_tier": "准入",
                         "model_verdict": "警戒", "model_rep": v,
                         "agree_rule": False})
            k += 1
    return rows


def recalc(rows):
    n = len(rows)
    div = [r for r in rows if not r["agree_rule"]]
    dirs = {("%s->%s" % (r["rule_tier"], r["model_verdict"])) for r in div}
    hist = {}
    for r in div:
        hist[r["model_rep"]] = hist.get(r["model_rep"], 0) + 1
    in_band = [r for r in div if BAND[0] <= r["model_rep"] <= BAND[1]]
    vals = sorted(r["model_rep"] for r in div)
    return n, div, dirs, hist, len(in_band), (vals[-1] - vals[0] if vals else 0.0)


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    with io.open(DATA, "w", encoding="utf-8") as f:
        for r in synth_rows():
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    # ---- 从盘上切片复算（与生成过程解耦）----
    disk = [json.loads(l) for l in io.open(DATA, encoding="utf-8") if l.strip()]
    n, div, dirs, hist, in_band, width = recalc(disk)
    ok = (n == TOTAL and len(div) == 7 and dirs == {"准入->警戒"}
          and hist == {0.467: 2, 0.478: 1, 0.483: 2, 0.486: 2}
          and in_band == 3)
    print("[synth] %d rows -> %s" % (n, os.path.relpath(DATA, HERE)))
    print("[recalc] 分歧 %d/%d; 方向=%s; 值分布=%s; 带内(0.46~0.48)=%d; 分歧值跨度=%.3f"
          % (len(div), n, sorted(dirs), hist, in_band, width))
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
