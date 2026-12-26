# H-PRA 小范围实案试点（修订版路线 A）与 Lean CI 验收报告

> **任务性质**：按业主修订版路线 A 施工指令开展的独立小范围验证（**零修改现行 V16 核心 8 模块与 162 条定理**）。  
> **交付与定稿日期**：2026-12-25（已按业主终审裁决「修正版选项 1」修订定稿）  
> **终审裁决结论（业主已批示收口）**：
> 1. **现行 V16 核心保持不动，`HPRA-T04`–`T06` 正式取消**：实案反向验证与 Lean CI 证明，全面换核（V16 → V17）没有净收益，不再立项或推进 `T04`–`T06` 重写工程。
> 2. **研究成果先归档，三组件不直接并入 V16，改为「分别验证、按需吸收」**：
>    - **组件一（原文证据回溯：`ProvPoly` + `PosRel.sparseJoin`）** 与 **组件二（缺席与信息空白区分：`Epistemic6`：`Absent ≠ Blank ≠ PosOnly ≠ NegOnly ≠ Contested ≠ Defeated`）**：**不直接并入 V16 核心**，而是分别做独立实务验证、按需吸收，**直接服务于「自然语言案件 → 可运算表达式」抽取与结构化链路**；
>    - **组件三（精确有理流管：`RatQ` + `RectFlow`）**：**仅在确有需要的计算场景使用**（如开放浮动 LPR 利息流管、连续期限余量核算），不泛化进入通用核心。
> 3. **仓库处置定案**：
>    - `legal-math-theory-foundations` **PR #75** 作为研究成果留档（含本修订版验收报告、两起实案输入样例、对照脚本与 CI 原始日志）；
>    - `legal-math-modeling` **PR #158**（分支 `exp/hpra-pilot-20261225` @ `6f6c3a1a`，CI Run `51876476633` 绿灯，55 条公开定理，0 自定义公理）**暂保留草稿，不并入主仓**。
> 4. **基础修正与实证闭环**：旧 O1 零吸收反例已机器留档（`oldJoinPos_violates_zero_absorption`）并由双层分离架构修正（`sparseJoin_eq_totalJoin`）；两起真实脱敏建工仲裁案（`SHGNZC1678094235`、`SHGNZC1678093947`）同输入并跑现行 V16 与最小 H-PRA，确定性裁决项 100% 命中真实仲裁裁决。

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

### 2.2 实案纠偏：旧脚本硬编码缺陷揭露与 4 组正/反事实变体测试（明确实际通过与失败）

在终审复核中，我们**明确发现并公开记录**初版 `run_real_case_v16_vs_hpra.py` 存在 2 处不可接受的硬编码缺陷（**初版 FAIL**）：
1. **缺陷 1（案例 1 空白关系硬编码）**：初版将 `r_brt_accept` 与 `r_c_20pct` 直接初始化为空表，导致即使输入 JSON 注入真实肯定验收与付款证据，付款关卡也不会翻转；
2. **缺陷 2（案例 2 第三方转账见证硬编码）**：初版直接对 `r_p4` 写入 `EV_BANK_TRANSFER_A_TO_B`，未检查该证据是否实际存在于输入 JSON 中，导致删除该证据时仍会凭空产出幻觉见证。

**修复与变体实测（终版 PASS，见 [`run_real_case_v16_vs_hpra.py`](run_real_case_v16_vs_hpra.py) 与 [`evidence/real_case_v16_vs_hpra_output.json`](evidence/real_case_v16_vs_hpra_output.json)）**：
- 现已改为 **100% 由结构化 JSON 动态构建全部关系表、证据通道、法源与见证原子**；
- 原案并跑：V16（`132 LOC`, `0.1437 ms`）与 H-PRA（`220 LOC` + `167 LOC` 代数核, `0.4488 ms`）在两起仲裁案全部确定性裁决项上 **100% 命中真实仲裁裁决**；
- **4 组正/反事实变体测试全绿（4/4 PASS）**：
  - **Mut-1（案例 1 正变体）**：输入注入肯定 BRT 验收（`EV_MUT_BRT_ACCEPTED`）与业主 20% 付款（`EV_MUT_OWNER_C_20PCT_PAID`）后，V16 与 H-PRA 付款关卡同步由 `False` 翻转为 **`True`**，H-PRA 实出含两项新证据行号的 4 原子见证单项式；
  - **Mut-2（案例 2 反变体）**：删除第三方转账证据 `EV_BANK_TRANSFER_A_TO_B` 后，两引擎 `P4` 同步翻转为 **`False`**、质保金返还归 **`0`**，H-PRA 见证严格为 **`[]`（零幻觉见证）**；
  - **Mut-3（案例 2 填补空白条款）**：将第 9.4 条填为 `12` 个月后，两引擎到期日同步由 `2022-05-06` 前移至 **`2021-05-06`**、逾期起算日由 `2022-05-22` 前移至 **`2021-05-22`**；
  - **Mut-4（案例 2 程序变体）**：被申请人出庭并提交反证后，H-PRA 状态由 **`Absent`** 精确翻转为 **`NegOnly`**。

### 2.3 留出盲测：最高法公开建工案例（遮蔽裁判结果 → 自然语言抽取 → 揭盲三类归因）

- **盲测案例**：`江苏某建设集团有限公司诉贵阳某勘测设计研究院有限公司风电机组建设工程合同纠纷案`（`laubeing-droid/legal-cn-core-codices @ abc6c1c5`，`source_sha256: 99a1f3525c2ffba8443891a7512bde8dca5a8861563a0571476723469d8f721f`，`OFFICIAL_CONTENT_VERIFIED_DERIVED`）。
- **严格遮蔽规程**：先屏蔽第 19–26 行（`## 裁判结果` 与 `## 典型意义`），**仅读取第 1–18 行 `## 基本案情`**，提取结构化输入 [`cases/case_SPC_WIND_2026_masked_facts.json`](cases/case_SPC_WIND_2026_masked_facts.json)，运行 [`run_holdout_spc_wind_blind.py`](run_holdout_spc_wind_blind.py) 并冻结盲测输出 [`evidence/holdout_spc_wind_blind_output.json`](evidence/holdout_spc_wind_blind_output.json) 后，**方才揭盲第 19–26 行**（贵州高院 2024 年 8 月二审判决：确认合同解除，改判支付工程款约 600 万美元及利息、赔偿停窝工损失人民币 112.5 万元，并在嘉莱保底剩余 6 台合理利润基础上酌定按德农未完成 20 台安装单价一定比例补偿）。
- **揭盲后严格四类归因（纠偏定稿：严禁把揭盲后才出现的信息倒推算作抽取失败）**：

| 归因类别 | 盲测实况与诚实评定（V16 vs H-PRA 同输入对照） |
|---|---|
| **① 接口 / 模板设计问题（真实暴露 1 项接口瑕疵）** | **接口瑕疵-1（单币种字段名预设）**：盲测输入 JSON 将缺失金额字段预设命名为单币种 `*_cny`（默认单一人民币），未为跨境案件预留显式 `Option CurrencyCode` 多币种槽位——确属输入接口设计问题，已纳入 `#76` 总契约与 `#160` 整改。 |
| **② 原文信息不足（独立标注，非抽取失败！）** | 被遮蔽的 `L1–L18` 公开 250 字《基本案情》原文**既未给出美元或人民币具体金额，也未明文列出「确认合同解除」的具体诉请，亦未载明合同风险分配条款全文与具体停工起止日期**。600 万美元、112.5 万元与一审确认合同解除均仅在揭盲后的 `L21`《裁判结果》中出现；**不能因揭盲后才出现的信息就倒推认定抽取遗漏**。盲测对其保持未知/未载而不编造数字，属于正确拒答；**对 `L1–L18` 明文载明要素的抽取失败数为 `0` 项**。 |
| **③ 数学计算错误（0 项错误，PASS）** | **0 项计算错误**：V16 与 H-PRA 均精确算出德农已完成 `8/28 (2/7)`、未完成 **`20` 台**，嘉莱保底已完成 `6/12 (1/2)`、未完成 **`6` 台**，总完成 `14/40 (7/20)`、总未完成 `26` 台，与二审区分「嘉莱保底剩余量」和「德农未完成 20 台」完全吻合。 |
| **④ 开放法律判断（正确保持开放，未硬编码/未切离散梯度/未强制转人工）** | ① 德农未完成 20 台「按安装单价一定比例酌定补偿」（一二审改判核心分歧）；② 不可抗力与发包人原因交织下的停窝工分担比例；③ 跨境工程「遵守国际商事规则合理分配风险」。两引擎均拒绝伪造固定比例，完整保留 3 条竞争分支；同时**精确有理流管在本案完全派不上用场**，直接验证了其「仅在确有需要场景使用」的边界。<br>*状态细化警示*：试点脚本将「文本未载（`L17` 未附合同条款全文）」与案例 2 的「当事人缺席」均落入了实验 `Epistemic6.absent`；后续在 `#76` 与 `#160` 中**严禁把缺席、文本未载、合同真实空白、域外以及证据反向强行归并成单一状态**。 |

---

## 三、GitHub Actions Lean 4.36.0 CI 验收证据（`HPRA-T01`–`HPRA-T03`）

严格遵守 `legal-math-modeling/AGENTS.md` 执行边界：**本地从未安装或运行 Lean/Elan/Lake**；所有 Lean 编译与内核公理审计均由 GitHub Actions CI（`lean-build.yml`, `mode=changed-module`, `module=JurisLean.Experimental.HPRA.All`）完成。

### 3.1 权威 CI 运行凭证

| 审计字段 | 权威值（绑定精确提交与 Run ID） |
|---|---|
| **仓库与实验分支** | `laubeing-droid/legal-math-modeling` / `exp/hpra-pilot-20261225`（隔离草稿 PR #158，**不并主仓、不接生产根**） |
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

## 四、两模型六维客观对照表（三起真实建工案总账）

| 对照维度 | 现行 V16（`UnifiedOntology2026` 基线） | 修订版最小 H-PRA（脱硬编码实案原型 + `T01..T03`） | 诚实胜负与净收益判断 |
|---|---|---|---|
| **1. 实际定义与代码复杂度** | Python 2 案评估器 + `Info4`：**132 LOC**；Lean V16 全核：8 模块 **5,066 行 / 162 条公开定理** | Python 2 案评估器：**220 LOC** + 代数核 **167 LOC**；Lean 试点 `T01–T03`：4 文件 **1,273 行 / 55 条公开定理** | **单案 V16 更简**；全面换核无净收益 |
| **2. 证明成本** | 162 条核心定理已全部 CI 绿灯，直接复用成本最低 | `T01–T03` 中 19 条属底层半环与有理序设施（纯 Core 构建 `1.51 s`）；重写 V16 全核成本高 | **不换核、优先复用 V16 既有定理** |
| **3. 信息损失** | 裸 `Info4` 将主体缺席、文本未载、合同真实空白均混同为 `Blank`；无原生 LPR 流管 | 试点版先分离了 `Absent` 与 `Blank`，但仍把「缺席」与「文本未载」共置于 `Absent`——后续须在 `#76` / `#160` 彻底细分五类状态；案例 2 原生输出 LPR 流管与 `+362 天` 余量，风电盲测案证实有理流管非通用刚需 | **仅在入口状态细化与特定连续场景有净收益** |
| **4. 运算正确性** | 两仲裁案 100% 命中 + 4 变体全过 + 最高法盲测 0 数学错 | 修正旧 O1 反例与 2 处脚本硬编码后，两仲裁案 100% 命中 + 4 变体全过（0 幻觉见证）+ 最高法盲测 0 数学错 | **平手（均 100% 正确）** |
| **5. 原文回溯能力** | 仅有单条 `DocRecord`，跨连接需外挂工程日志 | 跨多跳等值连接自动输出指向原文行号的见证单项式（三案均验证通过） | **H-PRA 最大可测净收益（已开 `#159`）** |
| **6. 执行成本** | 2 案均值 `0.1437 ms`；盲测 `0.0189 ms` | 2 案均值 `0.4488 ms`（`3.12×`）；盲测 `0.3217 ms` | **均亚毫秒级，无瓶颈** |

---

## 五、终审裁决与收官处置总账（业主已批准收官）

完整对标与开票细节见 [`HPRA_候选能力对标与主仓施工票清单.md`](HPRA_候选能力对标与主仓施工票清单.md)：

1. **V16 核心不动，`HPRA-T04`–`T06` 正式取消**：`UnifiedOntology2026/*` 162 条定理保持原样，不启动 V17 换核工程。
2. **以理论仓 [`#76`](https://github.com/laubeing-droid/legal-math-theory-foundations/issues/76) 为总规格入口，再按需落实两张组件票**：
   - 先在 `#76`（《自然语言案卷到可运算案件对象：基本法理要素、输入契约与独立抽取验收》）确定普适法律要素、数学语义及原始自然语言输入契约；
   - **能力 1（原文证据溯源）** → 已开立 [`legal-math-modeling#159`](https://github.com/laubeing-droid/legal-math-modeling/issues/159)（复用 `DocRecord.docId/ver`，按 `#76` 总规格落地，不改 V16 核心）；
   - **能力 2（入口状态区分契约）** → 已开立 [`legal-math-modeling#160`](https://github.com/laubeing-droid/legal-math-modeling/issues/160)（复用 V16 `Info4` + `evalGeneralWithException` + `Option CurrencyCode`，按 `#76` 总规格落地，**红线：不得把缺席、文本未载、合同真实空白、域外以及证据反向强行归并成单一状态**，不改 V16 核心）；
   - **能力 3（精确有理连续流管）** → 与既有 `#150/#151` 高度重复，且最高法盲测证实非通用刚需 → **直接归档，不开新票**（仅在 `#151` 遇开放浮动利率场景时按需参考草稿 PR #158 中的 `RationalHybridFlow.lean`）。
3. **仓库归档与隔离定案**：
   - 理论仓 **PR #75** 与私有全球仓 **PR #1** 在最终归档校验通过后合入留档；
   - 证明仓 **PR #158** 维持**隔离草稿（Draft）**，**不并入 `main`、不接入 `JurisLean.lean` 生产根、不放松任何门禁**；
   - Google Drive 目录 `10_research_20261225_tensor_and_hpra` 全量同步并逐件 SHA-256 回读核验。

---

## 六、诚实分账与禁止宣称清单

- **【已证明（Lean 4.36.0 CI Run `51876476633`）】**：`HPRA-T01`–`T03` 55 条隔离实验定理（含 `oldJoinPos_violates_zero_absorption`、`sparseJoin_eq_totalJoin`、`six_epistemic_states_distinct`、`rectFlow_tube_valid` 及实案耦合/双时钟切片），0 自定义公理。
- **【模拟与变体/盲测实证（Python 3.12，非 Lean 证明）】**：2 起建工仲裁案 + 4/4 正反事实变体测试（脱硬编码 PASS）；最高法风电盲测案（对 `L1–L18` 明文要素 0 抽取失败、0 数学计算错；明确区分 1 项单币种字段接口瑕疵与若干原文信息不足项）。
- **【已暴露并记录的缺陷 / 边界】**：① 初版实案脚本 2 处硬编码（已修复并通过 4/4 变体回归）；② 风电案输入模板单币种 `*_cny` 接口瑕疵（已纳入 `#76`/`#160` 整改），而 600 万美元、112.5 万元与合同解除诉请系公开摘要 `L1–L18` 原文信息不足，独立标注而不算作抽取失败；③ 实验版 `Epistemic6` 将「缺席」与「文本未载」共置于 `absent`，须在 `#76`/`#160` 中严格拆分；④ 精确有理流管与 `#150/#151` 重叠且在风电盲测案无需求（已止损归档不开票）。
- **【已取消】**：`HPRA-T04`–`T06` 与 V17 换核工程。
- **禁止宣称**：
  - 禁止宣称「三个组件已并入 V16 主仓」或「PR #158 已通过全量主仓生产根 CI」（仅通过隔离模块 CI Run `51876476633`，且维持草稿不接入生产根）；
  - 禁止把公开案例原文信息不足倒推归咎为抽取失败，或把缺席、文本未载、合同真实空白、域外与证据反向强行归并成单一状态；
  - 禁止宣称「开放法律判断（§53 费用、公平合理、德农 20 台酌定补偿比例）已被代数求解」。
