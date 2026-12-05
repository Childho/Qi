# 工作流手册 — skills 使用心得

> 我对所收录 skills 的用法沉淀，供未来的我和执行安装的 AI 参考。清单见 `third-party.md`；每个技能是干什么的、什么时候用，见 `docs/skills-guide.md`。这里只讲技能之间怎么串起来用，下面两块都会画进资产面板的「技能速查」板块。

## Matt Skills 主流程（八步）

1. **初始化**：`setup-matt-pocock-skills`
2. **明确需求**：`grill-me` / `grill-with-docs`
3. **写清楚文档**：`to-spec`（小项目可在此步完成后直接 `implement`）
4. **拆解步骤**：`to-tickets`（中大型开发）
5. **做出来**：`implement`
6. **验证行为**：`tdd`
7. **验收质量**：`code-review`
8. **找根因**：`diagnosing-bugs`（出问题时）

`ask-matt`：Skill 路由器，不知道下一步干什么时就问它。

## 场景 × 推荐 Flow

| 场景 | 推荐 Flow |
|---|---|
| 小功能 | grill-with-docs → implement |
| 中型功能 | grill-with-docs → to-spec → to-tickets → implement |
| UI 不确定 | grill-with-docs → prototype → grill-with-docs → to-spec → implement |
| 大型项目 | wayfinder → to-spec → to-tickets → implement |
| Bug | diagnosing-bugs → code-review |
| API 技术不确定 | research → grill-with-docs → to-spec |
| 老项目越来越乱 | improve-codebase-architecture → grill-with-docs → to-spec → implement |
| 外部 Issue | triage → implement |
| 做界面设计 | frontend-design → design-taste-frontend → hallmark |
