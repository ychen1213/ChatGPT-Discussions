# 三种 Mark 的 WQ 偏差从哪里来

**[下载完整 ZIP](https://github.com/ychen1213/ChatGPT-Discussions/raw/refs/heads/main/Mark-WQ-Mechanism-Diagnosis/PH-Worked-Case/PH-Worked-Case.zip)**　·　[阅读 33 页 PDF](PH-WQ-Guide.pdf)　·　[图文教材 Markdown](教程.md)　·　[返回第一阶段原文](https://github.com/ychen1213/ChatGPT-Discussions/tree/main/Mark-WQ-Mechanism-Diagnosis)

你手上有三种 Mark 各自的代表性截面，也有 PH 步骤带晶圆号和位置的逐点四色 WQ。没有逐点膜厚，吸收层光学常数和机台归一化也不确定。该先改哪个参数，怎样知道自己并没有调错？

本案例用 **294 次四色三维 RCWA、18 片合成晶圆、9,288 行模拟导出记录** 做一次可以复核的完整诊断。三套教学几何对应 BF Segment、BF Polar 和带斜向 Segment 的普通 Mark。Trial100 只是高吸收替代膜。全部仿真设置、配方、波长、异常点、噪声与 5% 容差为教学设定。没有公司 TEM、生产点表、专用机台标定或实际 Kodiak 光谱。

## 先双击“开始实训.html”

下载 ZIP 并解压到同一目录，双击 [开始实训.html](开始实训.html)。GitHub 文件预览不会运行程序。本地浏览器中不需要服务器、Python 或联网。左侧按七步切换，程序将示例填入原来的两个离线页面。先自己看表，再展开“核对本步结果”。用“看输入”检查表头，用“重算本步”恢复案例。切换步骤不保留修改。

![七步实训的第一屏，导入 T 组 408 个位置并比较三个 Mark 的共同倍率](实训预览.png)

## 教材的阅读顺序

|PDF 页|实际操作|检查点|
|---|---|---|
|2–7|按截面建模、查看矢量边界、手算衍射效率与 WQ|[三种结构与材料](01-input) · [逐波长求解输出](02-rcwa/fine.csv)|
|8–10|从一行主测、一次复测开始，核对坐标和弱信号|[原始长表](03-calibration/raw.csv) · [清洗统计](03-calibration/summary.csv)|
|11–17|运行 PH-first，计算倍率下界，交换结构做偏振外推，扫描吸收谱|[逐点表](03-calibration/sites.csv) · [基准](02-rcwa/step1.csv) · [正交](02-rcwa/step2.csv) · [候选](02-rcwa/short.csv)|
|18–21|运行 PH-sites，分析片内图，遮住整色或一类 Mark|[正负扰动](05-results/responses.csv) · [独立晶圆逐点表](04-validation/sites.csv)|
|22–23|检验高度等效和 343 组独立刻深，逐点还原预测|[高度组合](05-results/independent_heights.csv) · [预测值](04-validation/predicted.csv)|
|24–25|冻结参数和倍率，在留出晶圆只看直接误差，再改截断阶数|[冻结值](05-results/frozen.csv) · [留片结果](04-validation/direct.csv) · [数值复核](05-results/stress.csv)|
|26–29|揭盲、故意制造误判、对比额外试验，写出六机制判断表|[对照](05-results/controls.csv) · [单独的试验](06-reveal/test.csv)|
|30–33|从空目录复算、批量仿真、接入公司数据、复核依据|[源代码](code) · [原始离线工具](tools)|

## 手工练习

1. 用 [PH-first.html](tools/PH-first.html) 的“现场输入”，固定 T 组 sites.csv，依次更换 step1、step2、short 三张表。对正交偏振检验，S 与 P、S 与 D 两种配对都要看。
2. 用 [PH-sites.html](tools/PH-sites.html) 的“现场输入”，上框为 T 组 sites.csv，下框为 responses.csv。示例单次噪声填 0.837 个对数点。上框改为 V 组逐点表，比较六次遮挡。
3. 回到 PH-first，使用 V 组 sites.csv 和冻结后的 frozen.csv。**只看直接误差列。** 右边的 E 再次允许重估每色倍率，不能用于判断原样预测是否成功。
4. 先把判断写下来，再看教材第 25 节与 06-reveal。只靠主案例，机台倍率和光谱仍有混淆。第 27 节另外增加已知膜厚差的独立教学试验，现场没有这项数据时不能借用该结论。

## 从数据复算

在解压目录打开终端。重放已保存的全波结果只需 Python 3.12 和 NumPy。输出到新的子目录，保留原表。

~~~powershell
python -X utf8 -B code/replay.py replay-01
~~~

复算先用 12 片训练数据，再读取 6 片验证数据。核对 59 份 CSV，包含复制的输入。训练预测表的 SHA-256 在本次运行中为 `6afe12b0d76b68492d4223fbe47d376b85ae11c16dee700a2dd77c38ec3af62b`。不同数值库可能改变末位，复算以数值容差检查。

现场可单用 [field.py](code/field.py) 将已按版图配对、统一字段的长表转换为网页输入。使用 [freeze.py](code/freeze.py) 将训练选中的候选与倍率冻结，支持不等点数和 block。**不要把公司数据提交到公开仓库。** 现场字段、参数和命令详见 PDF 第 32 页。

## 运行环境与限制

- 主算例使用 Python 3.12.13、NumPy 2.5.5、grcwa 0.1.2 及 [Meridian 固定版本](https://github.com/ychen1213/meridian-optics/tree/199ee944d5e0126e6c6a52422f6324f57bbd7186)。重新做 RCWA 需另备该源码及依赖，ZIP 已含仿真结果。导出工程、调用求解器和轨迹说明见 PDF 第 31 页。
- [ui.cjs](code/ui.cjs) 用 Node、Playwright 和 Chrome 断网运行原网页，核对 180 个遮挡 RMSE 并保存截图。[ui.json](05-results/ui.json) 保留界面数值。[lab.py](code/lab.py) 重建七步入口。
- [figures.py](code/figures.py) 与 [plots_results.py](code/plots_results.py) 使用 Matplotlib 生成数据图，可通过 CJK_FONT 指定中文字体。[book.py](code/book.py) 使用 ReportLab、Pillow 和 Windows 字体将教程.md 排成 PDF。
- 仿真库实际求解电磁场。逐点量测用隐藏参数处的 RCWA 对数二阶近似生成，附独立联合扰动校验。教学的隐藏设置与诊断程序分开。截断敏感性足以影响候选排序，输出不能用作真实材料常数或机台偏振的标定。
- [文件校验表](SHA256SUMS.txt) 覆盖包内各交付文件，排除校验表自身和压缩包。原章节与此前压缩包均保留。
