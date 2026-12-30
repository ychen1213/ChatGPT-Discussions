# Mark WQ 研究 · CCA 与非线性流形分析

**[下载全部资料 ZIP](https://github.com/ychen1213/ChatGPT-Discussions/raw/refs/heads/main/Mark-WQ-CCA-Nonlinear-Manifold/Mark-WQ-CCA-Nonlinear-Manifold.zip)**　·　[GitHub 阅读版](阅读版.md)　·　[完整原文](原文.md)　·　[下载交互式讲义](https://github.com/ychen1213/ChatGPT-Discussions/raw/refs/heads/main/Mark-WQ-CCA-Nonlinear-Manifold/Mark-WQ-CCA-Manifold/离线讲义.html)

下载总包后解压，双击 **[Mark-WQ-CCA-Manifold/离线讲义.html](Mark-WQ-CCA-Manifold/离线讲义.html)**。讲义内嵌数据、图表、公式及两个交互实验。先用同一批点比较同色相关和典型相关，再轮流隐藏一种 Mark，比较不同选参方法对第三种 Mark 的绝对 WQ 预测。GitHub 页面可能仅显示 HTML 源码，下载后用本地浏览器打开即可。外部文献链接需要联网。

## 内容索引

| 资料 | 内容 |
|---|---|
| [原文.md](原文.md) | 上一条完整回复的 14 节原文，保留当时的措辞、公式、本地文件路径及上传前的状态说明。 |
| [阅读版.md](阅读版.md) | 仅将本地链接改为相对路径，并转换数学公式分隔符，方便在 GitHub 阅读。 |
| [研究与实施](Mark-WQ-CCA-Manifold/研究与实施.md) | CCA、非线性曲率检验、Isomap、RCWA 曲面、厚度与 k 的可区分度、跨 Mark 验证和实施流程。 |
| [程序说明](Mark-WQ-CCA-Manifold/README.md) · [主程序](Mark-WQ-CCA-Manifold/code/study.py) · [全部程序](Mark-WQ-CCA-Manifold/code) | 包含教学复算、现场点表分析、仿真候选检验和制图程序。 |
| [输入数据](Mark-WQ-CCA-Manifold/data) | 12 张 CSV，含合成晶圆点表、旧仿真库和[主扫描](Mark-WQ-CCA-Manifold/data/direct.csv)、[扩展扫描](Mark-WQ-CCA-Manifold/data/extension.csv)。新增 474 个四波长工况，共 1,896 行求解输出。 |
| [仿真模板和接口](Mark-WQ-CCA-Manifold/rcwa) | 教学结构模板及正向求解函数。使用存档结果复算统计分析无需安装求解器。 |
| [计算结果](Mark-WQ-CCA-Manifold/results) | 共 67 张 CSV，含[典型相关](Mark-WQ-CCA-Manifold/results/cca/correlations.csv)、[单高度对照](Mark-WQ-CCA-Manifold/results/challenges/is_cc2_a_bend.csv)、[双向加噪实验](Mark-WQ-CCA-Manifold/results/extension/summary.csv)、[第三种 Mark 预测](Mark-WQ-CCA-Manifold/results/blind/summary.csv)。 |
| [图表原件](Mark-WQ-CCA-Manifold/fig) | 四幅研究配图。 |
| [原始研究 ZIP](Mark-WQ-CCA-Manifold.zip) · [展开目录](Mark-WQ-CCA-Manifold) | 保留首次交付的原始压缩包和完整展开的 106 个文件。 |
| [总校验清单](SHA256SUMS.txt) | 总包中除清单自身之外的所有文件。展开目录另有[原始清单](Mark-WQ-CCA-Manifold/SHA256SUMS.txt)。 |

## 离线复算

在解压后的 Mark-WQ-CCA-Nonlinear-Manifold 目录运行以下命令。统计复算使用 Python 3.10 或更高版本及 NumPy。输出目录 replay 需使用新名称。

~~~sh
cd Mark-WQ-CCA-Manifold
python -B code/study.py --demo --out replay
~~~

仅用现场数据时，把自己按晶圆拆分的 train.csv 和 test.csv 放到单独目录，按[运行说明](Mark-WQ-CCA-Manifold/README.md)执行。若从几何结构重新求解 RCWA，另需原项目 Meridian 及其依赖，求解器本体未打包。

研究使用教学光学模型和合成晶圆，原文引用了讨论中提供的近似值。这里没有公司逐点实测表或 TEM 截面图。各项对照结果用于验证诊断方法，无法据此确定生产线上的绝对材料常数。
