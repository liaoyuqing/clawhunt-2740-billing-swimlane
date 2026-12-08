# 字体与许可证说明

## 结论

- **仓库不包含任何字体文件**。渲染时只读取本机已安装字体，字体程序不进入版本库。
- PNG 是位图，不携带字体程序；PDF 由 reportlab 以子集（subset）方式嵌入字形，仅用于保证该 PDF 在
  未安装中文字体的机器上正常显示。
- 若客户环境要求完全不使用系统商业字体，可改用开源字体重新构建（脚本已内置候选顺序）。

## 本机渲染所用字体

| 用途 | 字体 | 来源 | 许可 |
| --- | --- | --- | --- |
| 正文与标题 | Microsoft YaHei（微软雅黑） | Windows 自带，`C:\Windows\Fonts\msyh.ttc` | 商业系统字体，随 Windows 授权使用，**不可再分发** |
| 加粗标题 | Microsoft YaHei Bold | `C:\Windows\Fonts\msyhbd.ttc` | 同上 |

使用方式：`src/fonts.py` 在渲染时按路径读取系统字体（`PIL.ImageFont.truetype`、
`reportlab.pdfbase.ttfonts.TTFont`），不复制、不打包、不提交到仓库；构建机已具备该字体，
因此产物无需附带字体即可复现。

## 无该字体时的替代方案

`src/fonts.py` 的候选顺序为：

1. `msyh.ttc` / `msyhbd.ttc`（Windows 自带）
2. `NotoSansSC-Regular.otf` / `NotoSansSC-Bold.otf`（开源，SIL Open Font License 1.1）
3. `SourceHanSansSC-Regular.otf` / `SourceHanSansSC-Bold.otf`（开源，SIL OFL 1.1）

也可通过环境变量指定字体目录：

```powershell
$env:CLAWHUNT_FONT_DIR = "D:\fonts"   # 目录内放上述任一字体文件，重跑 python build.py
```

`reportlab` 以内嵌子集方式写入 PDF；如客户要求 PDF 不嵌入任何字体，可在 `src/render_pdf.py` 中
将 `pdfmetrics.registerFont(TTFont(...))` 换成 `registerFontFamily` + 标准 PDF 字体回退，但中文将
依赖阅读端字体，显示效果不可控，故默认选择嵌入。

## 图标与图形

时钟、菱形、圆角矩形、便签等图形全部由 `src/scene.py` 以矩形 / 多边形 / 椭圆绘制，未使用第三方图标库，
不涉及额外许可。

## 依赖库许可

| 库 | 用途 | 许可 |
| --- | --- | --- |
| Pillow | PNG 渲染 | MIT-CMU |
| reportlab | PDF 渲染 | BSD-3-Clause |
| openpyxl | xlsx 输出 | MIT |
| pypdf | PDF 自检 | BSD-3-Clause |
| lxml | drawio XML 自检 | BSD-3-Clause |
| pytest | 测试 | MIT |
