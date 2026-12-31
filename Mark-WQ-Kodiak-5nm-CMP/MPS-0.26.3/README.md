# MPS 0.26.3 · Kodiak 四波长复算

使用 Mark Process Studio 0.26.3 时，从[专用工程包](Kodiak-5nm-MPS-0.26.3.zip)的 jobs 文件夹打开工程。S、P、D 分别代表 BF Segment、BF Polar 和普通周期 45° Segment。要看工艺设置和四波长曲线，请在完整解压后打开 index.html。只读交互图无需安装程序。

## 为什么单独提供一份工程

Meridian 0.3.3 的原始工程使用了 MPS 0.26.3 无法解析的 `target.profile_revision`。本包处理的是这个实验中已核实 `profile_revision = 0`、`polar_depth = MAIN` 的 45 个工程及 3 个基础模板。仅移除 Meridian 的顶层程序标记和该版本字段，保留目标几何、工艺步骤、材料、光学参数和层间传递率。其他形貌版本不应直接套用这一处理。

## 两版核对

- 用两个正式 wheel 分别加载各自的 48 份 JSON 并生成几何。在每份工程最后四个工艺状态，沿单胞宽度和高度分别等分成 193 和 9 份，取各小格中心的顶面高度。共比较 333,504 个高度值，最大差为 0 nm。见[逐工程记录](compatibility.csv)。
- 用 MPS 对 jobs 内 45 个工程重新计算 532 Y、635 X、780 Y、850 X，按同名工况匹配 Meridian 原表。固定 M = 20、N = 4，矩形 U/S，Normal，法向步长 2 nm，快速 Z。180 个 WQ 的最大绝对差为 **9.919e-14**，单位为 WQ 小数。见[逐波长记录](cross-rcwa.csv)。
- 上述结果验证这组工程的跨版本复现。其他阶数沿用原始研究数据。该验证不涵盖材料参数、真实工艺形貌或高阶收敛性。

如需独立复算，请用安装了 MPS 0.26.3 wheel 及其依赖的 Python 3.12 环境，在解压目录运行下列命令。输出文件名应为尚未使用的新文件名。

```powershell
python verify_mps.py new_comparison.csv
```


[返回全部资料](../README.md) · [Meridian 工程与原始汇总](../Kodiak-height-5nm/README.md)
