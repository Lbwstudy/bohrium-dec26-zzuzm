# 规范导出与文件检查技能包

## 好任务
解决科研图导出后物理尺寸、DPI、色彩模式、压缩或线宽不达标的问题。

## 好作品
单入口 `export_artwork.py` 调用 `make_figure()`，按要求精确导出 TIFF/PDF/EPS，并重新读取真实文件生成 `preflight.json`。

## 好效果
已在 300 DPI LZW TIFF 导出测试集上实测通过，实测尺寸、DPI 与压缩格式全部 `pass: true`。
