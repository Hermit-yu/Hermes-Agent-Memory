# 阶段报告 — Phase 3 知识与个人理解能力建设

生成: 2026-12-03 03:52 (+08:00)

## 阶段目标
让 Hermes 真正理解用户和项目：User Profile、项目知识库、决策记录、经验库、检索规范、上下文组装策略、反馈分析机制

## 已经完成（全部有实测证据）
| 产物 | 路径 | 实测证据 |
|------|------|---------|
| 用户长期档案 | knowledge/user-profile/user-profile.json | 从 USER.md/MEMORY.md/SOUL.md 提取，全部注明来源；JSON 校验通过 |
| 项目知识库 | knowledge/projects/projects.json | 5 个项目（HEF/YUNSU/HORIZON/NETOPT139/YUNTONG），事实来自 MEMORY 真实记录 |
| 决策记录 | knowledge/decisions/decision-records.md | 7 条已确认决策（D-001~D-007）+ 1 条待确认（D-008），每条标注 事实/推断 与来源 |
| 经验库 | knowledge/experiences/experience-library.json | 6 条经验（EXP-001~006），含 本次执行真实踩坑（EXP-006 terminal heredoc 126），每条含 适用/不适用条件 |
| 检索与上下文组装器 | knowledge/retrieval.py | 5 子命令全部实测：search "ufw" 命中 EXP-002+档案；assemble(task=网络调优, project=YUNSU) 命中 EXP-004+NETOPT139，token 估算 347；maintain 扫描 0 过期/0 矛盾/0 重复；projects --id YUNSU 正常 |
| 反馈分类与路由 | knowledge/feedback/feedback_log.py | add/list/route 实测：preference→user-profile(需确认)、correction→按内容路由、temp_context→仅记录不永久化（符合 §16.3） |

## 上下文组装策略（大纲 §7.2.5 的落地）
1. 默认只取 user_profile_minimal（user/work_style/boundaries/technical_preferences 四块），不整包塞
2. 按 --project 附加对应项目知识
3. 按任务词做关键词检索，取 top-6 相关经验/决策
4. 输出 token_estimate 供成本评估（G4）
5. maintain 定期扫 过期/矛盾/重复，**只报告不自动删**（铁律：不得未经授权删除重要记忆）

## 未完成（诚实标注）
- 语义检索（embedding）未实现，当前为关键词+相关度打分。原因：本机无现成 embedding 服务接入，引入向量库属新增基础设施，按 §18.1/18.2 防膨胀原则先不做；后续按需评估
- D-008（HEF 是否随 git-sync 推送 GitHub）仍待哥哥确认

## 是否影响原有系统
否。全部产物在 hermes-evolution/knowledge/ 内；未改 MEMORY.md/USER.md/SOUL.md（它们是权威源，本阶段只做提取映射，未回写）

## 阶段验收结论
**通过** — 大纲 Phase 3 七项任务中 6 项有可运行落地物（检索规范=检索器本身），语义检索项已按防膨胀原则显式搁置并说明理由
