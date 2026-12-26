# H-PRA 三项轻量候选能力与现行 V16 对标核查及主仓施工票清单

> **定稿日期**：2026-12-25（依业主终审批准收官指令定稿）  
> **总规格入口**：[`legal-math-theory-foundations#76`](https://github.com/laubeing-droid/legal-math-theory-foundations/issues/76)（《研究｜自然语言案卷到可运算案件对象：基本法理要素、输入契约与独立抽取验收》）。先在 `#76` 确定普适法律要素、数学语义及原始自然语言输入契约，再按需落实 `#159`、`#160` 两张组件票。  
> **红线声明**：现行 V16 核心（`UnifiedOntology2026/*` 8 模块 162 条公开定理）保持原样；`HPRA-T04`–`T06` 正式取消；不启动 V17 换核工程；证明仓草稿 PR #158 维持隔离草稿，不并入主仓；**严禁把缺席、文本未载、合同真实空白、域外以及证据反向强行归并成单一状态**。

---

## 一、三项轻量候选能力 vs 现行 V16 逐项对标表（优先复用原则）

| 候选轻量能力 | 现行 V16 / 主仓既有机制（核查源码与开放工单） | 三起实案（2 建工仲裁 + 1 最高法盲测）实证净收益 | 最终处置 |
|---|---|---|---|
| **能力 1：原文证据溯源**（`ProvPoly` $\mathbb{B}[X]$ + `PosRel.sparseJoin`） | `InputDerived.lean` 已有单条 `DocRecord`（`docId`、`ver`）；`V16UnifiedKernel.lean` 已有 `equiJoin`（元组连接，不携带幂等无抵消见证单项式）与 `WitnessedStep`；理论仓有研究议题 `#61` 与总规格入口 `#76`，但证明仓尚无跨连接原文行号回溯工程票 | **明确可测净收益**：三起实案均自动输出精确到原文行号的见证单项式；修复硬编码后，正变体（Mut-1）实出新证据单项式，反变体（Mut-2 删第三方转账）严格产出 `[]` 零幻觉见证；Lean CI Run `51876476633` 已证 `sparseJoin_eq_totalJoin` | **主仓开立独立施工票**：[`legal-math-modeling#159`](https://github.com/laubeing-droid/legal-math-modeling/issues/159)（以 `#76` 为总规格入口，复用 `DocRecord.docId`/`ver`，不改 V16 核心） |
| **能力 2：入口状态细化区分契约**（缺席 / 文本未载 / 合同真实空白 / 域外 / 证据反向 / 争议 / 击败） | `InputDerived.lean` **已有 `Info4`**（`blank/posOnly/negOnly/contested`）与 `Val5`，`V16UnifiedKernel.lean` **已有 `evalGeneralWithException`**（`TriVal`）及 `Option`；但自然语言抽取入口层缺乏把**缺席、文本未载、合同真实空白、域外、证据反向、争议与规则击败**严格区分且携带 `Option CurrencyCode` 的统一契约 | **小而明确的实务净收益（以复用为主）**：案例 2（缺席裁决 vs 合同第 9.4 条 `XX 个月` 真实空白）与最高法盲测案（单币种字段名接口瑕疵 + 公开摘要原文未载条款文本）均暴露入口状态与币种契约缺口（*注：风电案未载金额与解除诉请属原文信息不足，非抽取失败*） | **主仓开立轻量复用施工票**：[`legal-math-modeling#160`](https://github.com/laubeing-droid/legal-math-modeling/issues/160)（以 `#76` 为总规格入口，复用 V16 `Info4` + `evalGeneralWithException`，严禁强行归并状态，不改 V16 核心） |
| **能力 3：确有需求时使用精确有理连续计算**（`RatQ` + `RectFlow`） | 证明仓 **已有 `#151`**（规约层精确有理数 $\mathbb{Q}_{\ge 0}$ 水位/比例清偿 + `OD-07` 分位守恒）与 **`#150`**（多时钟期限状态机 + `OD-08` 警铃） | **与 `#150/#151` 高度重复**：三起实案中仅案例 2 开放浮动 LPR 区间真正用到 `RectFlow`，案例 1 与最高法盲测案均无连续流需求 | **直接归档，不开新施工票**（仅在 `#151` 遇到开放浮动利率区间计算需求时，按需参考草稿 PR #158 中 `RationalHybridFlow.lean` 的 `RectFlow` 片段） |

---

## 二、已开立主仓施工票索引（共 2 张，均受 `#76` 总规格统领、零改动 V16 核心）

### 票 1：`legal-math-modeling#159` — 原文证据溯源组件
- **链接**：https://github.com/laubeing-droid/legal-math-modeling/issues/159
- **上位总规格入口**：[`legal-math-theory-foundations#76`](https://github.com/laubeing-droid/legal-math-theory-foundations/issues/76)（先完成 `#76` 普适法律要素与输入契约定义，再按需落实本组件）。
- **核心接口**：隔离模块 `JurisLean/Ingestion/SourceProvenanceBridge.lean`，复用 `DocRecord.docId`/`ver` 作为 `ProvPoly`（$\mathbb{B}[X]$）原子，`PosRel.sparseJoin` 仅作用于正半环，`traceAnchors` 投影原文精确行号与版本。
- **既有证据**：CI Run `51876476633` @ `6f6c3a1a`（`PolarizedSemiring.lean` + `KRelationCoupling.lean` 43 定理，0 自定义公理）+ `run_real_case_v16_vs_hpra.py` 变体 Mut-1/Mut-2 + `run_holdout_spc_wind_blind.py`。
- **证明义务**：保持 `ProvPoly` 交换幂等半环与零吸收律、`oldJoinPos_violates_zero_absorption` 反例回归、`sparseJoin_eq_totalJoin`、`evalBool_sparseJoin`、输入原子闭合（防 `Cell` 预填）。
- **最小验收用例**：Mut-1 注入 BRT 验收+业主 20% 付款后关卡翻转且实出新证据单项式；Mut-2 删除第三方转账证据后 `P4` 输出 `[]` 零幻觉；最高法风电盲测案产出双因单项式。
- **不改变旧模型条件**：`UnifiedOntology2026/*` 0 行修改；`JurisLean.lean` 与 `AxiomAudit.lean` 未经独立验收与业主批准不接入；绝不放松门禁或将 PR #158 直接并入生产根。

### 票 2：`legal-math-modeling#160` — 入口状态区分与币种契约
- **链接**：https://github.com/laubeing-droid/legal-math-modeling/issues/160
- **上位总规格入口**：[`legal-math-theory-foundations#76`](https://github.com/laubeing-droid/legal-math-theory-foundations/issues/76)（先完成 `#76` 普适法律要素与输入契约定义，再按需落实本组件）。
- **核心接口与红线**：隔离模块 `JurisLean/Ingestion/EpistemicStateContract.lean`，**直接复用** `UnifiedOntology2026.InputDerived.Info4` 与 `V16UnifiedKernel.evalGeneralWithException`，**严禁把缺席（`AbsentParty`）、文本未载（`UnmentionedInText`）、合同真实空白（`ContractualBlank`）、域外（`OutOfJurisdiction`）以及证据反向（`NegOnly`）强行归并成单一状态**（亦不得照搬试点版中将「缺席」与「文本未载」共置于同一 `absent` 标签的简化枚举）；金额/数量槽位显式携带 `Option CurrencyCode` 与 `EpistemicLayer`（`claim | evidence | foundFact`）。
- **既有证据**：CI Run `51876476633` @ `6f6c3a1a`（`six_epistemic_states_distinct`、`toInfo4_unionK`、`stratified_defeat_matches_v16`）+ 案例 2（Mut-4）与最高法盲测案单币种字段接口教训（*注：风电案公开摘要未载金额与解除诉请系原文信息不足，独立标注而不算作抽取失败*）。
- **证明义务**：五类缺失/反向状态及 `PosOnly`/`Contested`/`Defeated` 两两严格相异；遗忘投影向后兼容 V16 `Info4`；`Defeated` 精确等价于主干 `posOnly` ∧ 法定例外 `posOnly`。
- **最小验收用例**：案例 2 缺席方（`AbsentParty`）≠ 合同真实空白（`ContractualBlank`）且 Mut-4 出庭反证翻转为 `NegOnly`；最高法风电案中文本未载条款（`UnmentionedInText`）≠ 域外事项（`OutOfJurisdiction`）≠ 金额空白，且多币种槽位支持 `USD` 与 `CNY` 并存；规则层击败对照。
- **不改变旧模型条件**：`InputDerived.lean` 与 `V16UnifiedKernel.lean` 0 行修改；162 条既有公开定理保持原样；不硬编码开放概念、不强制转人工。

---

## 三、归档不扩展示项清单
1. **`HPRA-T04`–`T06` 与 V17 换核工程**：正式取消，归档止损。
2. **能力 3（`RatQ` + `RectFlow` 独立开票）**：与既有 `#150/#151` 高度重复，不开新票；`RationalHybridFlow.lean` 留存于草稿 PR #158 及私有归档库备查，仅在确需开放浮动利率区间计算时按需引用。
3. **算术张量几何与高阶数论（PR #75 第一篇研究）**：继续维持「不进 V16 核心、仅作技术储备」归档结论。
