# Synthetic shared-wall isolation check; see docs/migration/foundations.md.
extends SceneTree
var traces: Dictionary = {}
func _initialize():
 call_deferred("run")
func run():
 for mode in ["default", "static", "kinematic"]:
  for second in [false,true]:
   var container := Node2D.new()
   root.add_child(container)
   var wall := StaticBody2D.new()
   var wall_shape := CollisionShape2D.new()
   var shape := RectangleShape2D.new()
   shape.size=Vector2(1000,50)
   wall_shape.shape=shape
   wall.add_child(wall_shape)
   container.add_child(wall)
   if mode != "default":
    PhysicsServer2D.body_set_mode(wall.get_rid(),PhysicsServer2D.BODY_MODE_KINEMATIC)
    if mode == "static":
     PhysicsServer2D.body_set_mode(wall.get_rid(),PhysicsServer2D.BODY_MODE_STATIC)
   var material := PhysicsMaterial.new()
   material.friction=0
   wall.physics_material_override=material
   var first: RigidBody2D
   for index in (2 if second else 1):
    var body := RigidBody2D.new()
    body.position=Vector2(-200 if index==0 else 200,-149 if index==0 else -130)
    body.gravity_scale=0
    body.lock_rotation=true
    body.can_sleep=false
    body.physics_material_override=material
    var collider := CollisionShape2D.new()
    var rectangle := RectangleShape2D.new()
    rectangle.size=Vector2(50,250)
    collider.shape=rectangle
    body.add_child(collider)
    container.add_child(body)
    if index==0:first=body
   var samples: Array=[]
   for tick in 8:
    await physics_frame
    samples.append(first.position.y)
   traces[mode+"/"+str(second)]=samples
   container.queue_free()
   await process_frame
   await physics_frame
 var default_isolated: bool=traces["default/false"]==traces["default/true"]
 var explicit_isolated: bool=traces["static/false"]==traces["static/true"]
 var negative_detected: bool=traces["kinematic/false"]!=traces["kinematic/true"]
 var output=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
 output.store_string(JSON.stringify({"passed":explicit_isolated and negative_detected,"kinematic_negative_detected":negative_detected,"engine":Engine.get_version_info(),"default_isolated":default_isolated,"explicit_static_isolated":explicit_isolated,"traces":traces},"  "))
 output.close()
 quit(0 if explicit_isolated and negative_detected else 1)
