# 数学建模 Skills｜市调国三｜数模国二｜美赛H 选手自用｜备赛美赛M/F中

我们三个人都学应用数学。国赛做干燥模型时，有一问要求含水率严格小于 0.15。程序算出 0.1499999755，论文表格里却是 0.1500。后来我给自己留了条规矩，先用原值判定，再决定表格怎么写。

这里放我日常用的 14 项 Skills，也记录它们是怎么从一次次选题、试算、返工里长出来的。备赛美赛时，我会把读论文碰到的判断改成小实验，看看换一道题还管不管用。

## [美赛备赛工作台](practice/README.md)

| 想做的事 | 从这里开始 |
| --- | --- |
| 在手机上接着读论文 | 把[远程学习任务](practice/remote.md)交给 Nari 或其他能读取仓库的助手。新发现按[模板](practice/template.json)存成一条记录 |
| 看一次比赛怎样做下来 | [国赛复盘](practice/history.md) · [按步骤筛选的过程表](practice/events.csv) |
| 从读懂一篇到自己验算 | [六篇 B 题笔记](practice/studies.md) · [补水量复算](practice/water/README.md) · [ODE 峰值检验](practice/ode/README.md) |
| 三人组队演练 | [美赛时间安排、英文摘要与提交核对](practice/contest.md) · [本机试跑与定版](practice/local.md) |

只看笔记可以直接在网页上读。下载仓库后，在根目录用 `python scripts/practice.py` 查看进度、返工和待复核问题。练习用 Python 标准库，已有 Skills 可以保持原样。

## 技能清单

| 技能 | 适合什么时候用 |
| --- | --- |
| [mcm-model-selection](skills/mcm-model-selection/SKILL.md) | 根据问题结构和数据条件选择模型，比较备选与失效条件 |
| [mcm-model-innovation](skills/mcm-model-innovation/SKILL.md) | 找到瓶颈，设计有依据的改进、基线和消融 |
| [mcm-model-summary](skills/mcm-model-summary/SKILL.md) | 从已有推导提取核心公式，整理模型总结 |
| [matlab-paper-plotting](skills/matlab-paper-plotting/SKILL.md) | 生成论文图表及可编辑文件 |
| [mcm-paper-flowcharts](skills/mcm-paper-flowcharts/SKILL.md) | 整理技术路线，生成可编辑 draw.io 图 |
| [精美版总流程图制作](skills/mcm-polished-overview/SKILL.md) | 原生可编辑 PPT，按确定源文件重跑药材总图 |
| [复现论文](skills/mcm-paper-reproduction/SKILL.md) | 分开验收图、数值、公式、版式和可重跑交付 |
| [mcm-word-to-latex](skills/mcm-word-to-latex/SKILL.md) | 将队伍 Word 稿转入已有 LaTeX 模板并核对内容 |
| [mcm-model-handoff](skills/mcm-model-handoff/SKILL.md) | 跨队员、跨聊天交接模型版本与变更影响 |
| [mcm-result-lineage](skills/mcm-result-lineage/SKILL.md) | 对齐原始结果、图表、正文和附件 |
| [mcm-survey-audit](skills/mcm-survey-audit/SKILL.md) | 核对整卷筛选、分支题和多选题的分母 |
| [mcm-cluster-profiles](skills/mcm-cluster-profiles/SKILL.md) | 比较不同 K 的分离度与稳定性，生成原量纲画像 |
| [mcm-statistical-figures](skills/mcm-statistical-figures/SKILL.md) | 生成带原值的热图、配对变化与分类诊断图，导出 PNG、SVG 和汇总表 |
| [mcm-cumcm-review](skills/mcm-cumcm-review/SKILL.md) | 按国赛题面逐问审稿，区分资格风险、结论漏洞和限时修订 |

## 市调与统计建模

这次从市调复盘中抽出了三项可单独使用的工具。问卷审计适用于分支表单，聚类与制图也适用于城市、产品和设备状态。下面用合成数据跑一遍，输出写到尚不存在的路径。

```sh
python skills/mcm-survey-audit/scripts/audit.py skills/mcm-survey-audit/examples/forms.csv skills/mcm-survey-audit/examples/rules.json
python skills/mcm-cluster-profiles/scripts/profiles.py skills/mcm-cluster-profiles/examples/units.csv --features visits delay --k 2 3 --select 2 --output profile.json
python skills/mcm-statistical-figures/scripts/figures.py profile profile.json profile-fig
```

第一条使用标准库，后两条按需安装 `python -m pip install numpy scikit-learn matplotlib`。样例应得到 2 人有效作答、12 个分群对象、两组各 6 个对象。K=2 是演示选择。两种 K 即便跨种子一样稳定，分离度也可能不同。使用真实数据时先去掉 `--select 2 --output profile.json` 比较候选。

在聚类命令末尾加上 `--alternate delay_adjusted`，即可比较同一批对象在两套变量定义下的分组一致性。即使换种子很稳定，换测量方式后也可能重新分组。

四项新增技能均显式调用。国赛评阅独立使用，只提供模拟意见。预测变量泄漏、空间模型对照和统计结论核对已分别并入选型、创新与结果追溯。

## 全局安装

需要 Python 3.10+。下载本仓库后，在仓库根目录执行：

```sh
python scripts/install.py --dry-run
python scripts/install.py
```

默认安装到 `CODEX_HOME/skills`（已设置时），否则为 `~/.codex/skills`，供不同项目使用。安装完成后重新打开 Codex 会话以加载技能。

只安装部分技能：

```sh
python scripts/install.py --skill mcm-model-handoff mcm-result-lineage
```

安装器替换同名技能前会备份完整旧目录，其他技能保持原有配置。已有本地修改也会进入备份；具体恢复方法见 [维护说明](CONTRIBUTING.md)。

## 使用示例

在任务中明确调用技能，并提供当前题面、材料和工作范围：

```text
使用 $mcm-model-selection，结合题面和附件，逐问比较首选与备选模型。
使用 $mcm-model-handoff，整理当前采用模型、未决分支和需要同步的产物。
使用 $mcm-result-lineage，核对结果表、正文和附件的数值来源与口径。
使用 $mcm-survey-audit，按题本复核跳题和多选题分母。
使用 $mcm-cluster-profiles，比较不同 K，报告支持和反对分群的证据。
使用 $mcm-statistical-figures，用画像表画原值热图，保留负值与单位。
使用 $mcm-cumcm-review，国赛终审，剩 2 小时，只读，给三项必改建议和验收条件。
```

推荐顺序是：理解问题与选型 → 改进与验证 → 实现与绘图 → 论文整理 → 交接与结果核对。每项也能独立使用，按任务需要选择。

安装与静态检查使用 Python 标准库。MATLAB 绘图需要 MATLAB；LaTeX 编译需要本机相应工具链；draw.io 文件可以在 diagrams.net 中编辑。具体输入、命令和依赖见各项技能。

## 更新与维护

先查看本机改动，再拉取仓库并检查。最后一行只预览安装差异。

```sh
git status -sb
git pull --ff-only
python scripts/check.py
python scripts/practice.py
python -m unittest discover -s tests
python scripts/install.py --dry-run
```

只更新备赛资料，执行到这里就够了。想替换某一项已安装技能时，按上面的单项安装方法指定名称，先在独立目录试用。

欢迎提交 Issue 或 PR，描述遇到的问题、最小合成示例和预期结果。贡献约定见 [CONTRIBUTING.md](CONTRIBUTING.md)，版本变化见 [CHANGELOG.md](CHANGELOG.md)。

## 来源与许可

本仓库内容采用 [MIT License](LICENSE)。通用建模方法、软件和外部项目的权利归各自权利人所有；来源说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

可搭配 [MathModelAgent](https://github.com/jihe520/MathModelAgent) 的完整工作流使用，请按其自身许可获取。其工作流、素材和模板不包含在本发行包中。

文档组织参考了 [Anthropic Skills](https://github.com/anthropics/skills) 和 [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills) 的技能目录、快速开始与维护说明形式。
