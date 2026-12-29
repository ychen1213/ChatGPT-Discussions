# BF Polar 的吸收膜与 Si 刻深扫描

**[下载单文件离线交互图](https://raw.githubusercontent.com/ychen1213/ChatGPT-Discussions/main/Mark-WQ-Mechanism-Diagnosis/BF-Polar-Height/BF-Polar-Height.html)** · [原始图表源文件](mark-height-test.html) · [返回 PH 诊断实训](../PH-Worked-Case/)

将 BF-Polar-Height.html 保存到本地，用浏览器打开即可。GitHub 的文件预览只显示源代码。离线版内嵌原图的四波长仿真数据和刻深插值公式，无需联网。原始文件保留对话环境中的绘图库引用。

第一次打开默认选择 635 / 850 nm、Si 刻深偏移 +2.50 nm。可切换到 532 / 780 nm，在 −5 至 +5 nm 范围调整两个波长共用的刻深偏移，观察同一个偏移能否同时复现两条光谱响应。

![635 nm 和 850 nm 的 WQ 变化量对比](preview.png)

基准吸收层 n = 1.80，k = 1.20，厚度为 100 nm。实线表示只把 k 改到 1.23，圆点表示只把膜厚改到 102.23 nm，虚线表示只改变 Si 刻深。变化量纵轴使用百分点，图下固定在 H = 280 nm 的百分数表示相对基准的变化率。

本图沿用独立的 RCWA 教学示例，与 PH-Worked-Case 三结构案例的默认吸收谱不同。图中不含公司实测数据。
