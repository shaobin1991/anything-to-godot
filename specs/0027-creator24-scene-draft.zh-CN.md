<a id="creator-24-inspection-and-static-2d-scene-drafts"></a>

# Creator 2.4 检查与静态2D场景草稿

[English](0027-creator24-scene-draft.md) | 简体中文

文本诊断区分NONE/内容尺寸、SHRINK和RESIZE_HEIGHT。静态草稿保留保存的几何，不实现运行sizing/父reflow；赋值、本地化和Layout需适配及实际显示边界检查，wrap不等于布局一致。

范围：project.json声明 `engine: cocos-creator-js` 和2.4补丁版本；3.x通过package.json独立支持。.fire为序列化对象数组，读本地引用、压缩脚本UUID及递归元数据，不执行脚本或改源。

`draft-creator2d --source SOURCE --output NEW_DIRECTORY` 生成Godot4.7、不依赖GDScript玩法的静态资产。保留层级、局部2D位移/转角/scale、active、颜色/alpha、源身份和组件记录。支持PNG/JPEG frame、plist纹理间接、简单顺时针旋转帧、trim锚点/offset、九宫格、plain label和按钮区域。crop不能改变节点位置。回调只保留元数据，不执行/翻译任意JS。

诊断未解析frame、旋转sliced、未知组件、非2D、widget/layout、裁剪和玩法需求。成功草稿不是可玩/等价迁移；引擎执行、回调、动画、物理和服务需另做，不改变通用能力报告。

无初始frame精灵也给含组件索引advisory，保留静态renderer省略，不猜纹理或缺资源；可能运行赋值或有意为空，需要查实际调用。

导出 `sprite-frames.json`：UUID索引几何与源纹理，包括未被保存renderer引用的帧。复制已解析依赖并哈希。别名保留UUID列表，不静默最后写入获胜；记未知帧/版本。清单不证明赋值执行，报告 `sprite_frames` 指向它。

未执行自定义组件显式null的public属性给建议，排除引擎 `node`、private、缺失和其他falsy；含组件索引及排序 `properties`。null不证明required/缺资产，可能可选或由代码赋值，不失败、不推断或替换。它属于draft-creator2d，不是inspect运行验证。

输出新建且在源和产品外，原子stage，索引源哈希与节点路径，保留资产来源。拒绝坏引用、层级环、逃逸路径、非法数值变换。自有夹具覆盖transform/trim/disabled/转义/层级/未知资产；真实Godot解析加载与离线分开，未做注明。

sizeMode在组件几何前应用到共享节点内容尺寸：CUSTOM=0、TRIMMED=1（缺省）、RAW=2。与trim独立，作者/frame/raw尺寸及两种trim组合分别测。

文本：受限overflow保留 `_enableWrapText`，原生wrap带fallback断行；NONE不wrap。SHRINK给诊断，因为wrap不实现字号缩减。字体度量、动态布局和源断行一致性仍需运行验收。
