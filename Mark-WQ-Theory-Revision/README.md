# Mark WQ 理论修订与现场验证

**[下载完整资料 ZIP](https://github.com/ychen1213/ChatGPT-Discussions/raw/refs/heads/main/Mark-WQ-Theory-Revision/Mark-WQ-Theory-Revision.zip)**　·　[GitHub 阅读版](阅读版.md)　·　[完整原文](原文.md)　·　[下载离线交互式讲义](https://github.com/ychen1213/ChatGPT-Discussions/raw/refs/heads/main/Mark-WQ-Theory-Revision/Mark-WQ-Operating-Point/离线讲义.html)

本目录独立收录 PH 逐点 WQ 分析的理论修订。研究讨论跨 lot 工作点漂移、干涉边缘的响应比、读数完备性、估计器反号、空间统计与读数设计，并重新界定 PCA、B/U 和 CCA 的适用条件。

建议先下载总包并解压，用浏览器打开 **[Mark-WQ-Operating-Point/离线讲义.html](Mark-WQ-Operating-Point/离线讲义.html)**。第三节可切换 RCWA 截断阶数和埋藏界面的峰谷差，比较理论 α、含噪总体 OLS 与四种参考波长的弱方向信噪比。GitHub 页面若显示 HTML 源码，下载后打开即可。交互实验无需联网，外部文献链接需要联网。

## 资料索引

| 文件或目录 | 内容 |
|---|---|
| [原文.md](原文.md) | 上一条完整回复的 13 节原文。保留原始措辞、公式、图片引用、本地路径及上传之前的状态说明。 |
| [阅读版.md](阅读版.md) | 仅把本地路径换成相对路径，并适配 GitHub 数学公式分隔符。 |
| [理论修订与现场验证](Mark-WQ-Operating-Point/理论修订与现场验证.md) | 八章研究讲义，含公式推导、反例、物理简并分类和现场实施顺序。 |
| [程序说明](Mark-WQ-Operating-Point/README.md) · [现场诊断程序](Mark-WQ-Operating-Point/code/field.py) | 点表格式、分 lot 比较、估计器反号、参考矩阵、条件杠杆与空间尺度诊断。 |
| [计算程序](Mark-WQ-Operating-Point/code) · [复算入口](Mark-WQ-Operating-Point/code/replay.py) | 从归档数据重建全部教学计算结果。 |
| [仿真模板与求解程序](Mark-WQ-Operating-Point/rcwa) | S、P、D 三类教学结构及 RCWA 扫描程序。 |
| [仿真和输入数据](Mark-WQ-Operating-Point/input) | 共 21 张 CSV，含旧教学库、合成点表及本轮 174 次四波长求解记录，去除 6 次重复核对后为 168 个不同工况。 |
| [计算结果](Mark-WQ-Operating-Point/results) | 共 32 张 CSV，包括[干涉边缘](Mark-WQ-Operating-Point/results/edge_local.csv)、[读数秩](Mark-WQ-Operating-Point/results/readout_rank.csv)、[反号对照](Mark-WQ-Operating-Point/results/signs.csv)、[读数设计](Mark-WQ-Operating-Point/results/noise_design.csv)和[现场程序示例](Mark-WQ-Operating-Point/results/field)。 |
| [配图](Mark-WQ-Operating-Point/fig) | 读数漂移、干涉边缘、斜率反号的三幅图。 |
| [原始研究压缩包](Mark-WQ-Operating-Point.zip) · [原始展开目录](Mark-WQ-Operating-Point) | 保留最初交付的 ZIP 及其 74 个原始文件。 |
| [总校验清单](SHA256SUMS.txt) · [原始校验清单](Mark-WQ-Operating-Point/SHA256SUMS.txt) | 各清单覆盖对应压缩包内除清单自身之外的文件。 |

## 离线复算

在总包解压出的 Mark-WQ-Theory-Revision 目录中使用 Python 3.10 或更高版本和 NumPy，指定尚不存在的输出目录。

~~~sh
cd Mark-WQ-Operating-Point
python -B code/replay.py replay
~~~

如需先试运行现场诊断脚本，可使用随包的合成点表。

~~~sh
python -B code/field.py input/teaching_sites.csv check_example
~~~

复算上述统计结果不需要求解器。从教学结构重新计算 RCWA 则另需 Meridian 环境和依赖，具体见[程序说明](Mark-WQ-Operating-Point/README.md)。

原文和讲义保留了讨论中提供的现场现象和读数。数值试验使用教学结构与合成晶圆，未包含公司原始逐点表、生产 TEM 图或 AAX 光学库。教学对照不能直接确定生产线的材料参数或机台故障原因。
