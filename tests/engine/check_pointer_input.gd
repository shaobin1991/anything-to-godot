extends SceneTree
const Pointer = preload("pointer_input.gd")
var pointer
var button: Button
var clicks := 0
var checks: Array = []
var failed := false
func _initialize():
 root.size = Vector2i(640,360)
 root.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
 root.content_scale_size = Vector2i(640,360)
 root.unfocusable = true
 call_deferred("run")
func record(label: String, passed: bool):
 checks.append({"name":label,"passed":passed})
 failed = failed or not passed
func send(point: Vector2, pressed: bool):
 pointer.dispatch(point,pressed)
 await process_frame
 await process_frame
func finish():
 FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE).store_string(JSON.stringify({"passed":not failed,"checks":checks},"  "))
 quit(1 if failed else 0)
func run():
 button = Button.new()
 button.position = Vector2(128,128)
 button.size = Vector2(160,48)
 button.pressed.connect(func(): clicks += 1)
 root.add_child(button)
 await process_frame
 await process_frame
 pointer = Pointer.new(root)
 var inside := button.get_global_rect().get_center()
 var outside := Vector2(1,1)
 if "--negative-press" in OS.get_cmdline_user_args(): button.action_mode = BaseButton.ACTION_MODE_BUTTON_PRESS
 await send(inside,true)
 record("press-alone-no-click",clicks==0)
 if failed:
  finish()
  return
 await send(outside,true)
 await send(outside,false)
 record("release-outside-no-click",clicks==0)
 await send(outside,true)
 await send(inside,true)
 await send(inside,false)
 record("press-outside-release-inside-no-click",clicks==0)
 await send(inside,true)
 await send(outside,true)
 await send(inside,true)
 await send(inside,false)
 record("leave-reenter-release-click",clicks==1)
 button.disabled = true
 await send(inside,true)
 await send(inside,false)
 record("disabled-no-click",clicks==1)
 button.disabled = false
 await send(inside,true)
 button.disabled = true
 await send(inside,false)
 record("disabled-while-held-no-click",clicks==1)
 button.disabled = false
 await send(inside,true)
 await send(inside,false)
 record("ordinary-release-click",clicks==2)
 finish()
