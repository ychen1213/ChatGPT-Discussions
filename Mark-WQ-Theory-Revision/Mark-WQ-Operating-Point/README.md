# PH 逐点 WQ 的工作点与可辨识性

先打开 [离线讲义.html](离线讲义.html)，第三节可交互切换算例和参考波长。完整文字见 [理论修订与现场验证.md](理论修订与现场验证.md)。所有结果均可在本机复算。本文涉及的现场现象来自讨论，包中只有教学结构与合成数据。没有公司原始晶圆点表、生产 TEM 或 AAX 光学库。为便于区分，S、P、D 只代表教学模型的三个结构，没有将 AAX 指派给其中任何一种。

## 带回公司的第一步

只需 Python 3.10+ 和 NumPy。单独使用 [code/field.py](code/field.py) 不依赖包中的仿真或合成数据。先用同一 PH、同方向、同版图与同配方的点表核对，把设备和 lot 的交叉关系另行保留，避免混在同一批里。一个 wafer、site 一行，各 Mark 按设计偏移修正后对齐。同一位置的独立重测先单存，不当作新空间点。输入单位一致的原始正 WQ。表头示例为

~~~text
lot,wafer,site,x,y,S1,S2,S3,S4,P1,P2,P3,P4,D1,D2,D3,D4
~~~

实际三种 Mark 可以映射到 S、P、D 三个占位符，另存映射。把 AAX 与 AA5 统一成一个 ID。下列命令以 1、2、3、4 对应 532、635、780、850 为例。允许换成以波长为后缀的列名，例如 S635，同时在参数里填 635。示例两组点表是旧训练和验证片，分组标签不是两个生产 lot。

~~~sh
python -B code/field.py input/teaching_sites.csv check_example
python -B code/field.py site.csv check_SP --pair SP --anchor 2 --aout 3 --bout 4
python -B code/field.py site.csv check_PD --pair PD --anchor 3 --aout 2 --bout 4
~~~

每次指定新输出目录。第一条命令开箱可复算。后两条需要自备 site.csv。--pair 决定差分顺序，B 始终是同色三种 Mark 对数的等权平均。程序只要求所选参考色的三列、差分输出的两列和平均输出的三列。例如默认比较不需要第一色。不能把不同参考色下的新 α 当成同一个物理量。

- 可选列 use=1 表示点质量合格，其他值排除。低于检测限、饱和和失锁优先用此字段显式标记。没有 use 时程序只核对所需列是否有限且严格为正，空格或空值会被排除。保留所有失败记录以便检查覆盖率。不能把任意微小正数视为可靠读数。
- 可选 state 用于外部已知的状态标签，有标签时同时给整片混合结果和按 wafer×state 分组重新中心化的结果。请勿用被预测的 635 自行分组后再当作独立证据。
- coverage.csv 给出原行数和有效行数。每片每组至少四点才纳入简易诊断。这个限制只保证代码有足够行，不代表统计可靠。空间矩需要至少六个不同位置和非退化的近邻图。某个尺度有任何入选晶圆无法计算时整组跳过该尺度。
- robustness.csv 并排给出同点偏 OLS、原始边际 TS、双方残差化后的 TS 以及条件杠杆。相同的 B 先通过 OLS 控制，残差 TS 仅是诊断。样本数超过 700 时固定种子抽 20 万个点对近似中位数。max_fixed_resid_delete_shift 固定残差和去均值后计算，不能替代真正的空间块删除和联合稳健拟合。
- scale.csv 在 0、1.05、1.45、2.05 个最近邻距离中位数处比较结果。正半径使用旧例零对角、行和为零的累计近邻矩，允许非正定，非独立点对数不能当作样本量。报告 α、β、γ、δ、α 的分子分母、条件数及整片重抽 1000 次的分位数。重抽若分母跨零、参考很弱、秩不稳或有效重抽比例低，不能用普通百分位区间强行给有限斜率。条件数 1e10 仅防数值求解失败，不是工程阈值。
- drop_wafer.csv 逐片留出，重算同点偏斜率。transport.csv 按两个方向列出 E 的四个元素及范数，不依赖目标 lot 的矩阵求逆。E 未作显著性标定。definition.csv 保存所选参数。
- robustness 和 drop_wafer 的同点项按有效位置合并，scale 和 transport 对每片的矩等权平均。片间有效行数不等时口径会有差异。跨方法比较前要平衡位置、晶圆、权重与缺失规则。比较多对 Mark 时使用相同的可比较位置集。
- 脚本不自动校正设备噪声、不拟合双态或删失模型，也不输出机台故障率或材料常数。使用前核对 α₂ 的控制变量、截距、变换和估计器实现。工具仅做第一轮排查。

## 全部教学分析复算

~~~sh
python -B code/replay.py replay
~~~

从已经保存的 RCWA 表重建 32 张结果表。只用 Python 和 NumPy。运行可能占用数百 MB 内存。分量词典和噪声模型见 code/design.py。制图额外需要 Matplotlib 及中文字体。重建 HTML 需要 markdown-it-py、latex2mathml 和原 fig 文件。code/figures.py 和 code/lesson.py 默认从随附的 results 读取数据。

| 关注问题 | 主要文件 |
|---|---|
| 工作点、盲方向、激励与空间反例 | [working_point](results/working_point.csv)、[blind_vector](results/blind_vector.csv)、[weak_excitation](results/weak_excitation.csv)、[scale](results/scale.csv) |
| 干涉边缘、参考和含噪 OLS | [edge_local](results/edge_local.csv)、[anchor_check](results/anchor_check.csv)、[edge_noise](results/edge_noise.csv) |
| 稳健估计反号与 PCA | [signs](results/signs.csv)、[pca_control](results/pca_control.csv)、[bu](results/bu.csv) |
| 完备性与新增读数 | [readout_rank](results/readout_rank.csv)、[volume_readout](results/volume_readout.csv)、[invariance](results/invariance.csv) |
| 读数设计与噪声切换 | [choice](results/choice.csv)、[choice_with_cross](results/choice_with_cross.csv)、[noise_design](results/noise_design.csv) |
| 现场脚本的示例输出 | [field](results/field) |

## 可选的底层复算

input 目录含旧教学库 direct、extra、n_grid、WQ_comparison、旧点表与空间结果，以及本次 15 张四色求解表。共进行了 174 次四波长求解，包含 6 次重叠工况核对。按截断、Mark 和参数去重得到 168 个不同四色工况。M=32、N=7 只对 3.4 nm 这一工作点的局部斜率做核验。新仿真只改变理想化教学双界面起伏和平均厚度。结构、材料和量测口径不能直接沿用到生产 Mark。

从结构开始复算需要外部 Meridian 环境及相应依赖。设置环境变量 MERIDIAN_SOURCE 为其源代码根目录，WQ_OUT 为新建的空目录绝对路径。三个命令依次生成 edge、outer、verify 表。默认使用进程池，耗时较长。rcwa/run.py 沿用此前 Kodiak 顶面算例的建模函数并读取 rcwa/inputs。

~~~sh
python -B rcwa/edge.py
python -B rcwa/edge.py --extend
python -B rcwa/edge.py --verify
~~~

核对新结果前保留原件。理论讲义和现场脚本包含本次讨论的研究假设，请在公司内部按数据管理要求使用。
