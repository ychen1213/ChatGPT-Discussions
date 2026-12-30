# PH 逐点 WQ 分析与仿真核验

先打开 **[离线讲义.html](离线讲义.html)**，第六节可切换 671 组仿真假设。也可看 [研究与实施.md](研究与实施.md) 和 [计算结果](results)。阅读无需联网，外部专利和论文链接除外。

## 复算教学案例

核心计算只需 Python 3.10+ 和 NumPy。解压后在含 code 与 data 的目录打开终端。使用新名称作为输出目录，程序不会覆盖已有目录。

~~~sh
python -B code/study.py data my_demo --demo
~~~

输入采用已清洗的合成点表。教学原始记录见 data/train_raw.csv、data/test_raw.csv。清洗规则和首次算例见 [Mark-WQ-PCA](https://github.com/ychen1213/ChatGPT-Discussions/tree/d74fd18fb44faa870fd39cdef078da53371621c6/Mark-WQ-PCA)。无需连接机台或重新运行 RCWA。程序不调用外部服务。脚本使用的教学数据不包含公司实际逐点表。

## 用公司点表开展分析

创建独立目录 site，放入 train.csv 和 test.csv。按晶圆或批次划分，两个文件不要出现相同晶圆 ID。先按层、版图、方向、配方与机台分组。同一组使用相同的量测单位和通道顺序。每行包含同片同位置的三种 Mark。详情见 [训练样例](data/train.csv)。

~~~text
wafer,site,x,y,S2,S3,S4,P2,P3,P4,D2,D3,D4
~~~

- wafer 是唯一晶圆 ID。site 是对应的场或设计位置。x、y 使用设计坐标、相同单位和方向。同片内不允许位置重复。先校正三种 Mark 的版图偏移。
- S 为 BF Segment，P 为 BF Polar，D 为带斜向分段的普通 Mark。可用连续或不连续的数字作为颜色编号，三个 Mark 必须有相同的有效颜色。至少三个有效颜色用于两条具体斜率。只有两个时可单独运行 inline.py。
- 数据必须是可靠、有限、严格为正的 WQ，不能预先取对数或提前归一化。只提供一个通道的小数和百分数不能混用。若第一色有效，可在三种 Mark 下分别添加 S1、P1、D1。低信号和失锁另建统计表，不要强行补零。本程序不会替用户识别低于检测限的正数。
- 片内空间估计每片至少要有六个不同位置且存在远近两类点对。二次面留点检验在每片少于 12 个点、坐标或几何退化时可能留空或输出 NaN。少量晶圆的重抽样只能用于探索。
- 可选 repeats.csv 只收录训练片，列名 wafer,site 加全部有效通道。数值为同位置两次 WQ 比值的自然对数乘 100，参考 [示例](data/repeats.csv)。没有重测就省略该文件。不要把教学文件复制到真实输入目录。

~~~sh
python -B code/study.py site run_A
~~~

若第二色不可用，可以指定另一组。例如下列命令把第一色作为两个坐标的基准，考察第三色差异和第四色共同量。输出中的 A3、B4 等名称按输入顺序表示第二、第三个指定颜色，详见 response/operators.csv 的真实列权重。

~~~sh
python -B code/study.py site run_B --channels 1 3 4
~~~

如只看基本 PCA 和通道间预测，或者空间估计提示锚点不可逆，可以先运行

~~~sh
python -B code/inline.py site run_basic
~~~

跨晶圆同位置差分为可选诊断。在 site 下用 pairs.csv 的 left,right 两列定义不重叠的晶圆对。训练和验证都要有配对，不能跨集合。若未提供，按每个集合的晶圆 ID 排序，相邻两个组成一对，单数时丢弃末片。需要 site、x、y 在两片间精确匹配，建议先使用设计坐标。程序不自动最近邻配准。

~~~sh
python -B code/study.py site run_C --pairs
~~~

## 带入自研仿真

按 [candidates.csv 示例](results/scan/candidates.csv) 导出。每个 case 对应一组固定的 TEM 结构、nk、机台光学条件，以及两项局部扰动假设。行名为 base、hm、hp、dm、dp。hm/hp 是第一参数分别减小和增大，dm/dp 是第二参数分别减小和增大，其余条件固定。两侧步长要对称，幅度可不同。若替换候选物理参数，请在 case 名称明确记录。五行的通道值均为 WQ 原值，列要与现场点表一致。case 名称不要重复，单个候选内 side 唯一。混合要在线性强度域完成。

~~~text
case,side,S2,S3,S4,P2,P3,P4,D2,D3,D4
~~~

~~~sh
python -B code/study.py site run_D --cases site/candidates.csv
~~~

波动检验和两系数判别都使用方向，不依赖差分步长的单位。程序不会由这些方向输出 nm 或绝对 k。外部候选的物理属性不由程序推测，结果中的 t、dn、q 列留空，按 case 与用户自己的仿真参数表关联。不同 Mark 之间假设两个局部扰动可共享，这一假设需要通过预测检验。

## 建议读取顺序

|文件|检查的内容|
|---|---|
|[inline/split.csv](results/inline/split.csv)、[modes.csv](results/inline/modes.csv)|差异和共同模式各占多少，方向能否迁移，空间留点预测是否有效。|
|[scores.csv](results/inline/scores.csv)、[loadings.csv](results/inline/loadings.csv)|各点得分及载荷。载荷可整体翻转符号。相近特征值应比较联合平面。|
|[wafer_geom_means.csv](results/inline/wafer_geom_means.csv)|各片各通道绝对几何均值，保留给固定倍率与跨批检查。|
|[references.csv](results/inline/references.csv)|不用物理模型时从其他 Mark 得到的预测基准。|
|[response/estimates.csv](results/response/estimates.csv)、[range.csv](results/response/range.csv)|斜率、跨距离稳定性及整片重抽样。a3_A 为 α，b4_B 为 β。|
|[response_matrix.csv](results/response/response_matrix.csv)|每个原始通道对 A 和 B 的局部响应。|
|[pairs/paired.csv](results/pairs/paired.csv)|逐片和同位置差分的对照。只有教学模式会额外注入人造干扰。|
|[comparison/coefficients.csv](results/comparison/coefficients.csv)|模型预测的八个斜率。train_distance2 只用 α、β 两项，按重抽样协方差加权。|
|[scan/grid.csv](results/scan/grid.csv)、[held_mean.csv](results/scan/held_mean.csv)|第一张表的 wave_test 是验证片跨 Mark 波动误差，mu_test 用全部训练 Mark 估倍率。第二张表只用另外两种训练 Mark 估倍率，预测第三种验证 Mark 的均值。|
|[scan/by_wafer.csv](results/scan/by_wafer.csv)|逐片比较是否普遍改善。|
|[checks](results/checks)|教学干扰、空间位置打乱、替代解释和事后真值核对。|

**使用边界**　先看输入覆盖、空间矩特征值、条件数、每片结果和模式稳定性。若两条主方向没有被激发，或者波动不是同一工作点附近的线性变化，不能依据最低分直接选材料常数。测试集只用于报告，反复根据它选参数后需要新的保留片。

## 仿真与制图复现

code/rcwa_height.py 和 code/rcwa_n.py 是本次新增 RCWA 扫描的可选生成脚本，核心分析只读随包 CSV。要重新算这 180 个工况，需要本地 Meridian 环境、原 [PH-Worked-Case](https://github.com/ychen1213/ChatGPT-Discussions/tree/68efdd7a2001ef981d3d4a54d7e61c0f12846d0d/Mark-WQ-Mechanism-Diagnosis/PH-Worked-Case) 和其中的几何模板。在独立工作副本中设置 MERIDIAN_SOURCE 与 PH_WORKED_CASE 为相应根目录，确保目标 data/height_grid.csv 和 data/n_grid.csv 尚不存在。原始教学网格、重测和结构设置见 [ASML-WQ-PH](https://github.com/ychen1213/ChatGPT-Discussions/tree/68efdd7a2001ef981d3d4a54d7e61c0f12846d0d/ASML-WQ-Matching/ASML-WQ-PH)。制图脚本 figures.py 额外使用 Matplotlib 和本地 CJK 字体，会重新生成 fig 下的三张图。
