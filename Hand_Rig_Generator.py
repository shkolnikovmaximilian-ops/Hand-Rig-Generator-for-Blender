import bpy
import math
from mathutils import Vector
from PySide6 import QtCore, QtWidgets

def make_bone(arm, name, head, tail, parent, coll, up):
    bone = arm.edit_bones.new(name)
    bone.head = head
    bone.tail = tail
    bone.align_roll(up)
    bone.parent = parent
    bone.use_deform = False
    coll.assign(bone)
    return bone

fingers = [
    ["thumb", -0.030, 0.030, -0.50, 0.866, 0.040, 0.030, 0.025, 0.0],
    ["index", -0.034, 0.09, 0.0, 1.0, 0.040, 0.024, 0.020, 0.0],
    ["middle", -0.0115, 0.09, 0.0, 1.0, 0.044, 0.027, 0.021, 0.33],
    ["ring", 0.0115, 0.09, 0.0, 1.0, 0.041, 0.025, 0.020, 0.67],
    ["pinky", 0.034, 0.09, 0.0, 1.0, 0.032, 0.018, 0.017, 1.0],
]

def make_hand(side):
    
    if side == "R":
        flip = 1
    else:
        flip = -1

    if bpy.context.object is not None and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    arm = bpy.data.armatures.new("HandRig_" + side)
    obj = bpy.data.objects.new("HandRig_" + side, arm)
    bpy.context.collection.objects.link(obj)
    obj.location = bpy.context.scene.cursor.location
    obj.show_in_front = True

    for thing in list(bpy.context.selected_objects):
        thing.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')

    ctrl_coll = arm.collections.new("CTRL")
    fk_coll = arm.collections.new("FK")
    ik_coll = arm.collections.new("IK")
    mch_coll = arm.collections.new("MCH")
    def_coll = arm.collections.new("DEF")

    z_up = Vector((0, 0, 1))
    hand = make_bone(arm, "hand." + side, Vector((0, 0, 0)), Vector((0, 0.09, 0)), None, ctrl_coll, z_up)
    hand.use_deform = True

    saved = []

for finger in fingers:
        name = finger[0]
        x = finger[1] * flip
        y = finger[2]
        dir_x = finger[3]
        dir_y = finger[4]
        direction = Vector((dir_x * flip, dir_y, 0))

        point0 = Vector((x, y, 0))
        point1 = point0 + direction * finger[5]
        point2 = point1 + direction * finger[6]
        point3 = point2 + direction * finger[7]

        if name == "thumb":
            roll = math.radians(60)
        else:
            roll = 0
        side_direction = Vector((-dir_y * flip, dir_x, 0))
        up = Vector((0, 0, math.cos(roll))) + side_direction * math.sin(roll)

        point1 = point1 + up * 0.004
        point2 = point2 + up * 0.003