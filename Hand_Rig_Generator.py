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

        spread_bone = make_bone(arm, name + "_spread." + side, point0, point1, hand, mch_coll, up)

        def1 = make_bone(arm, name + "_01." + side, point0, point1, None, def_coll, up)
        def2 = make_bone(arm, name + "_02." + side, point1, point2, None, def_coll, up)
        def3 = make_bone(arm, name + "_03." + side, point2, point3, None, def_coll, up)
        def1.use_deform = True
        def2.use_deform = True
        def3.use_deform = True

        fk1 = make_bone(arm, name + "_fk_01." + side, point0, point1, spread_bone, fk_coll, up)
        fk2 = make_bone(arm, name + "_fk_02." + side, point1, point2, fk1, fk_coll, up)
        fk3 = make_bone(arm, name + "_fk_03." + side, point2, point3, fk2, fk_coll, up)
        fk2.use_connect = True
        fk3.use_connect = True

        ik1 = make_bone(arm, name + "_ik_01." + side, point0, point1, spread_bone, ik_coll, up)
        ik2 = make_bone(arm, name + "_ik_02." + side, point1, point2, ik1, ik_coll, up)
        ik3 = make_bone(arm, name + "_ik_03." + side, point2, point3, ik2, ik_coll, up)
        ik2.use_connect = True
        ik3.use_connect = True

        make_bone(arm, name + "_ik_target." + side, point3, point3 + Vector((0, 0.012, 0)), spread_bone, ctrl_coll, z_up)
        pole = point1 + up * 0.05
        make_bone(arm, name + "_ik_pole." + side, pole, pole + Vector((0, 0.01, 0)), spread_bone, ctrl_coll, z_up)
        switch = point3 + Vector((0, 0.035, 0))
        make_bone(arm, name + "_switch." + side, switch, switch + Vector((0, 0.01, 0)), hand, ctrl_coll, z_up)

        saved.append([name, point0, point1, point3, up, finger[8]])

        if name == "pinky":
            master_head = point0
            master_tail = point0 + (point1 - point0) * 1.8

        master_name = "palm_master." + side
        make_bone(arm, master_name, master_head, master_tail, hand, ctrl_coll, z_up)

        bpy.ops.object.mode_set(mode='OBJECT')

        master = obj.pose.bones[master_name]
        master.rotation_mode = 'XYZ'
        master.lock_location = (True, True, True)
        master.lock_scale = (True, True, True)

        for data in saved:
        name = data[0]
        start = data[1]
        tip = data[3]
        up = data[4]
        amount = data[5]

        switch_name = name + "_switch." + side
        target_name = name + "_ik_target." + side
        pole_name = name + "_ik_pole." + side

        switch = obj.pose.bones[switch_name]
        switch["IK_FK"] = 0.0
        switch.id_properties_ui("IK_FK").update(min=0.0, max=1.0)
        switch.lock_location = (True, True, True)
        switch.lock_rotation = (True, True, True)
        switch.lock_scale = (True, True, True)

        ik = obj.pose.bones[name + "_ik_03." + side].constraints.new('IK')
        ik.name = "IK"
        ik.target = obj
        ik.subtarget = target_name
        ik.pole_target = obj
        ik.pole_subtarget = pole_name
        ik.chain_count = 3

        for number in ["01", "02", "03"]:
            def_name = name + "_" + number + "." + side
            fk_name = name + "_fk_" + number + "." + side
            ik_name = name + "_ik_" + number + "." + side

            obj.pose.bones[fk_name].rotation_mode = 'XYZ'

            con = obj.pose.bones[def_name].constraints.new('ARMATURE')
            con.name = "Parent_Switch"
            target_fk = con.targets.new()
            target_fk.target = obj
            target_fk.subtarget = fk_name
            target_ik = con.targets.new()
            target_ik.target = obj
            target_ik.subtarget = ik_name

            path = 'pose.bones["' + def_name + '"].constraints["Parent_Switch"]'
            make_driver(obj, path + ".targets[0].weight", obj, switch_name, "1 - v")
            make_driver(obj, path + ".targets[1].weight", obj, switch_name, "v")

        if amount > 0:
            spread = obj.pose.bones[name + "_spread." + side].constraints.new('COPY_ROTATION')
            spread.name = "Palm_Spread"
            spread.target = obj
            spread.subtarget = master_name
            spread.mix_mode = 'ADD'
            spread.target_space = 'LOCAL'
            spread.owner_space = 'LOCAL'
            spread.influence = amount

        fix_pole(obj, target_name, name + "_ik_03." + side, name + "_ik_02." + side, start, tip, up)

        for number in ["01", "02", "03"]:
            make_driver(arm, 'bones["' + name + "_fk_" + number + "." + side + '"].hide', obj, switch_name, "v > 0.5")
            make_driver(arm, 'bones["' + name + "_ik_" + number + "." + side + '"].hide', obj, switch_name, "v <= 0.5")

        make_driver(arm, 'bones["' + target_name + '"].hide', obj, switch_name, "v <= 0.5")
        make_driver(arm, 'bones["' + pole_name + '"].hide', obj, switch_name, "v <= 0.5")

    mch_coll.is_visible = False
    def_coll.is_visible = False

    bpy.ops.object.mode_set(mode='POSE')

picked = []

def click_left():
    picked.append("L")
    window.accept()


def click_right():
    picked.append("R")
    window.accept()


app = QtWidgets.QApplication.instance()
if app is None:
    app = QtWidgets.QApplication([])

window = QtWidgets.QDialog()
window.setWindowTitle("Hand Rig Generator")
window.setWindowFlag(QtCore.Qt.WindowStaysOnTopHint, True)

main_layout = QtWidgets.QVBoxLayout(window)
main_layout.addWidget(QtWidgets.QLabel("Hand Rig Generator"))

button_layout = QtWidgets.QHBoxLayout()
left_button = QtWidgets.QPushButton("Left")
right_button = QtWidgets.QPushButton("Right")
left_button.clicked.connect(click_left)
right_button.clicked.connect(click_right)
button_layout.addWidget(left_button)
button_layout.addWidget(right_button)
main_layout.addLayout(button_layout)

window.exec()

if len(picked) > 0:
    make_hand(picked[0])