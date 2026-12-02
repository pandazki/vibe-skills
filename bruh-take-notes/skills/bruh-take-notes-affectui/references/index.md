# 按用户任务找参考

在本 skill 根目录运行 `python3 scripts/affectui.py glance`，先扫当前权限下的完整目录。用 `glance --category Feedback` 可展开该分类的每项用途和官方链接。下表按用户任务推荐起点，用 `pick KEY` 取候选。选中局部参考时，写清它能解释哪个动作，整段旅程中还有哪些状态缺证据。

| 用户任务 | key | 先作的决定 |
| --- | --- | --- |
| 提问、接收回答、继续追问 | `chat` | 这次借输入、等待还是回答操作 |
| 核对来源或复制生成代码 | `sources` | 需要预览、定位还是复制反馈 |
| 添加附件、上传重试、浏览文件 | `files` | 区分草稿附件、传输状态与资料管理 |
| 搜索、筛选、无结果恢复 | `search` | 搜索对象与清除后应回到哪里 |
| 页面切换、工作区和分栏 | `navigation` | 保留当前任务的哪些位置与尺寸 |
| 表单填写、选择、校验与保存 | `forms` | 单字段还是有返回路径的多步骤 |
| 首次配置并开始使用 | `onboarding` | 每一步完成后用户能做什么 |
| 修改个人、模型、工作区和隐私 | `settings` | 立即生效、保存提交与危险操作的边界 |
| 邀请成员、调整角色 | `team` | 谁可发起，修改后如何确认权限 |
| 套餐、用量、账单和取消 | `billing` | 周期、金额和生效时间如何对应 |
| 发现、连接、配置或断开服务 | `integrations` | 演示连接关系还是实际授权流程 |
| 指标比较、筛选与下钻 | `analytics` | 哪些数值、区间和图表应联动 |
| 表格记录的选择、编辑和撤销 | `records` | 提交粒度与排序后的位置保留 |
| 看板、任务详情和完成状态 | `tasks` | 在列表、看板和详情间保留什么 |
| 跟踪运行、检查调用与重试 | `runs` | 当前步骤、错误和重试范围如何可见 |
| 批准、拒绝或纠正代理动作 | `decisions` | 执行前需要看到哪些内容与后果 |
| 多代理协作、交接、后台汇总 | `agents` | 看任务进展还是代理关系，何时需要人 |
| 自动化、周期计划和试运行 | `automation` | 编辑、试运行与正式执行如何区分 |
| 语音倾听、思考、说话与结束 | `voice` | 音频状态与文字、等待如何对应 |
| 等待、空态、通知与结果确认 | `feedback` | 何时出现，操作后如何恢复或继续 |
| 产品介绍、能力演示与社会证明 | `promotion` | 动态展示怎样服务主叙事与阅读 |
| 用插画说明文件、连接或层级 | `illustration` | 表达哪种关系，哪些动作只是示意 |
| 内容切换、数字变化与加载 | `motion` | 动画说明哪次状态变化，何时应减弱 |
| 背景、标题与卡片的装饰运动 | `atmosphere` | 可读性、层次与运动强度是否合适 |

这些入口跨 Components、Screens、Blocks、Illustrations、Motion 五个官方 section。整页先以宿主名和任务运行 `find "host noun" --job "primary job"`，分别读 Screens、Blocks 与局部候选。用 `pick analytics` 等旅程索引补查其余状态。插画不能充当真实业务反馈，装饰运动不能充当进度。

```sh
python3 scripts/affectui.py routes
python3 scripts/affectui.py pick files
python3 scripts/affectui.py pick decisions
python3 scripts/affectui.py find 'upload retry'
```

`pick` 和 `find` 每次最多展示六个候选。`glance` 列全所选范围。名称、原件地址和 Free/Pro 等级来自[官方目录](https://www.affectui.com/llms.txt)。选中后再看该条目的文档和实际交互。
