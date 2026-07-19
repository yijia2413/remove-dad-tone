# Rewrite Patterns / 改写模式

下面的例子用于判断上下文，不是替换词典。每个模式都给出反例、可行改法和应保留的误报样例。改写只能使用原文已有的信息；例子里的具体值只属于例子。

导航：1–3 处理训话、抽象和对比壳；4–6 处理开头、讲义腔和结构；7–10 处理内容保真、术语、收尾和聊天残留；最后按体裁路由。

<!-- remove-dad-tone:protect-start -->

## 1. 训话改成条件和机制

| 有问题 | 可以这样改 | 不要误改 |
| --- | --- | --- |
| 接口出现不兼容变更时，大家必须高度重视：CI 要阻断合并，负责人要补迁移说明和回滚版本。 | 接口出现不兼容变更时，CI 阻断合并；负责人补齐迁移说明和回滚版本后再提交。 | 生产密钥不得写入日志。 |
| 核心模块已有回归集，跨模块变更也有接口负责人评审。不要让 AI 随便改。 | 核心模块的改动先跑回归集；跨模块变更由接口负责人评审。 | 法规要求申请材料必须保留七年。 |
| The failing case, interface contract, and acceptance check are available. You should always add more context. | Add the failing case, interface contract, and acceptance check. | Requests must time out after eight seconds. |

保留有权威和后果的强制语气。要改的是居高临下和无依据命令，不是“必须”这个词。

## 2. 抽象承诺落到原文已有对象

| 有问题 | 可以这样改 | 不要误改 |
| --- | --- | --- |
| 通过体系化闭环，评审结果进入问题台账；同类缺陷再次出现时，把检查接入 CI。 | 评审结果进入问题台账；同类缺陷再次出现时，把检查接入 CI。 | 本文使用闭环控制调节系统输出。 |
| 持续优化用户体验：每月复核放弃率最高的三个步骤，并记录改动前后的完成率。 | 每月复核放弃率最高的三个步骤，记录改动前后的完成率。 | 后续优化，完成率指标待确认。 |
| We will leverage a robust framework: the review template requires an owner, test command, and rollback note. | The review template requires an owner, test command, and rollback note. | The API returns the `leverage_ratio` field unchanged. |

如果原文没有对象、负责人或阈值，只能指出缺口，不能为了具体而捏造一个。

## 3. 揭晓式对比改成直接判断

| 有问题 | 可以这样改 | 不要误改 |
| --- | --- | --- |
| 发布流程接不住高频配置变化。这不是工具问题，而是认知升级。 | 当前卡点是发布流程没有接住高频配置变化。 | 问题不在读取阶段，而在写入阶段：读取耗时 20 ms，写入耗时 900 ms。 |
| 三次延迟都发生在审批交接。真正的问题不是效率，而是体系。 | 三次延迟都发生在审批交接。 | 方案 A 保留历史数据；方案 B 会清空历史数据。 |
| The handoff adds two review days. This is not about speed; it is about transformation. | The handoff adds two review days. | The bug is not in parsing; the failing trace points to serialization. |

保留两边都有事实、能帮助定位或决策的对比。

## 4. 开头先进入读者的问题

| 有问题 | 可以这样改 | 不要误改 |
| --- | --- | --- |
| 随着技术快速发展，本文将从多个维度展开分析。现在每次更换供应方都要改业务代码，发布风险随供应方数量增长。 | 每次更换供应方都要改业务代码，发布风险随供应方数量增长。 | 本章梳理 2018–2025 年的政策变化，以及各阶段的适用范围。 |
| 为了更好地提升效率和质量，我们需要解决评审等待：平均两天里，有一天耗在重复补材料。 | 评审平均等待两天，其中一天耗在重复补材料。 | 本合同的目的，是约定数据处理范围和双方责任。 |
| In today's rapidly evolving landscape, teams must transform because dependencies now change faster than the release process. | Dependencies now change faster than the release process can absorb. | The 2008 failure changed the policy used throughout this chapter. |

## 5. 冒号讲义腔和名词堆改回正常句子

| 有问题 | 可以这样改 | 不要误改 |
| --- | --- | --- |
| **核心认知：** 收口外部调用。**关键抓手：** 使用一个网关。**最终目标：** 把高风险规则接到发布检查。 | 先把外部调用收进一个网关，再把高风险规则接到发布检查。 | **警告：** 此操作会删除未保存的草稿。 |
| 统一入口记录路由版本失败回退的端到端模型调用链智能化治理能力建设。 | 这次治理模型调用链：统一入口、记录路由版本、失败时回退。 | 系统使用端到端加密传输数据。 |
| **Insight:** External calls are scattered. **Action:** Route them through one gateway and add a release check. | Route external calls through one gateway, then add a release check. | **Input:** UTF-8 JSON. **Output:** one signed archive. |

标签适合字段、告警、清单和固定模板。推理正文连续使用“粗体标签 + 冒号”时，通常应该还原为句子或表格。

## 6. 列表、表格、段落和图各司其职

| 有问题 | 可以这样改 | 不要误改 |
| --- | --- | --- |
| **上下文：** 补齐需求。<br>**接口：** 补齐约束。<br>**验收：** 补齐条件。三项一起进入评审模板。 | 提交评审前补齐需求、接口约束和验收条件，三项一起进入评审模板。 | - [ ] 运行测试<br>- [ ] 检查迁移脚本<br>- [ ] 演练回滚 |
| 本轮有三大支柱：收外部调用入口、接发布检查、全面提升。 | 本轮做两件事：收外部调用入口，接发布检查。 | 任务只有草稿、审核、发布三种互斥状态。 |
| 系统 A 调用系统 B。系统 B 调用系统 C。系统 B 失败时，系统 A 走回退路径。 | `系统 A → 系统 B → 系统 C`；系统 B 失败时，系统 A 走回退路径。 | 客户端只调用网关，一句话已经说清，不需要画图。 |

图是信息结构，不是装饰。不能为了版面好看截断卡点或删掉异常路径。

## 7. 保住作者判断和材料密度

| 有问题 | 可以这样改 | 不要误改 |
| --- | --- | --- |
| 方案仍有优化空间；具体来说，这个设计会让回滚失效。 | 这个设计会让回滚失效。 | 日志没有记录操作者，当前无法判断责任人。 |
| 方法非常高效：先按来源采样，再用阈值过滤，最后人工校验；样本偏差仍可能影响结果。 | 方法分三步：按来源采样、按阈值过滤、人工校验。样本偏差仍可能影响结果。 | 本页只列三步方法；过滤阈值和完整推导保留在附件中。 |
| 我凌晨两点亲测，构建已经完成。 | 构建已经完成。 | 我第一次运行时卡在授权页，刷新后才继续。 |

自然不等于短。论文解析、行业方法、复盘和架构取舍的价值往往就在细节里。

## 8. 术语稳定，中英切换有理由

| 有问题 | 可以这样改 | 不要误改 |
| --- | --- | --- |
| 模型网关（下文又称 AI 入口和智能中枢）负责路由、记录版本和处理失败。 | 模型网关负责路由、记录版本和处理失败。 | 模型网关负责路由；策略中心计算访问规则。 |
| 面向非专业读者直接写 circuit breaker。 | 首次写“熔断器（circuit breaker）”，后文按读者习惯使用一个名称。 | API、类名、命令和引用中的英文保持原样。 |
| 系统通过开放授权二点零（OAuth 2.0）登录。 | 系统通过 OAuth 2.0 登录。 | 请求头字段 `X-Retry-After` 保持英文，不改成中文。 |

## 9. 收尾留下决定、影响或未决项

| 有问题 | 可以这样改 | 不要误改 |
| --- | --- | --- |
| 宏文件尚未通过保真验证。综上所述，未来可期，我们将持续优化。 | 宏文件尚未通过保真验证。 | 让我们从今天的演练开始，把这套应急流程真正用起来。 |
| 以上就是整体方案。下一步先收外部调用入口，再补回滚演练。 | 下一步先收外部调用入口，再补回滚演练。 | 谢谢你补充失败日志，我会按这三个时间点继续排查。 |
| Overall, this creates a comprehensive operating model where every rule has an owner, a check, and a rollback path. | The model is usable when every rule has an owner, a check, and a rollback path. | The intervention reduced median recovery time from 42 to 31 minutes. |

不要为了满足“结尾要有下一步”而新增原文没有的计划。没有下一步时，可以停在最后一个有效判断。

## 10. 聊天残留和假个性

| 有问题 | 可以这样改 | 不要误改 |
| --- | --- | --- |
| 很高兴回答这个问题。配置文件位于项目根目录。希望以上内容对你有帮助。 | 配置文件位于项目根目录。 | 谢谢你补充复现步骤。我按新的时间线重新检查。 |
| 咱就是说，现有测试只覆盖主流程，这方案贼稳，真的。 | 现有测试只覆盖主流程，稳定性还不能下结论。 | 我第一次运行时卡在授权页，刷新后才继续。 |
| I tested this at 2 a.m., and it felt magical. The source only says the build completed. | The build completed. | In this fictional story, the pilot repairs the radio at 2 a.m. |

虚构文本可以新增细节，但要保持虚构体裁清晰，不能包装成作者的真实经历。

<!-- remove-dad-tone:protect-end -->

## 体裁路由

- 决策或方案：先卡点/决定，再讲依据、取舍、执行和验收。
- 架构文档：问题、边界、接口、数据流、失败路径、验证。
- 教程：目标、前置条件、步骤、可观察结果、故障处理。
- 论文或研究说明：研究问题、方法、证据、限制；不要口语化到损失精度。
- 邮件和论坛：先回应对方的具体问题，保留必要礼貌，不套报告大纲。
- PPT：一页一个主要判断；证据和视觉围绕这个判断，细节可拆页或放进演讲者备注。
- XLSX：单元格内容服从表头、公式和数据语境，不把整张表改成散文。
