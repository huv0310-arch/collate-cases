# V4 预注册案例包 · 2026-12-04 / V4 pre-registration case pack

两个可运行的证据案例（裁判模型行为的前置挂账），全部离线可复算。
Two runnable evidence cases pre-registering findings about judge-model behavior.

1. `band_046_048/` — 裁判模型与机械规则的分歧聚集在 0.46~0.48 窄置信带且单向。
   Judge-vs-rule divergences concentrate in a narrow 0.46–0.48 confidence band, unidirectionally.
2. `antipode_identity/` — 闭式对偶 v ↔ 1−v 是零参数负样本生成器（双行同键）。
   The closed-form dual v ↔ 1−v turns divergence rows into same-key negative-sample pairs.

## 一键复算 / One-line replay

```
cd band_046_048      && python3 recalc.py    # 末行 PASS
cd antipode_identity && python3 recalc.py    # 末行 PASS
```

纯 Python stdlib、零联网、零依赖。脚本先按分布参数生成 `data/` 合成切片，再从盘上复算——
重跑切片哈希不变。Pure stdlib, offline; reruns regenerate byte-identical synthetic slices.

## 文件 / Files

- `INDEX.md` — 索引首页：案例表、判级、数据口径声明、自锚哈希。
- `ANCHORS.sha256` — 包内逐文件 sha256 清单（推送前后对账用）。
- 每案目录：`README.md`（论点/现象与读数/可复算配方/反证条件/钉锚状态）+ `recalc.py` + `data/*.jsonl`。

## 数据口径 / Data policy

包内数据一律为**合成数据**：按真实账本汇总读数的形态参数现场生成。真实账本不随包分发、
零字节进仓。All shipped data is synthetic, generated from aggregate-reading shapes of
locally-kept ledgers; no real ledger lines are distributed.

License: CC0（沿用本仓库整体声明）.
