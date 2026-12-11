<a id="legacy-creator-contact-input-and-ownership-probes"></a>

# 旧版 Creator 接触、输入与所有权探针

[English](0026-creator-legacy-contact-lifecycle.md) | 简体中文

状态：源行为观察辅助工具；产品不安装目标接触、控制器或所有权适配器。

<a id="source-fixture"></a>

## 源夹具

采用[规范 0025](0025-chipmunk-motion-phase.zh-CN.md)的源/构建版本。每例使用全新、只读发布页面，固定 `Math.random=()=>0.5`，等待场景/空间就绪，浏览器无错误。

<a id="contact-observations"></a>

## 接触观察

`tests/engine/creator1_chipmunk_contact_probe.js` 接收 `floor`、`bullet-meteor`、`tangent` 或 `bullet-floor`，按 1/60 推进真实源组件 60 步，记录移除调用相对 Space.step 的阶段及效果创建。音频调用仅拦截记录事件，播放另验。

捕获回调 tick、效果位置、形状/刚体成员及每次移除阶段。近切线夹具有 0.001 单位重叠，不证明精确接触或分离边界行为。

目标适配器须保留事件时间、前一显示位置依赖及步后删除。持续接触响应与破坏性事件分开验证，覆盖擦肩未命中、同时接触、回调顺序、运行时增删及可变帧率。

<a id="input-and-ownership-observations"></a>

## 输入与所有权观察

`tests/engine/creator1_input_lifetime_probe.js` 记录键盘转换、发射原点/速度/刚体及精灵角度、视觉退场与独立刚体是否仍在；恢复引擎帧观察延迟销毁。

夹具覆盖最后按键决定角速度、释放任一方向停止、配置角度限制、9999/10000 毫秒生命边界及节点退场后刚体保留。声明目标等价前，还需比较之后碰撞及所有者清理。

<a id="reports"></a>

## 报告

随迁移输出保留源身份、探针哈希、浏览器错误及实际观察。源观察与目标验收分开。细微图像差异不能豁免时序、碰撞或所有权失败。
