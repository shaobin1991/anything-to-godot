# Cocos2d-x output modes

English | [简体中文](cocos2dx-output-modes.zh-CN.md)

The prepared cocos2dx-2048 profile uses Godot 4.6.3 and GDScript. Its UI nodes are created at runtime by game.gd; Main.tscn contains the root and attached script. The editor therefore does not show the complete board/menu hierarchy before execution.

The profile outputs normal project, scene and script files. Code mode describes how nodes are constructed; it does not execute the original C++ in Godot. The sample report records omitted resources and behavioral differences.

Editable scene-asset output is not implemented. Current command syntax, supported input and verification steps are documented in the [sample guide](validation-inputs.md#cocos2dx-2048) and [spec 0002](../specs/0002-cocos2dx-2048-code-mvp.md).
