# H-PRA 小范围实案试点（修订版路线 A）与 Lean CI 验收报告

> **任务性质**：按业主修订版路线 A 施工指令开展的独立小范围验证（**零修改现行 V16 核心 8 模块与 162 条定理**）。  
> **交付日期**：2026-12-25  
> **核心裁决结论（先说结论）**：
> 1. **旧 O1 代数反例已完整复现、机器归档并彻底修正**：分离 Layer A 正溯源半环（`ProvPoly` / `PosRel.sparseJoin`，严格满足零吸收律且稀疏连接与全函数连接等价）与 Layer B 正反证据通道（`EvChannel`、`evalDefeat`、6 态显式分离），不削弱定理、不增加掩盖假设。
> 2. **两起真实脱敏建工仲裁案反向验证通过**：同一结构化输入并跑现行 V16 与修订版最小 H-PRA，两引擎在全部确定性裁决项上与真实仲裁裁决 **100% 一致**。
> 3. **Lean 4.36.0 独立试点 `HPRA-T01`–`HPRA-T03` 通过 GitHub Actions CI 绿灯验收**：Run **`51876476633`**（分支 `exp/hpra-pilot-20261225`，提交 `6f6c3a1a4674724da0623f6386b8891fd292adbb`，纯 Lean 4 Core，4 文件 1,273 行，**55 条公开定理**，42 条核心定理全部经 `#print axioms` 内核核验，**零 `sorry`/`admit`/`axiom`/`native_decide`/警告**，总编译耗时 `1.51 s`）。
> 4. **诚实取舍结论（反对全面换核）**：**不建议推进 `HPRA-T04`–`T06` 全面换核 V17**——实案反证表明全面重写 V16 会引入显著的半环底层证明样板与单合同胶水代码（2 案 Python 业务代码反增 ~45%），且对开放司法裁量（如《仲裁规则》§53 费用分担、“公平合理原则”）并无代数化简魔法。**建议维持现行 V16 核心不动**，仅按需吸收本轮已验证的 3 项有明确净收益的轻量能力（**原文行号单项式回溯、`Absent≠Blank` 6 态分离、精确有理连续流管与临界余量**），或直接止损归档。请业主二选一裁决。

---

## 一、基础定义修正与旧 O1 反例留档

### 1.1 业主指出的旧 O1 反例（已永久保留在 Python 与 Lean 中）

PR #75 原稿将 O1（高阶联合耦合）写为极化对上的乘法：
$$\mathrm{old\_O1}\bigl((p_1, n_1), (p_2, n_2)\bigr) = (p_1 \otimes p_2,\; n_1 \oplus n_2)$$
当取空/无证据对象 $a = (0, 0)$ 与仅有反面依据的对象 $b = (0, \{e\})$ 时：
$$\mathrm{old\_O1}\bigl((0, 0), (0, \{e\})\bigr) = (0 \otimes 0,\; 0 \oplus \{e\}) = (0, \{e\}) \neq (0, 0)$$
这同时造成两处硬冲突：
1. **违背半环乘法零吸收律**（$0 \cdot b \neq 0$）；
2. **与稀疏 `KRelation.join` 实现语义不一致**：稀疏表跳过缺席键（隐式 `(0,0)`），导致稀疏连接返回 `(0,0)`，而全函数定义返回 `(0,{e})`。

**根本数学原因**：$(p_1 \otimes p_2, n_1 \oplus n_2)$ 实为 **Belnap/Kleene 双格的真值序合取 $\land_t$**（其吸收底元是「假」$\bot_t = (0, 1)$，而非知识序底元「空白」$\bot_k = (0, 0)$）。把双格前提合取与稀疏关系半环连接混为一谈，导致了语义冲突。

- **Lean 4.36.0 机器反例定理（【已证明】）**：[`JurisLean.Experimental.HPRA.oldJoinPos_violates_zero_absorption`](https://github.com/laubeing-droid/legal-math-modeling/blob/6f6c3a1a4674724da0623f6386b8891fd292adbb/proofs/lean/juris_lean/JurisLean/Experimental/HPRA/PolarizedSemiring.lean)
- **Python 独立复算复现（【模拟成立】）**：[`verify_hpra_vs_v16_benchmark.py`](verify_hpra_vs_v16_benchmark.py) `M0` 段落明确断言 `old_O1((0,0), (0,{e_neg})) = (0, e_neg) != (0, 0)` 及稀疏/全函数失配。

### 1.2 修订后的双层分离架构与 6 态显式区分（做数学减法，零掩盖假设）

| 层次 / 概念 | 修订后严格定义 | 核心性质（Lean CI 已证） |
|---|---|---|
| **Layer A：正溯源半环 `ProvPoly`（$\mathbb{B}[X]$）与稀疏正关系 `PosRel`** | 有限见证单项式集合；$\oplus=\cup$（无减法抵消），$\otimes=$ 成对单项式并；**O1 (`PosRel.sparseJoin`) 仅作用于正半环 $\mathbb{B}[X]$** | 满足全部交换幂等半环公理，含严格零吸收 `poly_zero_mul`/`poly_mul_zero`；**通用定理 `sparseJoin_eq_totalJoin` 证明稀疏连接与全函数连接对任意有限表 100% 等价**；PODS'07 同态 `evalBool_sparseJoin` 无条件成立 |
| **Layer B：独立证据通道 `EvChannel` + 显式分层击败 `evalDefeat`** | `EvChannel = (pos, neg)` 仅承担：① 知识序累加 `unionK`（同态于 V16 `Info4` 知识并，`toInfo4_unionK`）；② 显式标注的 Kleene 真值合取 `conjTruth`（与稀疏连接物理隔离）；③ 规则层分层法定例外击败 `evalDefeat`（精确对齐 V16 `evalGeneralWithException`，`stratified_defeat_matches_v16`）；④ 依据解除 `filterOut`（多依据留存，`filterOut_multi_basis_survival`） | 绝不把缺失、空白、反面证据、冲突与法定击败混同 |
| **6 态显式分离 `Epistemic6`** | `Absent`（`Option.none`，主体缺席/键不在定义域）≠ `Blank`（`(0,0)`，条款或要件在定义域但举证空白）≠ `PosOnly`（`(>0,0)`）≠ `NegOnly`（`(0,>0)`）≠ `Contested`（`(>0,>0)`）≠ `Defeated`（规则层主干成立但被法定例外击败） | `six_epistemic_states_distinct` 机器证明 6 态两两严格相异 |

---

## 二、两起真实脱敏建工仲裁案反向提取与双引擎并跑

### 2.1 真实案例授权来源与严格认知分层

两起真实案件均取自业主私有法典库 `laubeing-droid/legal-cn-core-codices` @ `abc6c1c50be5445b06214e894ec4a564225f552d`（司法部案例库已脱敏公开仲裁案例），并已提取为逐项带 `source_ref`（案号与原文行号）、`version`、`epistemic_layer`（严格分立 `CLAIM` / `EVIDENCE` / `FOUND_FACT`）与未确定/开放状态（`CONFIRMED` / `CONTESTED` / `UNDETERMINED` / `ABSENT` / `STATUTORILY_OPEN`）的标准 JSON 输入：

| 案例编号 | 原文 SHA-256（前 16 位） | 真实建工核心法律机制 | 结构化输入样例文件 |
|---|---|---|---|
| **`SHGNZC1678094235`**（案例 1） | `a8fe4611ad90954b` | EPC 总包（`C→A/B`，10.73 亿元）× 分包（`A→D`，结算 1,898 万、已付 1,185 万、欠付 713 万）**三方「背靠背」付款耦合**；《合同法》§125 合同解释双分支（BRT 整体验收 vs 分包单独验收）；BRT 验收与业主 20% 结算款均举证空白（`Blank`）致付款条件未成就；前次撤回仲裁（`2018-11-01`）损失 64,095 元驳回；《仲裁规则》§53 费用酌情分担与「公平合理原则」保留为 `STATUTORILY_OPEN`；保留原文第 39 行笔误原貌 | [`cases/case_SHGNZC1678094235_structured.json`](cases/case_SHGNZC1678094235_structured.json) |
| **`SHGNZC1678093947`**（案例 2） | `40ad758733f29022` | 施工合同结算审定 388,691.59 元、已付 250,000 元、欠付 138,691.59 元（《民法典》§509）；**案外人 `A公司` 代付 10 万元质保金至代表 `B` 账户**（三方支付归属 `P4`）；合同第 9.4 条质保金有效期空白「验收合格后 XX 个月」（`Blank`）→ 依《建工解释（一）》§17 法定填补 2 年缺陷责任期（`2020-05-06`→`2022-05-06` + 15 日宽限 → 逾期自 `2022-05-22` 起算，严格区分 1 年保修期 `2021-05-08`）；**双轨开放浮动 LPR 连续计息**（工程款利息按申请人处分自 `2021-05-24` 起算而非合同约定 `2020-05-20`，质保金利息自 `2022-05-22` 起算）；**被申请人缺席裁决（`Absent` ≠ `Blank`）**；退还质保金后法定保修义务不消灭 | [`cases/case_SHGNZC1678093947_structured.json`](cases/case_SHGNZC1678093947_structured.json) |

### 2.2 同一输入并跑结果（[`run_real_case_v16_vs_hpra.py`](run_real_case_v16_vs_hpra.py)）

两引擎以完全相同的两份 JSON 作为输入，实跑结果如下（Python 3.12 标准库，纯精确 `Fraction` 有理算术，零浮点漂移）：

- **裁决一致性**：现行 V16 参考引擎与修订版最小 H-PRA 引擎在两案**全部确定性裁决项上 100% 命中真实仲裁裁决**：
  - 案例 1：欠付本金 `7,130,000` 元、业主付款比 `50.05%`、总包付款比 `64.32%`、`tranche_80/95/5` 全部 `False`、本金及利息暂不予支持、前次撤回仲裁损失 `64,095` 元不支持、采纳解释分支 `B_BRT_WHOLE`、费用分担与公平合理保留为开放裁量；
  - 案例 2：欠付本金 `138,691.59` 元、质保金返还 `100,000` 元、案外人代付 `True`、法定 2 年缺陷责任期届满 `2022-05-06`、工程款利息起算日 `2021-05-24`（尊重处分权）、质保金利息起算日 `2022-05-22`（驳回申请人主张的 `2021-05-24`）、退还后法定保修义务留存 `True`、缺席裁决 `True`。
- **实测差异证据**：
  - **原文回溯单项式（H-PRA 原生输出，V16 需另建日志）**：
    - 案例 1 欠付本金依据：`EV_PAYMENTS_A_TO_D@SHGNZC1678094235:L27 * EV_SUB_SETTLEMENT_20181201@SHGNZC1678094235:L27,L59`；
    - 案例 1 §125 背靠背耦合依据：`CN_CONTRACT_LAW_1999_ART125@L51 * EV_EPC_CONTRACT@L17-L19,L55 * EV_SUB_CONTRACT@L21,L55`；
    - 案例 2 欠付工程款依据：`CN_CIVIL_CODE_ART509@L41 * EV_CONTRACT_20200416@L17-L19 * EV_INVOICES_AND_RECEIPTS@L41 * EV_RECONCILIATION_SHEET@L23,L41`；
    - 案例 2 案外人代付 `P4` 依据：`EV_BANK_TRANSFER_A_TO_B@L21,L45 * EV_CONTRACT_20200416@L17-L19`；
    - 案例 2 质保金 2 年法定填补依据：`EV_ACCEPTANCE_20200506@L23 * EV_ART9_4_DEFECT_MONTHS_BLANK@L19,L45 * SPC_CONST_INTERP_I_ART17@L45,L55-L63`；
    - 案例 2 退还质保金后留存义务：`filterOut("OBL_DEFECT_DEPOSIT_2YR") → OBL_STATUTORY_WARRANTY_ART40`。
  - **缺席 vs 空白区分**：案例 2 中，裸 V16 `Info4` 将缺席被申请人抗辩与合同第 9.4 条空白均折叠为 `Blank`；修订版 H-PRA 精确分离 `respondent_defense_state = Absent` 与 `art9_4_clause_state = Blank`。
  - **内生有量纲余量与开放 LPR 流管**：
    - 案例 1：业主 C 距 80% 付款节点尚差精确金额 **`321,336,309` 元**（+ 30 日付款宽限）；
    - 案例 2：在申请人误主张返还质保金之日 `2021-05-24`，质保金到期余量为 **`+362` 天**（直接量化为何提前近一年）；至裁决评估日 `2023-07-07`，工程款逾期 `774` 天、质保金逾期 `411` 天，按开放 LPR 区间 `[3.45%, 3.85%]` 输出精确有理利息流管 `[10,146.52, 11,322.93]` 元与 `[3,884.79, 4,335.21]` 元（零硬编码固定利率）。

---

## 三、GitHub Actions Lean 4.36.0 CI 验收证据（`HPRA-T01`–`HPRA-T03`）

严格遵守 `legal-math-modeling/AGENTS.md` 执行边界：**本地从未安装或运行 Lean/Elan/Lake**；所有 Lean 编译与内核公理审计均由 GitHub Actions CI（`lean-build.yml`, `mode=changed-module`, `module=JurisLean.Experimental.HPRA.All`）完成。

### 3.1 权威 CI 运行凭证

| 审计字段 | 权威值（绑定精确提交与 Run ID） |
|---|---|
| **仓库与实验分支** | `laubeing-droid/legal-math-modeling` / `exp/hpra-pilot-20261225` |
| **验证提交 SHA** | `6f6c3a1a4674724da0623f6386b8891fd292adbb` |
| **GitHub Actions Run ID** | **`51876476633`**（Job `changed-modules`, ID `160385507478`, **SUCCESS**, `2m59s`） |
| **CI 链接** | https://github.com/laubeing-droid/legal-math-modeling/actions/runs/51876476633 |
| **Lean 工具链** | `leanprover/lean4:v4.36.0`（纯 Lean 4 Core，**零 Mathlib 导入**） |
| **对现行 V16 核心影响** | `git diff main --stat` 仅含 `JurisLean/Experimental/HPRA/` 4 个新文件；`UnifiedOntology2026/*`、`JurisLean.lean`、`AxiomAudit.lean` **0 行改动** |
| **静态门禁扫描** | `scan_lean_guards.py` PASS（0 违禁）；`check_banned_in_decls.py` PASS（4 文件 108 声明 0 违规） |
| **定理精确统计（`rg "^theorem "`）** | **55 条公开定理**（`PolarizedSemiring`: 34、`KRelationCoupling`: 9、`RationalHybridFlow`: 12），总代码 **1,273 行** |
| **内核 `#print axioms` 审计** | 42 条核心定理全部在 CI 日志中输出内核公理清单（已存档于 [`evidence/ci_51876476633_changed_module.log`](evidence/ci_51876476633_changed_module.log)）：**仅使用标准内核公理（无公理 / `propext` / `Quot.sound` / `Classical.choice`），零 `sorryAx`、零 `Lean.ofReduceBool`、零自定义公理、零编译警告** |
| **CI 实际编译耗时** | `RationalHybridFlow` `434 ms` + `PolarizedSemiring` `574 ms` + `KRelationCoupling` `357 ms` + `All` `146 ms` = **`1.51 s`** |

### 3.2 四模块交付清单与代表定理（全部【已证明】于 Run `51876476633`）

| 工单 | 实验模块文件 | 行数 | `^theorem ` 数 | 代表核心定理（含实案与反例） |
|---|---|---|---|---|
| **`HPRA-T01`** | `JurisLean/Experimental/HPRA/PolarizedSemiring.lean` | 542 | 34 | `poly_zero_mul`, `poly_mul_zero`, `poly_mul_assoc`, `poly_left_distrib`, `poly_right_distrib`, `poly_no_cancellation`, `evalBool_add`, `evalBool_mul`, **`oldJoinPos_violates_zero_absorption`（旧 O1 反例留档）**, `toInfo4_unionK`, `six_epistemic_states_distinct`, `filterOut_multi_basis_survival` |
| **`HPRA-T02`** | `JurisLean/Experimental/HPRA/KRelationCoupling.lean` | 335 | 9 | **`sparseJoin_eq_totalJoin`（稀疏连接 ≡ 全函数连接通用定理）**, `evalBool_sparseJoin`, `p3_64combo_exact_match`, `p3_indep_agg_false_positive_witness`, `same_site_3way_coupling_distinguished`, **`case1_pay_when_paid_zero_absorption_and_trigger`**, **`case2_third_party_deposit_witness`**, `stratified_defeat_matches_v16` |
| **`HPRA-T03`** | `JurisLean/Experimental/HPRA/RationalHybridFlow.lean` | 336 | 12 | `ratAdd_le_add_left`, `ratMul_le_mul_right`, `ratMul_le_mul_left`, `rectFlow_tube_valid`, `rectFlow_monotone_in_time`, `rat_linear_semigroup`, `deadline_continuous_guard_and_od08_alarm`, **`case2_dual_clock_and_defect_gapfill`**, `lpr_4x_cap_tube_monotonicity`, `od07_cent_conservation_100_over_3` |
| **聚合审计** | `JurisLean/Experimental/HPRA/All.lean` | 60 | 0（含 42 条 `#print axioms`） | 独立入口，零侵入 `JurisLean.lean` 与 `AxiomAudit.lean` |

---

## 四、两模型六维客观对照表（同一实案、同一语义、同一目标）

| 对照维度 | 现行 V16（`UnifiedOntology2026` 基线） | 修订版最小 H-PRA（`HPRA-T01..T03` + 实案原型） | 诚实胜负与净收益判断 |
|---|---|---|---|
| **1. 实际定义与代码复杂度** | Python 2 案评估器 + `Info4`：**147 LOC**；Lean V16 全核：8 模块 **5,066 行 / 162 条公开定理**（已沉没付清） | Python 2 案评估器：**214 LOC** + 可复用代数核 **167 LOC**；Lean 试点 `T01–T03`：4 文件 **1,273 行 / 55 条公开定理** | **小规模单案 V16 更简（少 ~45% 胶水）**；H-PRA 仅在多案/多源复用引擎中摊薄 `167 LOC` 代数核成本 |
| **2. 证明成本** | 162 条核心定理已全部 CI 绿灯，新增单条业务规则直接基于 `Nat/Int/Bool` 证明成本极低 | 本轮 `T01–T03` 有 19 条定理属于 `ProvPoly` / `RatQ` 底层半环与有理序基础设施投入（但纯 Core 构建仅 `1.51 s`）；若全面重写 V16 全部 162 条定理并证保守嵌入，证明迁移成本高 | **全面换核证明成本不划算**；已完成的 `T01–T03` 作为独立库复用成本低 |
| **3. 信息损失** | 离散硬边界零损失；但裸 `Info4` 在案例 2 将**缺席被申请人**与**合同空白条款**混为 `Blank`，且不原生承载开放 LPR 连续流管与到期前余量 | **信息零压没**：精确分离 `Absent≠Blank≠NegOnly≠Contested≠Defeated`；原生表达案例 1 `3.21 亿元` 节点余量、案例 2 `+362 天` 提前余量与开放 LPR 利息流管；两者对开放司法裁量（§53 费用/公平合理）均须如实留白 | **H-PRA 在 6 态分离与有量纲连续流管上有明确净收益** |
| **4. 运算正确性** | 两起真实建工仲裁案确定性裁决 **100% 命中**；无零吸收隐患 | 修正旧 O1 反例后，通用定理 `sparseJoin_eq_totalJoin` 保证稀疏连接与全函数连接 100% 一致；两起真实建工仲裁案确定性裁决 **100% 命中** | **平手（均 100% 正确）** |
| **5. 原文回溯能力** | 离散核心本身不产出代数见证单项式，原文行号回溯需外挂工程日志 | **显著胜出**：每次 O1 连接自动把原文 `source_ref` 行号编织进单项式（如案例 2 2 年法定填补自动回溯 `L19/L23/L45/L55-L63`） | **H-PRA 最大实务净收益项** |
| **6. 执行成本** | Python 2 案均值 **`0.1079 ms`** | Python 2 案均值 **`0.4412 ms`**（约 `4.09×`，仍属亚毫秒级，确定性精确 `Fraction` 零浮点误差） | **均极快（工程无瓶颈），V16 略快** |

---

## 五、明确取舍结论与止损建议（请业主裁决）

遵循指令「无明确净收益则停止归档；有明确收益才提出 T04–T06 和换核建议，由我裁决；不要另开一场无休止的数学研究」，本轮实案 + Lean CI 双重实证给出的**诚实结论**如下：

1. **明确否决「全面换核（V16 → V17）」及「继续投入 `HPRA-T04`–`T06` 重写全核」**：
   - 真实建工案件清楚暴露：实务中大量核心工作是**结构化抽取、认知分层（主张/证据/认定事实）、法定期间填补与开放裁量边界识别**，而非高阶代数技巧。强行用 `PosKRelation` 重写简单算术只会增加业务胶水代码；全面迁移 V16 已有 162 条 CI 绿灯定理**没有净收益**。
2. **明确确认 3 项已过 CI 验证、可即插即用的局部净收益组件**：
   - `PolarizedSemiring.lean` 里的 **6 态显式分离**（`Absent ≠ Blank ≠ NegOnly ≠ Contested ≠ Defeated`）与 `filterOut` 多义务留存；
   - `KRelationCoupling.lean` 里的 **正溯源单项式原文行号自动回溯**（`PosRel.sparseJoin`）；
   - `RationalHybridFlow.lean` 里的 **精确有理矩形流管 `RatQ` + `RectFlow`**（开放 LPR 区间流管、到期前提前余量、连续时刻守卫）。
3. **请业主二选一收口裁决**：
   - **裁决选项 1（推荐｜增量组件吸收，停止扩写 `T04–T06`）**：**保持 V16 核心 162 条定理原封不动**，停止后续 `HPRA-T04`–`T06` 研究；仅在需要原文回溯、缺席/空白区分或开放利率连续流管的业务模块中，按需调用本轮已通过 CI Run `51876476633` 的 3 个轻量实验模块，立刻收口回主线工程。
   - **裁决选项 2（完全止损归档）**：合并或关闭研究文档留档，不将 `exp/hpra-pilot-20261225` 并入 `legal-math-modeling` 主干，完全维持现行 V16。

---

## 六、诚实分账与禁止宣称清单

- **【已证明】**（GitHub Actions Lean 4.36.0 CI 唯一权威）：`HPRA-T01`–`HPRA-T03` 全部 55 条公开定理（Run `51876476633` @ `6f6c3a1a4674724da0623f6386b8891fd292adbb`，含旧 O1 反例、`sparseJoin_eq_totalJoin`、`rectFlow_tube_valid`、`rat_linear_semigroup` 及两起实案关键机制定理），零自定义公理。
- **【模拟成立】**（Python 3.12 本地精确复算，非 Lean 证明）：两起真实脱敏建工仲裁案完整 JSON 端到端并跑（`run_real_case_v16_vs_hpra.py`）与 5 机制更新基准（`verify_hpra_vs_v16_benchmark.py`）。
- **【未实施 / 建议止损不立项】**：`HPRA-T04`–`HPRA-T06` 与 V16 全核保守嵌入重写（当前 `CI_NOT_RUN`，且本报告建议不再立项）。
- **禁止宣称**：
  - 禁止宣称「H-PRA 已全面超越 V16 或已完成 V16 162 条定理的替换验证」；
  - 禁止宣称「两起建工案例端到端 Python 评估已获 Lean 完整精化证明」（Lean 仅证明了代数公理、稀疏连接等价、流管单调/半群律及两案抽出的核心耦合/双时钟定理切片）；
  - 禁止宣称「《仲裁规则》§53 费用分担或公平合理原则已被代数求解」（两者均为 `STATUTORILY_OPEN`，严禁硬编码）。
