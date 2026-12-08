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