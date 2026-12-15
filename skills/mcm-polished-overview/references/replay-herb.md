# 重跑药材径向干燥总流程图

已定稿的例子用 Python 3.12、锁定的 Python 包和 Inkscape 1.4。字体：Noto Sans CJK SC、Noto Serif CJK SC（简体中文）和 Liberation Serif；安装后重启 PowerPoint。软件版本或字体不同会影响渲染，不把不同渲染器之间的相似度当成逐像素一致。

从仓库根目录运行（目标目录须尚不存在）：

```sh
python -m pip install -r skills/mcm-polished-overview/scripts/requirements.txt
python skills/mcm-polished-overview/scripts/replay.py --out herb-overview
```

输出：2200×940 设计坐标的 SVG、独立原生 PPTX、SHA-256 和对象计数清单。源代码固定随机种子；在同一环境重跑两次已得到相同文件哈希，见[验收清单](../assets/verified-manifest.json)。上方参考模式的下半区与已交付 PPT 形状树逐项一致（不含分组名称）。重跑以源 SVG 哈希、PPTX 哈希、91 个与 SVG 逐字一致的可编辑文字框、复绘区零图片对象为检查项。原生稿用 PowerPoint 选择窗格逐层展开。历史定稿 SVG 对历史 PPT 实渲是 97.7% 灰度 SSIM，不是 100%；同环境重跑同一格式与跨格式相似度是两项不同检查。

如本地有可合法使用的山大参考图（4400×1769、以原图配宽），可额外传 `--reference reference.png`，一页上原图下复现；无需手改画幅。本例不分发第三方论文、图或未公开附件。原始 SVG 由 [draw_herb.py](../scripts/draw_herb.py) 生成；渐变、选择窗格分组、91处活文字、图片关系由 [convert.py](../scripts/convert.py) 生成。背景渲染采样只用于拟合可编辑渐变条，不把像素图嵌入复现版。更换题材时，按新的大纲和图元重写主题脚本，不把此转换器当成任意 SVG 通用转换器。
