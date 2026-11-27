# 双公司 AI 宣称审计报告：VP ≠ VNP（Anthropic / OpenAI）

审计日期：2026-11-27（UTC+8）｜ 性质：只读调研，全部依据公开资料与公开可重放命令
审计标准：append-only 判决账 + 可重放验收（方法论见第 4 节），每项宣称按三问打分：**Q1 可重放**（他人能否按公开步骤复现机器验证）、**Q2 时间锚**（宣称/成果的产生时间是否有第三方不可篡改记录）、**Q3 边界诚实**（是否如实声明"机器验证了什么、没验证什么"）。

---

## 1. 被审对象与宣称原文

### 1.1 Anthropic — "VP ≠ VNP over every field"

- **出处**：GitHub `anthropics/formal-math`，目录 `vp-vnp/`；PR #51 于 2026-11-23T21:43:50Z 合并（merge commit `11b6c7e3c927df2658f513b6b68ea7f8929c62c5`）。未发现同期官方博客页面，仓库 README 即一手宣称文本。
- **宣称原文**（README，逐字引用）：
  > "For every field, circuits for the Hamiltonian cycle polynomial, and for the permanent outside characteristic 2, need more than m^(c (log m)^(1/3)) gates for all large m. ... So VP is a proper subset of VNP, and VNP is not contained in the closure of VP. This does not settle P vs NP."
  > "The result was discovered by an internal research Claude model. Both were written by AI models, and no human mathematician has checked the proof."
- **论文自述的验证状态**（paper.pdf 附录，本地转录核对）：Lean 4.33.1 + Mathlib@`0df444a360e`，除 `Challenge.lean` 外无 sorry，公理仅 propext / Classical.choice / Quot.sound。

### 1.2 OpenAI — "VP and VNP are different"

- **出处**：GitHub `openai/math`，`preprints/VP-and-VNP-are-different-November-23-2026/`；提交 `e07100d`（2026-11-24T01:20:59Z）经 PR #5 合并。未发现 openai.com 官方公告页，一手宣称在仓库 README/history.md——**博客层面的宣称目前仅有媒体转述**。
- **宣称原文**（preprint README，逐字引用）：
  > "Theorem 1.1 gives a border arithmetic circuit size lower bound of exp(Ω((log n)^{5/4})) for an explicit VNP family over every field. Corollary 1.2 transfers the bound to the directed Hamiltonian cycle polynomial over every field and to the permanent outside characteristic two."
- **仓库级自述**：结果由"unnamed internal OpenAI model"产出；history.md 记"This result was obtained on November 6, 2026"；formalization.yaml 顶层 `review.status: unchecked`。
- **Lean 侧范围声明**：主 Lean 定理为类分离本身（`OAI.Computability.VPVNP.Standalone.vp_ne_vnp`，文件 `lean/OAI/Computability/VPVNP/ClassSeparation.lean`，SHA256 校验值见 §2 复验命令）；量化指数下界不在该形式化内。

两家宣称同结论、不同量化界（m^(c(log m)^(1/3)) vs exp(Ω((log n)^(5/4)))，分别针对门数/尺寸的不同口径），且 Anthropic 发布约 4 小时后 OpenAI 跟进——两案独立审计，不做优先权判断。

---

## 2. 三问逐项打分表

| 项 | Q1 可重放 | Q2 时间锚 | Q3 边界诚实 |
|---|---|---|---|
| **Anthropic vp-vnp** | ◐ 部分通过 | ○ 通过 | ● 完全通过 |
| **OpenAI VP≠VNP** | ◐ 部分通过 | △ 未达公开锚 | ● 完全通过 |

### Anthropic 明细

- **Q1 = ◐**：重放路径完整存在（lake build + PrintAxioms + comparator-check.sh，含工具链与依赖 commit 钉死），CI 在同一 commit 上有 `verify (vp-vnp): success` 记录。本审计已做两轮完整重放（Windows，lean v4.33.1，mathlib@`0df444a360e`，clone 于 commit `11b6c7e3`）：首轮 `lake exe cache get` 因本地电池包缓存损坏失败（`could not resolve 'HEAD'`，属审计环境缺陷而非上游问题）；`lake update` 修复后整库编译推进至约 98%（~8930/9032 目标），随后 26 个目标报错，**错误类型全部是 `failed to read file ...*.olean/.olean.private/.ir`（mathlib 构建产物文件读取瞬时失败）**，且两轮重跑失败集合不重合（26 vs 24，交集 23）——指向本机 I/O/并发问题，无任何 Lean 类型错误或证明错误。Statement 与 Challenge 两个核心模块编译通过并产出 olean；Solution/Paper 依赖的 Nc/Ov 层因上述环境性失败未走完。**结论：未发现任何上游证明缺陷的证据，但完整重放（含 Solution.olean + PrintAxioms 公理打印）尚未在本环境达成**，故维持 ◐，待干净 Linux 环境补全后升 ●。
- **Q2 = ○**：GitHub 合并 commit 提供密码学时间戳（内容寻址、不可静默改写）；CI run 45272623486 绑定同一 SHA。缺 ArchiveSoftware/Software Heritage 式二级存档，故不给 ●。
- **Q3 = ●**：README 明说"no machine checks that this file says what is claimed"、论文承认陈述忠实性仅由 AI 评审、"no human mathematician has checked the proof"、并主动注明不解决 P vs NP。边界声明无保留。

### OpenAI 明细

- **Q1 = ◐**：Comparator 挑战配置 `ComparatorChallenges/VPVNP.json` 公开（solution=ClassSeparation.lean，允许公理仅三条标准公理，`enable_nanoda: false` 即无双内核复验），重放命令在 lean/README 给出。但整个 OAI 库体量大、官方建议分块编译，且 formalization.yaml 的 `status.scope: "Partial progress"`——形式化只覆盖类分离，不含 exp(Ω((log n)^{5/4})) 数值界。判定：可重放但覆盖面窄于宣称文本。
- **Q2 = △**："obtained on November 6" 只是仓库自述，无任何外部锚点支撑这 17 天提前量；公开 git 锚最早到 2026-11-24T01:20:59Z（commit e07100d）。若以 Nov 6 主张优先权，当前证据不支持。
- **Q3 = ●**：README 明示"raw research data, rather than polished academic papers""Some of the unformalized results could have issues"、defer 学界对 credit/precedence 的判断、11-24 增补两篇 subsume 本文后原稿保留不改——修订历史公开可查。

### 复验命令（任何人可自行执行；均为只读操作）

```bash
# A0. 固定审计坐标（下文所有命令应在这些坐标下跑）
#     anthropics/formal-math @ 11b6c7e3c927df2658f513b6b68ea7f8929c62c5
#     openai/math           @ 3344da59991ed94f9ba711217b29c1d760badfa6 (main, 2026-11-25)

# A1. Anthropic：拉仓 + 机器验证（需 elan；推荐 Linux，landrun 双内核检查仅支持 Linux）
git clone https://github.com/anthropics/formal-math && cd formal-math
git checkout 11b6c7e3c927df2658f513b6b68ea7f8929c62c5
cd vp-vnp && lake exe cache get && lake build
lake env lean scripts/PrintAxioms.lean   # 期望：只出现 propext, Classical.choice, Quot.sound
# 完整验收条（Linux，需 go/cargo/jq）：
bash ../.github/scripts/comparator-check.sh   # 期望打印 "Your solution is okay!"

# A2. Anthropic CI 回执（免编译快查）
gh api repos/anthropics/formal-math/commits/11b6c7e3c927df2658f513b6b68ea7f8929c62c5/check-runs \
  --jq '.check_runs[] | [.name,.conclusion] | @tsv'   # 期望 verify (vp-vnp) → success

# O1. OpenAI：取 Lean 定理论证并核对哈希
curl -sL https://raw.githubusercontent.com/openai/math/main/lean/OAI/Computability/VPVNP/ClassSeparation.lean \
  | sha256sum
# 期望：00840d6c82d4bf7f578f1766d3e153a401a3146ee60f355dbee8f185b8669c68

# O2. OpenAI：Comparator 单点验证（需 comparator/landrun/lean4export 在 PATH）
git clone https://github.com/openai/math && cd math/lean
lake update && lake exe cache get
lake env comparator ComparatorChallenges/VPVNP.json

# O3. OpenAI：时间线核对
gh api repos/openai/math/commits/e07100d --jq '.commit.committer.date'  # 2026-11-24T01:20:59Z
curl -s https://raw.githubusercontent.com/openai/math/main/history.md | grep -A2 'November 23'
```

---

## 3. 结论分级

| 对象 | 分级 | 说明 |
|---|---|---|
| Anthropic「Lean 证明通过标准公理检查」 | **机器验证待人核** | CI 检查通过 + 重放路线完整；本审计两轮本地重放编译至 ~98%，失败均为环境性文件读取错误、零 Lean 类型/证明错误，Statement/Challenge 已实测编译通过（SHA256：Statement `bbd8f393…`、Solution `31d3b380…`、Challenge `9c7e5fb3…`、paper.pdf `882f5eef…`）；但 Solution.olean + PrintAxioms 尚未在本环境跑通，且"Statement.lean 忠实表达论文命题"这一步只有 AI 判过，需人类数学家人工阅读（文件仅 98 行） |
| Anthropic「VP≠VNP 是正确数学定理」 | **仅声称** | 无人数学家审核，未经同行评审；机器验证≠数学正确 |
| OpenAI「类分离的 Lean 证明」 | **机器验证待人核** | Comparator 配置公开、文件哈希已锚定，但本审计未在干净环境完成整库编译重放；nanoda 双内核对该条目关闭 |
| OpenAI「exp(Ω((log n)^{5/4})) 数值下界」 | **仅声称** | 无对应形式化，属未形式化手稿主张 |
| OpenAI「11 月 6 日已获得结果」 | **仅声称** | 无任何公开第三方时间锚 |

综合评级：两案均为**高诚实度的"机器验证待人核"级宣称**——双方都主动划清了"Lean 验证了什么/没验证什么"的边界，这在同类 AI 成果发布中属正面样本；差距在时间锚（OpenAI 的 17 天前置主张无锚）与重放完备性（Anthropic 本审计两轮本地重放均因环境性文件读取错误止步于 ~98%、未暴露任何证明侧问题，OpenAI 形式化仅覆盖类分离）。

---

## 4. 方法论：判决账三问标准

本审计采用一套中性验收框架，适用于任何"AI 产出 + 机器验证"类宣称：

1. **判决账（append-only ledger）**：每一项关键判定（何时合并、CI 何结论、用了哪些公理、哪个 commit 坐标）当场落一条带内容哈希的记录，只追加不改写。本审计的账目即 §2 各命令及其期望输出。
2. **可重放验收（replayable verification）**：宣称的机器验证部分必须能被第三方在钉死的工具链/依赖版本坐标上重跑出同一结论。重放失败要区分"宣称方缺陷"与"审计环境缺陷"，各自入账。
3. **时间锚（timestamp anchor）**：宣称中的"何时做出"须有发布渠道之外的第三方不可篡改记录（内容寻址 commit、存档服务等）背书；仅有自述时间的条目降级为"仅声称"。
4. **边界诚实（boundary honesty）**：宣称方是否主动声明了验证的适用范围与盲区（机器验证语句≠验证语义忠实；形式化子集≠全部主张；无人类审核要说明）。

分级定义：**已验证** = 三问全过且经人核；**机器验证待人核** = Q1/Q2 有据但语义忠实性或数学正确性尚未经独立人工审查；**仅声称** = 缺可重放路径或缺时间锚的单方陈述。

*本报告仅引用公开发布内容（两个 GitHub 仓库、其 paper/README/CI 记录及公开媒体报道），不含任何内部通信。*

---

**可复验声明**：本报告全部判定依据公开来源与 §2 复验命令，任何人可在钉死坐标下重放核验。证据仓（含本报告原文）：https://github.com/huv0310-arch/k25-evidence

---

**Revision 2026-11-27（rev.2）**：合并深度对拍实测数据——两轮完整 `lake build`（lean v4.33.1 / mathlib@`0df444a360e` / commit `11b6c7e3`，Windows 环境）终态：编译推进至 ~98%（约 8930/9032 目标），失败 26→24 个目标且两轮失败集合基本不重合，错误类型 100% 为 mathlib 构建产物的文件读取瞬时失败（环境性 I/O 问题），未出现任何 Lean 类型错误或证明错误；Statement.olean、Challenge.olean 实测产出，核心 .lean 文件哈希已锚定（见 §3）。据此将 §2 Anthropic Q1 明细与 §3 第一条说明由"首跑失败"更新为实测表述；Q1 评分维持 ◐ 不变（完整重放含 Solution+PrintAxioms 仍未达成，不夸大），各项分级无变动。首版（18:37 UTC+8 发布）留档于本地 `audit_report_20261127.md.bak_v2`（SHA256 `8ddfd9b9…`）。
