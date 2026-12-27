# PH 步骤三种 Mark 的离线实习

本包分成三类演练。case 目录对应图解实习，是主案例。evidence/polar 目录对应教材，是单个 BF Polar 的高度扫描。demo 目录是计划书的读表小样。

三种标记用 P、S、D 表示，依次为 BF Polar、BF Segment、斜向分段普通 Mark。所有数据由示例工程或教学程序生成。没有生产数据、真实机台标定或 Kodiak 实测常数。

## 先看哪一份

1. 在压缩包外完整解压，打开 03 图解实习。旁边的 04 交互实习可由现代浏览器本地打开，所有数据内嵌，无需联网或安装软件。依次点“默认库值”“仅调刻深”“刻深与膜厚”“训练最优”，观察误差中位数与最坏点。切换留出标记和增益假设，观察 k 是否稳定。
2. 读 01 教材第 3 至 9 页，手算光程、吸收、等效高度和曲线评分。第 10 至 14 页复核一个 k 与 d 的反例。第 15 至 18 页讨论可辨识性。
3. 带着 02 计划书和 templates 的空白表回到实际流程。只在获准的公司环境处理真实数据。使用独立的输入、结果目录，保留旧版和原始导出。
4. 本文件以下命令假设终端位于 PH-kit。Python 命令可换成本机指定解释器。输出目录应为新目录，避免覆盖。

## 无需再跑电磁求解的练习

只使用 Python 3.10 或以上的标准库即可跑通下列命令。自检包含重复键、非数字输入、波长、轴、完整性、批次分组、标记留出、异常读数与测试隔离。

~~~text
python -B check.py
python -B triage.py demo/observations.csv demo/grid.csv quickD --hold D
python -B case/walk.py --out case/run01
python -B case/stress.py --out case/run01/injection.csv
~~~

walk.py 用 case/rcwa.csv 重新生成整套合成读数、训练文件和预设对照，再检查只读训练表与加入测试数据的训练排名是否相同。stress.py 单独执行 4 种真相 × 3 档噪声 × 200 次的分类练习。随机种子分别为 171206 和 703。主案例的输入值在固定离散模型中生成，有意偏离部分拟合网格。模型误差并未充分模拟，不能把例中的复原误差当成现场精度。

### 首次自检标准

- 小样的 holdD 第一名为 mixture。测试批 D 的对数 RMS 约 0.002160。小样故意构造了两个可由倍率消去差异的候选。
- 图解实习有 2592 条读数、8 条异常、70 个完整配对。标记 D 留出时，前三批有效训练均值 424 个，验证批 D 有 68 个均值。
- 首选码 H284_K1230_D10000。候选的厚度编码需除以 100，k 编码除以 1000。训练对数 RMS 约 0.01358699。验证批 D 的绝对相对误差中位数约 0.441799%，最坏点约 2.204814%。这些数字仅供检查执行结果。

### 从图回到数字

| 图解实习 | 文件 | 使用方法 |
|---|---|---|
| 图 1 至 4 | case/results/observations.csv、pairs.csv、means.csv | 打开 A、W1、E01 的 P、532 nm 三次读数 |
| 图 5 至 8 | case/rcwa.csv、P_geom.npz、S_geom.npz、D_geom.npz、results/responses.csv | 选 job 20，确认单位与目标级次。几何文件来自同一基准工程 |
| 图 9 | evidence/polar/metrics.csv、aligned.csv、absorption.csv | 取 cap_k 和 verify_d，对 52 点重新打分 |
| 图 10 至 12 | case/results/means.csv、directions.csv、grid.csv | 核算 532 nm 的 P/S 与最佳共用倍率 |
| 图 13 至 14 | case/results/freezeD/ranking.csv、profile.csv、singular.csv | 固定一档 k，重新选 H 和 d |
| 图 15 至 16 | case/results/metrics.csv、models.csv、holdD/predictions.csv | 分别检查验证批、留出设计以及两者交集 |
| 图 17 | case/injection.csv | true 表示改变项，各输出列为 200 次中的判定次数 |
| 图 18 至 20 | case/results/truth.csv、convergence.csv、metrics.csv | 揭开生成条件，比较数值误差与验证结果 |

图解实习的批号 D 与标记代码 D 是两列。嵌入交互页的量测取自完整配对的逐点几何均值。页面按选择重新估计增益。它不接收外部数据或访问网络。

## 可选的矩阵诊断和绘图

需要 NumPy 才能运行下列前三条。第四条另需 Matplotlib 和中文字体，例如微软雅黑或 Noto Sans CJK SC。compare.py 和 angles.py 会更新 evidence/polar 下的衍生 CSV，建议从解压副本运行。图 17 默认读取包中已复算的 case/injection.csv。原始图另附在压缩包中的“案例图”目录。

~~~text
python -B evidence/polar/compare.py
python -B angles.py
python -B case/diagnose.py --results case/run01
python -B case/charts.py --results case/run01 --out case/charts01
~~~

diagnose.py 按随包附带的 case/rcwa.csv 计算六组有限扰动的向量长度、夹角和奇异值，读取指定结果目录的排名。需要重算另一套电磁模型时，先复制整个目录，再替换副本中的 rcwa.csv，并重新生成读数、诊断与图。请同步检查几何文件和图注。

## 如何接入自己的候选与量测

每个项目用单独目录，先复制 templates/observations.csv 和 grid.csv。模板按一行一个通道保存。用 UTF-8，CSV 表头必须保留。保留设备原始单位另表，计算用小数 WQ。不要把百分数再乘 100 写入。

- 一个 block 为一个 tool、recipe、stack，且同样的名义结构与波长定义。不同条件拆开。lot、wafer、pair 唯一标识三联位置。每一标记每色只取已确认的轴和级次。order 可用 p10 指 (1,0)，机台与仿真必须同义。P、S、D 各四个整数波长。840 与 850 不合并。
- 每次重测给独立 repeat。split 只用 cal 或 test，同一批不可跨两侧。可先只提供 cal。状态用 ok、floor、saturated、failed、missing。前者必须填有限正 wq。floor 列为非负下限，无可靠信息可空。读数在下限或以下不取对数。全部无有效校准组三联时停止。按原始表重新逐项核查。
- 每一候选在 grid.csv 恰好有相同的 12 个键。status 为 ok 才能参与。先在独立清单保存未完成和未通过审核的点。实际候选应经过计划书第 6 页的收敛检查。合成练习的 ok 只表示可用于程序教学。单次筛选不支持逐点变化的仿真表、加性背景或删失似然。
- 其余模板用作审计记录，不供筛选程序自动读取。manifest.csv 的最后一个波长为示例 850 nm。现场可按实改为 840 nm，并检查光学常数和偏振。保留每种结构自己的名义高度。pairs.csv 使用晶圆坐标。freeze.csv 记录独立测试前的约定。

~~~text
python -B triage.py my/observations.csv my/grid.csv my/resultD --hold D --gain color
~~~

--hold 可取 P、S、D，省略时三者全用于校准。--gain 可取 fixed、one、color，分别对应增益恒为 1、一个共用增益、每色共用增益。默认 color。--block 可指定一个可比组。请使用新的输出文件夹。

筛选使用完整三联位置，所以留出标记的可用状态会影响完整性筛选。它的数值不用于拟合。对每个位置、标记和颜色先求重复的对数均值。候选计分时各个均值等权。自由增益在对数域取训练差的平均。排名第一仅表示该离散网格内训练 RMS 最小，近似并列需保留。预测误差为预测除以观察再减一。监控完整组选择偏差与重复相关性。训练权重、先验、多层随机效应及统计区间需按真实误差模型另行分析。

## 可选的电磁全量重跑

完整光学重算依赖现有 Meridian 项目及其 Python 环境。包内保留生成脚本与原始结果，不包含求解器、专有版图或现场工艺。原计算使用工作区的 markstudio 0.3.1，输入工程在 research/BF-Polar-convergence/Polar-WQ-Check/Polar-115-70-control.json。PowerShell 示例给出的路径需对应本机实际工程。

~~~powershell
$env:MERIDIAN_SOURCE = 'D:\学习\光学\Meridian'
$python = Join-Path $env:MERIDIAN_SOURCE '.venv\Scripts\python.exe'
& $python -B case/rcwa_run.py --jobs 4 --out case/new_rcwa.csv
& $python -B case/walk.py --input case/new_rcwa.csv --out case/run02
~~~

450 个任务由三种标记各 145 个 20/4 任务和 5 个 28/6 任务组成，合计 1800 行。每种标记的 145 个任务包含 125 个网格点、7 个补充高度、3 个真值高度、4 个 n 扰动、6 个胶厚或侧壁任务。结果文件名必须与输入版本绑定。不要把不同工程的任务追加到同一个文件。Z、阶数、分区和辅助步长为教学设置，重点查看数值漂移。教材的 P 宽窗复算脚本与这 450 个任务分开，详见 evidence/polar/README.md。

## 建议记录的结论

记录训练和验证批、每种设计是否可比、对照模型、绝对与相对误差、近优候选集合、数值漂移和结论失效条件。只有在独立批次、合理的其他层偏差及更高精度设置下结论仍然稳定，才讨论可转用的参数范围。
