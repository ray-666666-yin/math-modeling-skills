# 平时在 GitHub 积累，赛前在本机定版

GitHub 保存可以公开的练习、方法、代码和改进记录。日常在本机跑项目，异地只读写备赛知识库。下载一份仓库、更新本机已安装的 Skill、重算一篇论文是三件独立的事。

## 现在就能试

在仓库根目录运行。Windows 可以把 `python` 换成 `py -3`。以下检查不改已安装的技能。

~~~sh
python scripts/check.py
python scripts/practice.py
python practice/water/verify.py
python practice/ode/verify.py
python -m unittest discover -s tests
python scripts/install.py --dry-run
~~~

看到 `update` 表示同名目录有差异，`install` 表示当前目标中缺少，`unchanged` 表示一致。按需阅读对应目录即可使用笔记。另有本机安装的外部技能和工具，分别记录实际版本与依赖。可选统计模块需要 NumPy、scikit-learn 或 Matplotlib，测试中跳过的项目应按自己准备使用的功能补测。

## 每次回到电脑

1. 查看 `git status -sb`，保留尚未提交的改动。远端可访问时执行 `git fetch origin main`，用 `git diff --stat HEAD origin/main` 看变化。
2. 本地干净且能快进时运行 `git merge --ff-only origin/main`。分叉时先保留各自分支，再逐项合并。网页版可从仓库的 Code 菜单下载 ZIP，到新目录解压并复核版本。
3. 跑一次上面的命令。记录脚本运行结果、需要人工复核的事项和返工时间。只有准备试装时才指定独立的目标目录。例如在仓库外新目录中测试单项，`python scripts/install.py --dest ../trial-skills --skill mcm-model-handoff`。
4. 对比完成后才决定是否升级某项。全局安装会替换同名目录，备份和恢复方式见 [维护说明](../CONTRIBUTING.md)。不把全量安装写进自动同步脚本。

## 比赛电脑的三个节点

| 时间 | 本机安排 |
| --- | --- |
| 现在至 1 月中旬 | 每周选一题限时演练。核对选型、第一版数值、英文摘要、编译和图表导出。只合入通过旧题和新题检验的改动 |
| 2027-01-22 前后 | 在这台电脑完整试跑，固定一个可用提交，保存环境和技能版本。断网再试 Python、MATLAB 需要的功能、字体、LaTeX 编译以及 PDF 阅读。保留上一套已验版本 |
| 01-27 至 01-28 | 用同一套文件做小检查，核对官网与报名。新提交先留在备赛分支。故障时切回上次已测目录，再验证同一小例子 |

有 Git 时，可以在仓库根目录保存只含已跟踪文件的离线副本。换一个新文件名保留每次快照。ZIP 解压后能直接运行上面的标准库算例。

~~~sh
git rev-parse HEAD
git archive --format=zip --prefix=prep/ -o ../prep-rehearsal.zip HEAD
~~~

在工作区外另存实际项目依赖清单、模板、样例、字体与安装环境。仓库快照只包含版本库内容。本机客户端、包缓存、许可证和原始复现材料需单独确认可用。开赛时在新的队内目录建立当届项目，避免继承练习区的远程同步或旧题配置。

[备赛入口](README.md) · [当届规则与时间](contest.md)
