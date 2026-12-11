# 一条命令准备、检查与导出参考工程

[English](sample-pipeline.md) | 简体中文

`run-sample` 连接预制迁移、新编译的原版逻辑、目标检查及可选 Web 导出。目前仅接受固定的 `cocos2dx-2048` 配置。Godot 玩法适配已预先编写；该命令不翻译新 C++ 工程，不调用模型。新项目需要 agent 补齐未覆盖行为后，才能接入可重复执行的流程。

## 运行

此命令需要已准备好的匹配参考配置。玩法模板不随安装包分发，仅下载上游源码无法取得这些模板。没有该配置时，应使用源码检查与 Agent 移植工作流。

按[验证输入](validation-inputs.zh-CN.md#cocos2dx-2048)提供匹配源工程、外部配置、Godot 4.6.3 和可用的 C++17 编译器。MSVC `cl` 需要已配置的开发者终端；其他编译器使用 GNU 风格的 `-std=c++17` 和 `-o` 参数。命令不安装工具、修改 PATH 或下载导出模板。

```sh
anything-to-godot run-sample cocos2dx-2048 \
  --source /games/original \
  --output /ports/verified-game \
  --workspace /work/sample-run \
  --godot /tools/godot \
  --cxx /tools/g++ \
  --export-web
```

运行前设置 `ANYTHING_TO_GODOT_VALIDATION_ROOT`。`--output` 必须是新目录，且与输入和暂存目录独立。固定工作区由工具管理，保留最新报告和日志，成功／失败均删除临时 `work/`。已有或人工编辑的成果不会被覆盖。不加 `--export-web` 可在没有导出模板时完成检查。Godot 进程全部 headless，不自动打开窗口或预览服务器。

## 输出与失败

- `project/`：干净可编辑的 Godot 工程及许可声明。
- `checks/`：提取的原版 C++／声明、新参考用例、正向和错误对照回执、引擎声明及日志。
- `web/`：可选 Web Release 文件及可直接访问的许可声明。通过本地 HTTP 服务器访问，不能仅双击 HTML。
- `run-report.json`：阶段状态、源／配置／工具哈希、引擎／编译器身份、对照结果和范围。

非零退出表示请求流程未完成。失败不发布成果包，查看固定工作区的 `run-report.json` 和 `logs/`。即使阶段退出零，脚本／导入错误、缺失或异常回执也会导致失败。故意改错的计分实现必须被检出。干净工程及导出不包含注入的测试脚本、参考用例或原生对照程序。

## 通过说明什么

命令重新提取和编译原版棋盘移动／终局判断，使用最小非渲染 Card 桩。对照 4,028 个确定性棋盘用例，再检查目标菜单进入、初始化、方向输入、计分、生成条件、隔离的纪录存储、终局过渡及重开。不假设原／目标随机流一致。

这些检查覆盖逻辑和目标事件路径，不证明原生 Cocos 渲染／输入等价。音频和原字体仍是明确缺口。Web 状态仅为 `exported`，不冒充浏览器验收，须另外做交互和图像检查。任意游戏、其他配置／引擎版本、设备输入和移动端打包需要补充合约及证据。参见[规范 0038](../specs/0038-sample-pipeline.zh-CN.md)与[参考记录](validation/cocos2dx-2048.zh-CN.md)。

使用 `--export-web` 时，外部配置目录还须提供 `web-font.ttf` 与 `WEB_FONT_LICENSE.txt`。工程携带已获许可的字体，Web 导出选用该字体，避免中文界面依赖桌面系统回退；可编辑工程保留原生字体回退。导出副本先导入，再启用字体覆盖，因为启动主题初始化早于冷资源导入。命令记录字体哈希并保留声明，仍须在浏览器检查所需字形；不声称原字体等价，也不因文件名存在就判定已获得许可。

冷导入顺序规则限定 Godot 4.6.3：[ThemeDB 启动初始化](https://github.com/godotengine/godot/blob/4.6.3-stable/scene/theme/theme_db.cpp)会加载配置的工程字体。流水线先导入，再启用该设置，并拒绝观察到的加载错误；回归测试检查此顺序。
