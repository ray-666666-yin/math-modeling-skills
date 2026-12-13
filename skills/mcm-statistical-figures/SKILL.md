---
name: mcm-statistical-figures
description: 用 Python 生成可追溯的聚类画像热图、配对变化图与分类诊断图。适合跨组特征剖面、前后变化或分类诊断图的设计与核验。
---

# Python 统计图与数值核对

先确认统计单位、比较对象、图要支持的一句话和版本。保留用户已认可的配色与术语。核对原始数值、显示变换、坐标范围和排序，再输出图、数据表、图注、重画命令。不要将可视化平滑点当新观测。

## 三个可直接重画的图型

在本目录运行，依赖 NumPy 和 Matplotlib。输出新目录，内含 PNG、可编辑文字 SVG 和汇总 CSV。中文标签按本机已安装字体传入 --font，出现缺字时更换字体再检查导出文件。

```sh
python scripts/figures.py profile examples/profile.json profile-fig
python scripts/figures.py paired examples/pairs.csv change-fig --unit min
python scripts/figures.py classifier examples/scores.csv model-fig
```

- [画像热图](examples/profile.json) 的每行是一组，列为不同特征。颜色编码相对总体的标准差单位，统一以零为中心，格内保留原量纲均值与带符号 z 值。沿用特征顺序，在列名注明单位。可直接读 mcm-cluster-profiles 导出的 JSON。真实数据逐列验证人数加权后的 z 接近零，若参照系不同要注明。列多时分页并固定色尺。
- [配对变化](examples/pairs.csv) 每行一个完整配对。左图按 ID 连线，右图按“后减前”展示分布和中位数。负数保留，零变化明确标出。先报未配对和缺失人数，禁止把两份独立样本按行配对。输出图展示个体轨迹，敏感数据对外只出聚合结果。

- [分类诊断](examples/scores.csv) 另需 scikit-learn。每个样本有唯一 id、二元真值 y 和正类 1 的概率 prob。先查明预测来自同一批独立留出或折外结果，调参在训练折内完成。无法证明来源时只报描述性诊断。ROC 看排序，PR 看正类检出代价，虚线为正类基率，AP 按召回增量加权。校准用五个等宽箱，左闭右开，最后一箱含 1。空箱留空，少样本箱避免强推断。Brier 是概率与真值的均方差，比较时固定样本和正类定义。

## 按证据扩展

其他选图建议包括分组比较先看原点与分布，再画区间。空间估计同时给支持样本量和不确定性，区分无数据与零值。

交付前打开导出图，按最终栏宽检查文字、边缘、遮挡、图例、零点和极值。抽两格或两对原始值手算，图注写样本量、单位、变换和局限。新增图型时添加独立函数、输入样例、核验等式与测试，沿用导出接口。

短提示：使用 $mcm-statistical-figures，按本次画像表画带原值的热图，附重画命令和核验表。
