# Public Sources / 公开方法来源

本项目吸收的是公开项目中的编辑方法、验证思路和边界意识，不复制其规则目录、数据集或实现。多个 humanizer 项目共享 Wikipedia 或彼此派生的谱系，重复出现不等于多份独立证据。

| 研究快照 | 根目录许可 | 借鉴点 | 本项目的取舍 |
| --- | --- | --- | --- |
| [blader/humanizer@1b48564](https://github.com/blader/humanizer/tree/1b48564898e999219882660237fde01bf4843a0f) | MIT | 先审计再改写、声音校准、误报保护、保留具体细节 | 不照搬英文模式表，不给技术或法律文本强加个性 |
| [Aboudjem/humanizer-skill@9a7f35b](https://github.com/Aboudjem/humanizer-skill/tree/9a7f35b7b9ad8c3abd71f10757ec9f91fb8ae165) | MIT | detect/rewrite/edit 分工、代码和引用保护、短文本谨慎判断 | 不输出 AI 概率，不追求零命中，不静默加载个人上下文 |
| [brandonwise/humanizer@7cf26b0](https://github.com/brandonwise/humanizer/tree/7cf26b0c5a8249d38658a7865e8c7fd4488c082e) | MIT | 保护区、前后比较、基线回归和测试结构 | 统计节奏只作编辑线索，不当作真人证明 |
| [hardikpandya/stop-slop@8da1f03](https://github.com/hardikpandya/stop-slop/tree/8da1f030185bdfe8471220585162991eaeb970e9) | MIT | 揭晓式对比、假主体、戏剧碎句、直接性和密度 | 不绝对禁止副词、被动句、破折号或三项列表 |
| [op7418/Humanizer-zh@91f3d39](https://github.com/op7418/Humanizer-zh/tree/91f3d394db8419c20d67ebe22a96cf8fee0a404b) | MIT | 中文语境中的词汇、标点和 before/after 适配 | 它与 blader、stop-slop 有派生关系，不重复计权，也不继承翻译腔 |
| [alchaincyf/nuwa-skill@72857dc](https://github.com/alchaincyf/nuwa-skill/tree/72857dc720f4d1dd3e68a40a544341dfc65ea33e) | MIT | 来源分级、矛盾保留、验证和失败分支 | 不模仿真实人物，不捏造引文、经历或立场 |
| [leonxlnx/taste-skill@7c397f2](https://github.com/leonxlnx/taste-skill/tree/7c397f22d3af6f2b3f1925eb147d8e8801086151) | MIT | 先读任务说明（brief）、强度旋钮、默认习惯审计、保留规则和交付前检查（preflight） | 只迁移方法，不把前端审美禁令套到文档 |
| [Hello-SimpleAI/chatgpt-comparison-detection@1f8c15c](https://github.com/Hello-SimpleAI/chatgpt-comparison-detection/tree/1f8c15c28f87e09a5abfd86ee6e15005dc7d2119) | 无统一根许可 | 中英比较研究、领域差异和数据许可边界 | 只参考研究局限；不复制 HC3 语料、不接检测器、不把早期问答样本当通用标准 |

## 谱系与许可提醒

- blader 的模式目录说明其参考 Wikipedia 的 AI 写作特征页面；该上游内容有自己的 CC BY-SA 条款。
- Aboudjem 和 Humanizer-zh 也注明了 Wikipedia 或其他 humanizer 项目的来源；brandonwise 明确引用 blader。Aboudjem 的部分统计依据直接来自 HC3，因此这些主张与 HC3 只算一个证据家族。相同模式不重复计权。
- 这些代码仓库大多在根目录声明 MIT，但“仓库代码许可”不自动覆盖其引用的上游文字或数据。
- HC3 没有可覆盖全部子集的单一根许可，不同数据源带有不同或未知条款。本项目不分发其语料。

公开来源只能支持“值得测试的做法”。一条规则要成为默认行为，还需要跨体裁的合成正例、反例和误报测试，并服从本项目的内容保真红线。
