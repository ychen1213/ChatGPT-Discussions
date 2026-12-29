# ASML 的 WQ 匹配与参数反演怎样用于 PH 三种 Mark

[24 页讲义 PDF](ASML-WQ-PH.pdf)　·　[Markdown 版](讲义.md)　·　[首批五点示例](first-five)　·　[全网格和选点结果](results)

专利公开了怎样校准模型和选择主导误差模式。这里用教学结构和合成晶圆实现可复算的 PH 版本。软件只读本地 CSV，不上传数据，不需要机台连接。没有使用公司 TEM 或实际点表。专利原始图和表通过讲义内链接查看。

## 建议先核对三个结果

|问题|先看结果|重要限制|
|---|---|---|
|同一颜色差一个公共乘数够吗|[同色下界](results/ratios.csv) 和 [模型比较](results/models.csv)|共同倍率还可能吸收材料差异|
|优化器找到了什么|[第 1 到 10 步](results/search.csv) 和 [21 个节点](results/scores.csv)|这次为验算跑全了网格，逐轮决策时仅使用已经选中的点|
|能分开厚度和 k 吗|[预测被拿走的 Mark](spatial/prediction.csv) 和 [独立厚度对照](results/paired.csv)|独立厚度实验只有合成演示，不属于现有现场数据|

## 从五个已算节点开始

解压全部文件，在本文件所在目录用 Python 3.10 以上版本和 NumPy 运行。教学与复核环境为 Python 3.12 及 NumPy 2.5.5。每次使用新的输出目录。普通计算只需脚本和 CSV，运行时无需联网。

~~~text
python -B code/ph.py first-five first_run --next
~~~

打开 first_run/next.csv，应该得到 t=0.15、dd=0。要演练第二轮，可把 data/nodes.csv 中这一组两行完整的响应追加到 first-five/nodes.csv 的副本，使用新的输出目录重跑。若预算用完，运行下式只评价实际已算的条件。示例的 first-five 只有训练集，不会产生留出验证成绩。

~~~text
python -B code/ph.py first-five last_run --finish
~~~

## 从原始合成点表复算全流程

~~~text
python -B code/prepare.py data prepared
python -B code/ph.py data rerun
python -B code/spatial.py data space_again
python -B code/audit.py rerun
python -B code/alternatives.py rerun
python -B code/paired.py rerun
~~~

prepare.py 是本例的清洗模板。先核对 prepared 里的 train.csv、test.csv、repeats.csv 与已提供的同名输入。主程序读取的是 data 里的已核对副本。本地示例目录不含公司资料。

ph.py 是全局匹配程序，spatial.py 是局部扰动检验。二者独立运行。audit.py、alternatives.py 和 paired.py 使用本例的补充扫描、真值或额外厚度实验，其中 audit.py 的参数中心固定在本例胜出节点。不要给这三个教学脚本换成公司数据。程序不会给出材料 n 或 k 的置信区间。

## 换成公司数据时要改哪些列

复制 first-five 的表头到一个新目录 site。先按同一机台、配方、方向和稳定的采集条件分开作业。三种 Mark 为 S、P、D。后缀编号 2、3、4 对应三个正值可靠通道。固定三个有效通道是本例的实现选择。有效通道组合不一致、存在非随机失锁或需要使用 C1 数值上限时，请单独建模，不能补零或套用同一份表。弱信号的审查仍要独立做。

- train.csv 每行一个同片配对场位置，wafer 和 site 的组合唯一，x 和 y 是坐标。test.csv 格式相同，晶圆编号不允许与训练重合。若有批次相关性，分组时应留整批。每个单元格填同一口径的强度，示例输入为未乘 100 的无量纲数。
- plan.csv 两列可用来描述两种昂贵的仿真坐标。原点必须是基准。首五行是初始条件，后续是可以交给选点程序的候选。若坐标是不同顺序的材料类别，请逐类单独分析。现有核函数假定坐标有连续距离意义。
- nodes.csv 每个节点在 orth=0 行填名义偏振下的九个 WQ，在 orth=1 行填各自的正交设置。没有对应正交结果时，所有节点只填 orth=0。若信号经过相干组合、阈值择优等处理，不应直接采用当前的功率混合。请先按真实机台模型计算候选的最终 WQ。
- 默认 q 范围从 0 到 0.12，共 121 点。可以通过 --qmax 和 --nq 修改。--budget 设置回放总轮数和采集权重衰减日程。--next 不自动调用求解器。--finish 会停止推荐，只在已评估集合上比较。
- 先用 --next，不加载 test 评分。所有候选和目标冻结后，放入 test.csv 并仅运行一次 --finish。若查看验证结果后再改模型，另留新片验证。
- 若要模拟片内相对变化，在 site 中增加 deltas.csv 和 groups.csv。每个候选在相同工作点按正负步长输出最终 WQ。方向公式为 [ln(F+) − ln(F−)] / (2 × step)。组名以加号连接，例如 h+d。代码读取 CSV 中的真实列名，例见 data/deltas.csv 与 data/groups.csv。只使用已知独立配对位置。输出的 deviation 是片内相对量。先检查 min_train_rank 是否等于参数数目，以及条件数、量值范围与跨结构预测，病态组合的数值不宜作物理量使用。

~~~text
python -B code/ph.py site field_01 --next
python -B code/ph.py site field_locked --finish
python -B code/spatial.py site field_map
~~~

## 结果核查与限制

教学复算用了三种结构、两组照明、四个波长，主网格 504 行记录。补充 96 行是在拟合工作点附近改变 k 的比例或平移。data/rcwa.csv 与 data/kalt.csv 保存结果。data/latent.csv 只在事后检验中使用。data/optional_split.csv 是额外的合成配对实验。

主结果里 G 采用等权对数最小二乘，E 是对称倍率误差。各列单位见讲义。先看峰值误差和留出预测，再比较数值截断。在与现场一样没有逐点真值时，优先报告不可区分的竞争机制。跨标记验证不能证明材料光学常数唯一。

## 可选重建

重画图片另需 Matplotlib 和中文字体，重新排版 PDF 另需 Windows 微软雅黑、Consolas、Pillow 与 ReportLab。code/draw.py 和 code/pdf.py 会更新配图和讲义 PDF。重跑教学 RCWA 还需要 [PH-Worked-Case](https://github.com/ychen1213/ChatGPT-Discussions/tree/323abcd97897d97efa437c51ccbe309366ee97ab/Mark-WQ-Mechanism-Diagnosis/PH-Worked-Case) 与 [Meridian 199ee94](https://github.com/ychen1213/meridian-optics/tree/199ee944d5e0126e6c6a52422f6324f57bbd7186)。前一版的界面实验见 [WQ-evidence](https://github.com/ychen1213/ChatGPT-Discussions/tree/ca00c0a709412af9c26c999090f66da4d34bc983/Mark-WQ-Kodiak-Research/WQ-evidence)。

在副本中配置 PH_WORKED_CASE 和 MERIDIAN_SOURCE 的绝对路径，保留原先的 02-rcwa 基准文件。rebuild_grid.py 与 rebuild_k.py 要求新输出 rcwa.csv、kalt.csv 还不存在。make_nodes.py 将主扫描压成九列输入，并重写示例计划。教学空间扫描 deltas.csv 使用 extra.csv 和 kalt.csv 的正负方向，在 q=0.064 作强度混合。这些工程只在重新求解电磁场时需要。
