# 第三版　TEM 约束下的 Mark 光学常数反演

**研究问题**　已知 BF Polar、BF Segment 和斜向分段普通 Mark 各自的截面，只有 PH 四色 WQ 时，能把 Kodiak 的 n、k 与未知机台响应分开到什么程度？

[48 页合订本](Mark-WQ-第三版.pdf)　·　[完整 Markdown](Mark-WQ-第三版.md)　·　[数据字典与复算边界](数据字典.md)

第三版保留第二版的高度等效、盲测和独立验证思路，重新围绕已知几何、强度比、任意幅度的材料偏差和可辨识性组织三册。实际的材料偏差和机台响应没有预设答案。数值图取自示例结构上的电磁求解与合成读数。没有现场截面、机台数据或 Kodiak 实测常数。

## 推荐三条阅读路线

| 目的 | 合订本页码 | 独立分册 |
|---|---|---|
| 理解三种标记能提供多少信息 | 1 至 18，重点第 6 至 12 页 | [理论 PDF](01-TEM约束下的Mark光学常数反演.pdf) · [文字版](01-TEM约束下的Mark光学常数反演.md) |
| 把现场 TEM、材料与量测交给仿真团队 | 19 至 32，重点第 21 至 27 页 | [计划 PDF](02-三种Mark的PH反演实施计划.pdf) · [文字版](02-三种Mark的PH反演实施计划.md) |
| 用数字检查多解和错误归因 | 33 至 48，先看第 39、41、46 页 | [实习 PDF](03-从十二个WQ读数到候选光学常数.pdf) · [文字版](03-从十二个WQ读数到候选光学常数.md) |

各册另附可编辑 Word 文件。目录中的 fig 文件夹供 Markdown 引用。复制 Markdown 时请保留相对路径。第二版的 HTML 程序与原有文件仍在原目录。第三版的二维算法作为独立 Python 脚本提供，无需改动第二版项目。

## 最值得先看的一组对照

![三个分支的回算和冻结验证](fig/branches.png)

在 780 nm 的教学数据上，三种不同的 n、k 和共用倍率都能解释 H = 280 nm 的 P、S、D。经过三次局部校正，三支的去倍率误差 E 都低于 0.0005。保持各自的 n、k 和 G，计算新的 H = 284 nm 几何，S 的有符号误差分别为 +0.00084%、+4.44269% 和 +7.53951%。[直接查看三支结果](case/scores/branches.csv)。

这个对照展示了新增已知几何的作用。若只把求解截断换成另一档，部分波长就找不到交点。因此示例中的材料取值不能用于现场定值。参考[加阶与几何敏感性数据](case/results/diagnosis.csv)。

## 用保存的数据复算

在完整解压后的 case 文件夹中打开终端。计算使用 Python 3.10 或更高版本、NumPy。出图另需 Matplotlib。下面每一条都用新的输出目录，不修改原始教学表。

~~~text
python -B invert.py results/grid.csv results/obs.csv myfit
python -B maps.py results/grid.csv results/obs.csv mymaps --refs results/refs.csv
python -B study.py exercise
python -B score.py exercise three myscore
~~~

1. 第一条读取 2028 行网格和 12 行量测，输出 corrections.csv、summary.csv、roots.csv 和 profile.csv。检查孤立根数应依次为 1、1、3、1。检查 780 nm 的三个 k 约为 0.72064、0.76012 和 0.86265。
2. 第二条另存四色 contours.png，蓝实线表示 P/S，橙虚线表示 D/S。白圈是插值根，红叉是无孤立根时的最低采样点。绿细线为 E 筛选边界。颜色只用于看形状，数值以表格为准。
3. 第三条从原始 RCWA 结果生成教学读数，分别完成原始、读数微扰、改变精度、厚度偏差四组反演。还会读取随包的 recheck_raw.csv，对冻结候选的已有求解结果重新评分。
4. 最后一条从保存的分支复算和冻结数据计算两张验证表。确认 myscore/branches.csv 包含三个分支，myscore/models.csv 包含四个模型。验证目标没有用于反演或校正。

## 使用现场数据

请先阅读[数据字典](数据字典.md)。填写 [TEM 分层记录](templates/tem_layers.csv)、[PH 原始记录](templates/raw_ph.csv)、[加阶记录](templates/convergence.csv) 和 [冻结表](templates/freeze.csv)。实际计算读取 [仿真网格](templates/grid.csv)、[已核准的十二项读数](templates/obs.csv) 和可选的 [逐色参考值](templates/refs.csv)。把数值文件放在独立目录，以下以 case 为工作目录。

~~~text
python -B maps.py mygrid.csv myobs.csv run01 --refs myrefs.csv --screen 0.5
~~~

0.5 为案例筛选线。应根据实际可靠误差和决策需求重新设定。输出中的代表解按离参考点最近的规则选出，用于演练。材料库可能偏离很多，务必一起看全部候选、边界和剖面。真正的电磁回算仍需现场求解器。程序不读取 TEM 照片，不联网，也不会更新正式材料表。
