# 遗留代码 (Legacy)

此目录下的代码 **不再被新版应用使用**，仅作为历史参考保留。
**不要从新代码中 import 这里的文件**，新打包流程也不会包含它们。

| 文件 | 原作用 | 现状 |
|---|---|---|
| `main_new.py` | 旧的应用主入口（单一窗口 + 检测+图表） | ❌ 已被 `main_app.py` + `main_window.py` + 多页面架构替代 |
| `chart_analyzer.py` | 基于 CSV 的图表分析脚本 | ❌ 已被 `pages/history_page.py` 替代 |
| `ui_mainwindow_final.py` | Qt Designer 自动生成的 UI 类 | ❌ 已被新页面 + 侧边栏架构替代 |
| `mainwindow_final.ui` | Qt Designer 设计文件 | ❌ 同上 |
| `convert_ui.py` | 把 .ui 转成 .py 的工具脚本 | ❌ 不再需要 |

## 删除时机

如果未来 1-2 个月你确认新版本一切稳定，没有需要回看的代码，
可以直接删掉这个 `_legacy/` 文件夹：

```bash
rm -rf _legacy/
```

或者保留作为存档。
