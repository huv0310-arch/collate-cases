#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""antipode_identity · 离线一键复算（纯 stdlib，零联网）。

数据口径：`data/synthetic_antipode_pairs.jsonl` 为 **合成数据**——按下方分布参数
现场生成（对偶方法的输入是分歧值形态，真实对偶账不复制、不出本地）。
本脚本演示方法与恒等式：闭式对偶 v↔1−v（Decimal 精确补数、零参数）
→ 双行同键落账 → 三把尺复算（恒等违例 / 孤儿行 / 带内对数）。

分布参数（汇总读数形态）：分歧值 0.467×2, 0.478×1, 0.483×2, 0.486×2 共 7 对；
带界 0.46~0.48 → 带内 3 对；档带 <0.35 准入 / 0.35~0.50 警戒 / >=0.50 拒入。
期望读数：7 对 14 行；identity_violations=0；orphan=0；in_band_pairs=3。
"""
import hashlib
import io
import json
import os
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")
DATA = os.path.join(DATA_DIR, "synthetic_antipode_pairs.jsonl")

DIVERGENCE = [(0.467, 2), (0.478, 1), (0.483, 2), (0.486, 2)]
BAND = (0.46, 0.48)
WARN, REJECT = 0.35, 0.50


def antipode(v):
    """闭式对偶 v↔1−v，零参数。用 Decimal(str(v)) 精确补数，float 直减会假阳。"""
    if v is None:
        return None
    f = float(v)
    if not (0.0 <= f <= 1.0):
        return None
    return float(Decimal(1) - Decimal(str(f)))


def mirror_tier(v):
    """镜像分数按现成三档档带复判（零新参数）。"""
    if v is None:
        return None
    return "拒入" if v >= REJECT else "警戒" if v >= WARN else "准入"


def identity(v, vb):
    """|v+v̄−1| 的 Decimal 精确差（尺①口径，浮点假阳零容忍）。"""
    if v is None or vb is None:
        return None
    return str((Decimal(str(v)) + Decimal(str(vb)) - Decimal(1)).normalize())


def synth_pairs():
    out, k = [], 0
    for v, c in DIVERGENCE:
        for _ in range(c):
            primary = {"id": k, "synthetic": True, "rule_tier": "准入",
                       "rule_rep": 0.05, "model_verdict": "警戒",
                       "model_rep": v, "probe": "synthetic-probe-%03d" % k}
            k += 1
            key = hashlib.sha1(json.dumps(primary, sort_keys=True,
                                          ensure_ascii=False).encode("utf-8")
                               ).hexdigest()[:16]
            vb_rule, vb_model = antipode(primary["rule_rep"]), antipode(v)
            in_band = BAND[0] <= v <= BAND[1]
            primary.update({"pair_key": key, "role": "primary", "in_band": in_band})
            anti = {"pair_key": key, "role": "antipode", "synthetic": True,
                    "closed_form": "v↔1−v", "in_band": in_band,
                    "v_rule": primary["rule_rep"], "v_rule_bar": vb_rule,
                    "identity_rule": identity(primary["rule_rep"], vb_rule),
                    "rule_tier_bar": mirror_tier(vb_rule),
                    "v_model": v, "v_model_bar": vb_model,
                    "identity_model": identity(v, vb_model),
                    "model_verdict_bar": mirror_tier(vb_model)}
            out.extend([primary, anti])
    return out


def recalc(rows):
    by = {}
    for r in rows:
        by.setdefault(r["pair_key"], []).append(r["role"])
    prim = [r for r in rows if r["role"] == "primary"]
    anti = [r for r in rows if r["role"] == "antipode"]
    orphan = sum(1 for roles in by.values() if sorted(roles) != ["antipode", "primary"])
    viol = sum(1 for r in anti if r["identity_model"] != "0" or r["identity_rule"] != "0")
    in_band = sum(1 for r in prim if r["in_band"])
    bars = sorted({(r["v_model"], r["v_model_bar"]) for r in anti})
    return len(by), len(prim), len(anti), orphan, viol, in_band, bars


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    with io.open(DATA, "w", encoding="utf-8") as f:
        for r in synth_pairs():
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    disk = [json.loads(l) for l in io.open(DATA, encoding="utf-8") if l.strip()]
    pairs, n_p, n_a, orphan, viol, in_band, bars = recalc(disk)
    ok = (pairs == 7 and n_p == 7 and n_a == 7 and orphan == 0
          and viol == 0 and in_band == 3)
    print("[synth] %d rows -> %s" % (len(disk), os.path.relpath(DATA, HERE)))
    print("[recalc] pairs=%d primary=%d antipode=%d identity_violations=%d orphan=%d in_band_pairs=%d"
          % (pairs, n_p, n_a, viol, orphan, in_band))
    print("[mirror] v→v̄: %s" % bars)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
