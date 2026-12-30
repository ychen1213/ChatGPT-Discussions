# 三种 Mark 的 CCA、非线性流形和物理机制验证

先双击 [离线讲义.html](离线讲义.html)。同一份内容也可用 [研究与实施.md](研究与实施.md) 阅读。讲义内有两个交互实验，分别切换验证晶圆、Mark 组合和相关方向，以及轮流隐藏一种 Mark 后的绝对 WQ 预测。图、数据和脚本已内嵌，只有外部文献链接需要联网。

本包全部是教学数据，与公司逐点数据隔离。旧数据来源为此前的 [Inline WQ Discovery](https://github.com/ychen1213/ChatGPT-Discussions/tree/main/Mark-WQ-Inline-Discovery) 与 [PH Worked Case](https://github.com/ychen1213/ChatGPT-Discussions/tree/main/Mark-WQ-Mechanism-Diagnosis)。有直接复制的训练、验证和旧仿真库，有新增的仿真和统计计算。第一色近零，教学分析未使用。t、q、n、k、各膜厚和量测定义均为教学假设。计算代码不连接外部服务。

## 1　完整复算

在解压目录中打开终端，使用 Python 3.10 或更高版本和 NumPy。输出使用尚不存在的文件夹。无需 RCWA 求解器即可重跑全部数值分析。

~~~sh
python -B code/study.py --demo --out replay
~~~

重放读取 data 中的原始 WQ 和仿真状态，计算 CCA、整片重抽、通道组合、二次检验、Isomap、候选排序、轮流遮住一种 Mark、正向曲面插值与拟合、加噪反例和机理区分程度。将 replay 里的 CSV 与 results 比较。浮点环境不同会引起末位差异，近简并轴可能翻转。latent.csv 只用于教学真值核查，独立于排序和曲面估计。

- 首先读 [相关结果](results/cca/correlations.csv)、[弯曲检验](results/cca/curvature.csv) 和 [只动高度的反例](results/challenges/is_cc2_a_bend.csv)。
- 接着读 [绝对和波动误差](results/blind/summary.csv)、[逐色预测](results/blind/predictions.csv) 和 [选出哪些候选](results/blind/selection.csv)。
- 最后读 [厚度与 k 的逐片比较](results/design/by_wafer_summary.csv)、[无法被其他参数模仿的响应](results/design/direction.csv)、[独立直接计算](results/extension/direct.csv) 和 [加噪检验](results/extension/summary.csv)。

## 2　在公司仅用 PH 点表

把已清洗、同位置配对、按晶圆拆分的 train.csv 和 test.csv 放进新建的 site 目录。不要使用教学 data 目录。按机台、版本、方向和量测定义分组。一个位置一行，第一行写列名，参考 [合成样例](data/train.csv)。

~~~text
wafer,site,x,y,S2,S3,S4,P2,P3,P4,D2,D3,D4
~~~

- wafer 为跨批次唯一的晶圆编号。site 为设计位置编号。x、y 是配对后的设计坐标，两个方向使用同一单位。每片至少 3 个位置，训练和验证各自的总位置数减晶圆数至少等于总通道数。这只是运行下限，少量片不足以做可靠推断。不能把同一晶圆拆到两边。
- S、P、D 依次为 BF Segment、BF Polar 和斜向分段普通 Mark。三个 Mark 的颜色编号应一致，至少两个可靠、线性独立的颜色。若第一色有效，可同时补 S1、P1、D1。列名大小写要一致。通道后的数字代表颜色序号，不是数值波长。
- 输入严格为正、单位一致的原始 WQ。事先处理低于检测限、失锁、重复测量和位置偏移，保留失败率记录。程序不做任意插补。不要先取对数或把每色除以自己的均值。公司模式不需要 latent.csv、repeats.csv 或厚度表。

~~~sh
python -B code/study.py --src site --out site_results
~~~

读取 site_results/geometric_means.csv 和 cca 目录。只有点表时，验证稳定共享方向、扣曲率后的残留、通道冗余和新片预测即可。要加 Isomap，在命令末尾追加 --isomap。示例使用稠密距离图，需要至少 4 片训练晶圆、至多 1000 个训练位置。过大的数据先按完整晶圆抽样，或先跳过此可选对照。连通性不足时先检查分层，已完成的其他步骤仍可使用。

## 3　引入自己的仿真

### 3.1　五个状态的候选

参考 [候选示例](results/scan/candidates.csv)。示例文件为 22 组缩小版。完整 671 组由教学模式读取原始仿真库并按正交响应混合生成。外部输入逐个候选给出以下五行，列名及其余颜色列与实际表一致。

~~~text
case,side,S2,S3,S4,P2,P3,P4,D2,D3,D4
~~~

每个 case 使用同一套候选光谱和光学条件，side 为 base、hm、hp、dm、dp，分别为基准、第一参数负步、正步、第二参数负步、正步。一个扰动下三个 Mark 都要输出原始 WQ。每个参数步长正负对称，同一列扰动对三个 Mark 使用相同物理定义。示例用 h 和 d，也可把第二列依次换为比例 k、侧壁角等，不同假设使用不同 case 名。外部模式的响应列以扫描步长为单位，不会自动换算成 nm。

~~~sh
python -B code/study.py --src site --out site_models --cases site/candidates.csv
~~~

关注 blind/selection.csv。known 表示用于选择和标定的两个 Mark，held 为被预测的 Mark。held_mean 是验证晶圆平均对数上的误差，held_wave 是预测片内波动的误差，held_by_wafer 按每片均值计算。盲选依赖在外部提前固定的候选集合。比较新机制时按实际物理约束缩减或扩展范围，保留另一批数据做最终验证。link/ranking.csv 使用三对 Mark，是另一项总体诊断。

### 3.2　曲线与曲面

参考 [两张曲面](results/library/surfaces.csv) 和 [扩展的 k 曲面](results/extension/wide.csv)。表头如下。

~~~text
case,h,a,S2,S3,S4,P2,P3,P4,D2,D3,D4
~~~

每个 case 用独立的完整矩形网格。h 是围绕名义结构的相对高度，取至少 5 个间距相等、关于 0 对称的奇数个值。a 取 −步长、0、+步长，单位由模型决定。示例 hd 为厚度 nm，hs 和 hs8 为 k 的相对百分数。保持 a=0 的高度曲线一致。单高度对照默认取排序后第一张曲面的中线。

~~~sh
python -B code/study.py --src site --out site_surfaces --surfaces site/surfaces.csv
~~~

可以同时指定 --cases 和 --surfaces。读取 physics/test_physical.csv，先看 boundary_fraction。经常撞界时，核查步长、物理范围和模型失配，再决定是否扩展。relative_fits.csv 是九通道一起拟合的相对位置，只用于检查分布。要比较两类响应并按晶圆重抽，需要自有的 hd、hs 两张曲面且基准相同。

~~~sh
python -B code/design_check.py site site/surfaces.csv site_design
~~~

所有程序输出 E 的单位为 100 倍自然对数均方根，link 中的传递误差为典型得分尺度，err_pct 为百分比。脚本不会根据教学阈值自动给真实材料定性。

## 4　可选的底层求解和图形重建

复算统计结果无需此步。新 RCWA 求解流程在 code/direct.py 与 code/extend.py，rcwa 下附教学结构和旧 forward.py 中所需的求解函数。另需原项目 Meridian 及其求解依赖，自研求解器未打包。在其 Python 环境中设置 MERIDIAN_SOURCE 为 Meridian 目录绝对路径，RCWA_OUTPUT 为新建的空目录绝对路径，然后依次执行下列脚本。默认并行 5 个进程，避免覆盖原始求解结果。

~~~sh
python -B code/direct.py
python -B code/extend.py
~~~

对比 direct.csv 和 extension.csv 时按 case、mark、轴和波长配对，进程完成次序不同可能导致行序不同。若想重建插图，另需 Matplotlib 和中文字体。重建讲义还需 markdown-it-py 与 latex2mathml。讲义的正文和交互代码面向随包的教学数据，不会自动给公司数据生成结论。

~~~sh
python -B code/figures.py
python -B code/lecture.py
~~~

SHA256SUMS.txt 列出随包文件校验值。重建图片或讲义后文件校验值可能改变。
