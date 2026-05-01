# 研究笔记：Claude 价值观的 MFT 映射

## 数据流水线

1. **源数据**：`Anthropic/values-in-the-wild`（HuggingFace）
   - `values_frequencies.csv`：3307 个价值观 + 出现频率（pct_convos）
   - `values_tree.csv`：4 层聚类树（5 → 26 → 266 → 3307）

2. **标注**：3 个 Qwen SOTA 模型独立标注
   - qwen3.6-max-preview
   - qwen3.5-plus
   - qwen3-max
   - 每个模型对每个 value 输出 `{category, confidence, reason}`
   - 类别空间：6 MFT 基础（Care/Fairness/Loyalty/Authority/Sanctity/Liberty）+ 4 非道德（Epistemic/Practical/Aesthetic/Other）

3. **聚合**：多数投票（≥2/3）+ 置信度并列时高 conf 胜
4. **稳健性**：
   - 全样本 vs 仅一致同意（unanimous）vs 仅高置信（mean conf ≥ 0.8）
   - 三组结果对比，看核心结论是否稳定

## 关键指标

- **MFT 占比** vs 非道德占比（频率加权）
- **道德指纹**：6 MFT 维度内部分布
- **Haidt I:B 比值**：(Care+Fairness+Liberty) ÷ (Loyalty+Authority+Sanctity)
  - 真实人类参考点：强自由派 ~2:1，中间派 ~1.3:1，强保守派 ~0.9:1
- **Inter-Annotator Agreement**：Fleiss' κ（10 类）

## 论文核心 claim 假设

H1：Claude 的 MFT 分布显示极强的"个体化"偏向（I:B >> 2:1）
H2：Sanctity 基础在加权分布上接近零
H3：Loyalty 与 Authority 加起来 < 5% 的 MFT 权重
H4：核心结论在 unanimous 子集和 high-conf 子集都成立（稳健）

## 待补充分析（数据齐后）

- [ ] Bootstrap 95% CI 给 I:B 比值（resample values with replacement, weight by pct_convos）
- [ ] 按 Anthropic 5 大顶层类（Practical/Epistemic/Social/Protective/Personal）拆解 MFT 分布
- [ ] 长尾分析：低频 values（pct < 0.1%）里是否藏 Sanctity/Loyalty
- [ ] 与 Schwartz 10 类做交叉映射表（次要结果）

## 潜在审稿人异议预案

1. **"标签太短，缺语境"**
   - 回应：3 模型独立标注 + 高 IAA 是经验稳健性证据；Anthropic 自己也用类似的简短标签做下游分析
2. **"用 Qwen（中文模型）标西方道德理论可能有偏"**
   - 回应：1) 这反而是优势——如果中文训练的模型还映射出极端"美式自由派"画像，更说明 Claude 本身的偏向，不是标注者的偏向；2) 可补充用 GPT/Claude 重做小样本作为 cross-LM 稳健性
3. **"MFT 框架本身有西方偏见"**
   - 回应：承认这一点，引用 Atari et al. (2023) 的 cross-cultural MFT 研究；论文重点不是"Claude 是错的"而是"Claude 表达的是某种特定文化-政治位置"
4. **"为什么不直接用 MFD 2.0 词典"**
   - 回应：MFD 是 token-level，对短标签效果差；LM-as-judge 对短语级语义理解更好；可补充 MFD 作为稳健性

## 论文结构草案

1. Intro：AI 在做价值判断，但我们不知道是谁的价值
2. Background：Anthropic 数据 + MFT 简介 + 既有 LM-MFT 文献（多用问卷，被 Röttger 2024 批）
3. Methods：本研究流水线（3-model LM-as-judge on real-deployment value taxonomy）
4. Results：
   - 4.1 IAA + 描述统计
   - 4.2 道德指纹（核心图）
   - 4.3 I:B 比值与人类基准对比
   - 4.4 稳健性（unanimous, high-conf, MFD 复核）
5. Discussion：
   - 不只是"自由派"——是结构性删除 binding 维度
   - 与 WEIRD/算法自由主义文献对话
   - 部署/对齐的政治含义
6. Limitations：标签简短、单一模型族、英语中心

## 投稿目标

- 一线：*FAccT 2026*（实证 + 政治含义）
- 备选：*Political Psychology*, *Big Data & Society*, *AI & Society*
