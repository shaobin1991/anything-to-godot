# Compare effective damping after physics-space attachment, not property getters.
extends SceneTree
var bodies: Dictionary = {}
var traces: Dictionary = {}
func _initialize():
 call_deferred("run")
func configure(body: RigidBody2D, amount: float):
 body.linear_damp_mode=RigidBody2D.DAMP_MODE_REPLACE
 body.angular_damp_mode=RigidBody2D.DAMP_MODE_REPLACE
 body.linear_damp=amount
 body.angular_damp=amount
func run():
 for mode in ["early","late","reapply","zero"]:
  var body:=RigidBody2D.new()
  body.gravity_scale=0
  body.can_sleep=false
  body.collision_layer=0
  body.collision_mask=0
  var collider:=CollisionShape2D.new()
  var shape:=CircleShape2D.new()
  shape.radius=1
  collider.shape=shape
  body.add_child(collider)
  if mode in ["early","reapply"]:configure(body,.05)
  root.add_child(body)
  if mode=="late":configure(body,.05)
  elif mode=="zero":configure(body,0)
  elif mode=="reapply":
   body.linear_damp_mode=RigidBody2D.DAMP_MODE_COMBINE
   body.angular_damp_mode=RigidBody2D.DAMP_MODE_COMBINE
   configure(body,.05)
  body.linear_velocity=Vector2(10,0)
  body.angular_velocity=1
  bodies[mode]=body
  traces[mode]=[]
 for tick in 21:
  await physics_frame
  for mode in bodies:
   var body:RigidBody2D=bodies[mode]
   traces[mode].append({"linear":body.linear_velocity.x,"angular":body.angular_velocity})
 var matched:=true
 for tick in traces.late.size():
  for key in ["linear","angular"]:
   matched=matched and abs(traces.late[tick][key]-traces.reapply[tick][key])<0.000001
 var last:int=traces.late.size()-1
 var decayed:bool=traces.late[last].linear<9.9 and traces.late[last].angular<.99
 var negative:bool=abs(traces.zero[last].linear-10)<.000001 and abs(traces.zero[last].angular-1)<.000001
 var early_matches:bool=abs(traces.early[last].angular-traces.late[last].angular)<.000001
 var passed:=matched and decayed and negative
 var file:=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
 file.store_string(JSON.stringify({"passed":passed,"engine":Engine.get_version_info(),"early_matches_late":early_matches,"reapply_matches_late":matched,"zero_negative_detected":negative,"traces":traces},"  "))
 file.close()
 quit(0 if passed else 1)
