# 从 Inline WQ 波动检验 Mark 仿真模型

[下载全部资料 ZIP](https://github.com/ychen1213/ChatGPT-Discussions/raw/refs/heads/main/Mark-WQ-Inline-Discovery/Mark-WQ-Inline-Discovery.zip) · [GitHub 阅读版](阅读版.md) · [完整原文](原文.md) · [下载交互式讲义](https://github.com/ychen1213/ChatGPT-Discussions/raw/refs/heads/main/Mark-WQ-Inline-Discovery/Inline-WQ-Discovery/离线讲义.html)

解压后用浏览器打开 **[Inline-WQ-Discovery/离线讲义.html](Inline-WQ-Discovery/离线讲义.html)**。第六节可以切换 671 个候选模型，比较材料吸收光谱、正交光学混合和折射率假设对两个条件斜率及跨 Mark 预测的影响。阅读与操作无需联网。GitHub 若显示 HTML 源码，请先下载到本地。外部论文和专利链接需联网访问。

## 资料索引

| 文件 | 内容 |
| --- | --- |
| [原文.md](原文.md) | 上一条回复的 14 节完整原文，保留原有本地路径及当时的上传状态说明。 |
| [阅读版.md](阅读版.md) | 为方便在 GitHub 上阅读，仅调整本地链接和公式分隔符。 |
| [研究与实施.md](Inline-WQ-Discovery/研究与实施.md) | 数学推导、空间统计方法、光学仿真、压力测试和实施建议。 |
| [程序使用说明](Inline-WQ-Discovery/README.md) | 数据列定义、训练与验证划分、复算命令及替换现场数据的方法。 |
| [计算程序](Inline-WQ-Discovery/code) | 含 [study.py](Inline-WQ-Discovery/code/study.py) 及其他分析、仿真与制图脚本，共 10 个 Python 文件。 |
| [输入数据](Inline-WQ-Discovery/data) | 12 张 CSV，包括合成晶圆点表、已有教学网格和 180 个新增四色 RCWA 工况。 |
| [计算结果](Inline-WQ-Discovery/results) | 31 张结果表，包括 [空间响应](Inline-WQ-Discovery/results/response/estimates.csv)、[系数排序](Inline-WQ-Discovery/results/comparison/coefficients.csv)、[片内误差](Inline-WQ-Discovery/results/scan/grid.csv)和[均值误差](Inline-WQ-Discovery/results/scan/held_mean.csv)。 |
| [配图](Inline-WQ-Discovery/fig) | 共同量分解、条件斜率、跨 Mark 预测与径向漂移压力测试。 |
| [原始研究 ZIP](Inline-WQ-Discovery.zip) | 上一次交付的压缩包原件，含 60 个文件，与[展开目录](Inline-WQ-Discovery)逐字节一致。 |
| [SHA-256 校验清单](SHA256SUMS.txt) | 覆盖全部资料包内除清单自身以外的文件。原始研究包内另有原校验清单。 |

## 离线复算

在解压后的 Mark-WQ-Inline-Discovery 目录运行以下命令。核心计算需要 Python 3.10 或更高版本及 NumPy。输出目录使用新名称。

~~~sh
cd Inline-WQ-Discovery
python -B code/study.py data my_demo --demo
~~~

复算读取随包仿真表。若要从几何结构重新求解 RCWA，需要另外准备 Meridian 及原教学结构，详见[运行说明](Inline-WQ-Discovery/README.md)。

本研究使用合成点表和教学光学模型。候选排序用于验证方法，不能据此确定生产线上的真实材料常数或机台参数。包中没有公司的逐点量测表和 TEM 截面。
