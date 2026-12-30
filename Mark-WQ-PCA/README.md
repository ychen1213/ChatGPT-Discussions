# 逐点 WQ 的 PCA 分析与物理归因

[下载完整 ZIP](https://github.com/ychen1213/ChatGPT-Discussions/raw/refs/heads/main/Mark-WQ-PCA/Mark-WQ-PCA.zip) · [在 GitHub 阅读](阅读版.md) · [查看完整原文](原文.md) · [下载带交互图的单页全文](https://github.com/ychen1213/ChatGPT-Discussions/raw/refs/heads/main/Mark-WQ-PCA/PCA.html) · [只下载交互图](https://github.com/ychen1213/ChatGPT-Discussions/raw/refs/heads/main/Mark-WQ-PCA/PCA-interactive.html)

**解压后用浏览器打开 `PCA.html`，点击“跳到第四节交互图”。** 正文、公式、两幅原图和散点图都已嵌入文件。使用交互图无需联网、安装 Python 或启动服务器。GitHub 文件页显示 HTML 源码时，可用页面右上方的下载按钮保存文件后打开。

## 在第四节观察两个现象

1. 切换 PC1 和 PC2，比较主成分得分与刻深偏移、吸收层厚度偏移的相关性。同一个主成分可以同时与两项物理参数相关。
2. 打开“全部 Mark 的第三色 WQ ×2”。观察左上角均值以及散点的位置。对每片、每个通道的对数 WQ 减去片内均值后，固定的乘数会被消去。判断绝对偏差还需要保留原始均值。

![PC1 与刻深和吸收层厚度的关系](fig/PC1.png)

算例沿用 [ASML WQ Matching 的教学晶圆](https://github.com/ychen1213/ChatGPT-Discussions/tree/68efdd7a2001ef981d3d4a54d7e61c0f12846d0d/ASML-WQ-Matching/ASML-WQ-PH)。训练集含 12 片、408 个配对位置，验证集含 6 片、204 个配对位置。三种 Mark 各取第二至第四色，共九个通道。程序只用训练 WQ 确定主成分方向，随后才用合成时设定的刻深和厚度偏移检验相关性。原文中的示意表、用户提供的近似值和合成算例应分开解读，包内没有公司逐点量测表或 TEM 截面。

## 文件索引

| 文件 | 用途 |
| --- | --- |
| [原文.md](原文.md) | 上一条回复的完整原始文本，保留本地路径、公式分隔符和会话中的交互图引用。 |
| [阅读版.md](阅读版.md) | 适配 GitHub 的公式和链接，原交互图位置提供下载入口及 PC1、PC2 两张预览。 |
| [PCA.html](PCA.html) | 离线全文。内含目录、公式、表格、原图和可操作的第四节。外部专利和文献链接需联网访问。 |
| [PCA-interactive.html](PCA-interactive.html) | 可独立打开的离线交互图。导出时移除了未使用的外部图标加载请求。 |
| [交互图原件](interactive/pca-wq-sources.html) | 会话中的原始 HTML 片段，包含 204 个验证点和两组载荷。 |
| [原始配图与预览](fig) | [晶圆得分图与载荷](fig/pca.png)、[厚度和 k 的等效性](fig/ambiguity.png)、[PC1 预览](fig/PC1.png)、[PC2 预览](fig/PC2.png)。 |
| [数据](data) 与 [程序](code) | 合成原始点表、清洗后的训练和验证数据、仿真扰动数据、合成真值及复算脚本。 |
| [PCA 与物理响应](results) | [载荷](results/pca.csv)、[各点得分](results/maps.csv)、[验证片覆盖率](results/sitePC_transfer.csv)、[响应方向](results/directions.csv)及[跨 Mark 预测](results/spatial_alternatives.csv)。 |
| [交互图复核](results/pca_validation.csv) | 两档倍率的相关系数、第三色均值与得分变化，附 [204 个验证点](results/pc_scores_test.csv)。 |
| [空间分析](spatial) | [各参数组合的预测结果](spatial/prediction.csv)、逐片误差和相对偏移。 |
| [SHA256SUMS.txt](SHA256SUMS.txt) | 记录包内每个文件的 SHA-256，校验清单自身除外。 |

## 可选复算

在解压后的 `Mark-WQ-PCA` 目录运行。使用 Python 3.10 或更高版本及 NumPy。只查看正文或交互图时可跳过本节。

先验证交互图。第一条命令会重新从训练片计算 PCA，按已保存的正负号约定对齐两组载荷，逐个核对图中数据并打印验证统计。第二条会把结果保存到新目录。

```sh
python -B code/check_pca.py
python -B code/check_pca.py my_check
```

以下命令依次复算原始点表清洗、主成分、空间分析、响应方向及替代物理解释。示例中的输出目录需要使用新名称。`audit.py` 和 `alternatives.py` 读取 `ph.py` 生成的 `my_run`。清洗结果可以和已随包保存的 `data/train.csv`、`data/test.csv` 对照。

```sh
python -B code/prepare.py data my_clean
python -B code/ph.py data my_run
python -B code/spatial.py data my_space
python -B code/audit.py my_run
python -B code/alternatives.py my_run
```

不同数值库可能会翻转整个主成分的符号。只要得分和载荷同时翻转，重建结果就不变。交互图复核会对齐这个符号。合成真值仅用于事后验算，不能用于推断生产线的实际材料常数。
