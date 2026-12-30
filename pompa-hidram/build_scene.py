import bpy
import bmesh
import json
import math
import os
import random
from mathutils import Vector

PROJ = os.path.dirname(os.path.abspath(__file__))
DUR_PATH = os.path.join(PROJ, "out", "voice", "dur.json")

durs = {"v01": 4.45, "v02": 5.02, "v03": 4.58, "v04": 6.08, "v05": 4.89, "v06": 4.85, "v07": 6.87}
if os.path.exists(DUR_PATH):
    with open(DUR_PATH, "r", encoding="utf-8") as f:
        durs.update(json.load(f))

FPS = 24
VO = []
t_cur = 0.5
for vid in ["v01", "v02", "v03", "v04", "v05", "v06", "v07"]:
    d = float(durs[vid])
    VO.append((vid, t_cur, t_cur + d))
    t_cur += d + 0.55
TOTAL_DUR = t_cur + 1.5
TOTAL_FRAMES = int(math.ceil(TOTAL_DUR * FPS))
t1, t2, t3, t4, t5, t6, t7 = [v[1] for v in VO]

RES_PCT = int(os.environ.get("RES_PCT", "75"))
SAMPLES = int(os.environ.get("SAMPLES", "12"))


def f_at(t):
    return max(1, min(TOTAL_FRAMES, int(round(t * FPS)) + 1))


def smooth01(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- SCENE & EEVEE
bpy.ops.wm.read_factory_settings(use_empty=True)
try:
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
except Exception:
    pass

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = RES_PCT
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = TOTAL_FRAMES

ee = scene.eevee
for k, v in (("taa_render_samples", SAMPLES), ("use_raytracing", False), ("use_fast_gi", False),
             ("shadow_resolution_scale", 1.25), ("shadow_ray_count", 1), ("use_shadows", True)):
    try:
        setattr(ee, k, v)
    except Exception:
        pass

scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = -0.04
try:
    scene.view_settings.look = "AgX - High Contrast"
except Exception:
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass

# Compositor: Crisp selective Bloom + Rich Cinematic Tropical Color Grading
scene.use_nodes = True
comp = bpy.data.node_groups.new("HidramComp", "CompositorNodeTree")
scene.compositing_node_group = comp
comp.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
rl = comp.nodes.new("CompositorNodeRLayers")
glare = comp.nodes.new("CompositorNodeGlare")
glare.inputs["Type"].default_value = "Bloom"
glare.inputs["Threshold"].default_value = 1.25
glare.inputs["Strength"].default_value = 0.38
glare.inputs["Size"].default_value = 6
cbal = comp.nodes.new("CompositorNodeColorBalance")
cbal.inputs["Factor"].default_value = 0.42
cbal.inputs[4].default_value = (0.93, 0.97, 1.03, 1.0)   # Rich cool-teal shadows
cbal.inputs[6].default_value = (1.00, 1.01, 0.99, 1.0)   # Vibrant natural midtones
cbal.inputs[8].default_value = (1.07, 1.03, 0.94, 1.0)   # Warm golden tropical sun highlights
c_out = comp.nodes.new("NodeGroupOutput")
comp.links.new(rl.outputs["Image"], glare.inputs["Image"])
comp.links.new(glare.outputs["Image"], cbal.inputs["Image"])
comp.links.new(cbal.outputs["Image"], c_out.inputs["Image"])

# Sky & Crisp Directional Sunlight (rich shadow contrast, no washed-out ambient)
world = bpy.data.worlds.new("SkyWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg = wn.new("ShaderNodeBackground")
w_bg.inputs["Strength"].default_value = 0.46
w_sky = wn.new("ShaderNodeTexSky")
w_sky.sky_type = "PREETHAM"
w_sky.sun_elevation = math.radians(38)
w_sky.sun_rotation = math.radians(48)
wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])


def aim(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


sun_data = bpy.data.lights.new("Sun", type="SUN")
sun_data.energy = 5.4
sun_data.angle = math.radians(0.85)  # Sharp, crisp dappled leaf shadows!
sun_data.color = (1.0, 0.96, 0.88)
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(46), math.radians(16), math.radians(44))
scene.collection.objects.link(sun)

rim_data = bpy.data.lights.new("RimLight", type="AREA")
rim_data.energy = 420
rim_data.size = 7.0
rim_data.color = (0.76, 0.90, 1.0)
rim = bpy.data.objects.new("RimLight", rim_data)
rim.location = (-4.5, 14.0, 9.5)
scene.collection.objects.link(rim)
aim(rim, (0.0, 4.0, 1.5))

kit_data = bpy.data.lights.new("KitchenLight", type="POINT")
kit_data.energy = 95
kit_data.color = (1.0, 0.86, 0.64)
kit = bpy.data.objects.new("KitchenLight", kit_data)
kit.location = (0.6, 11.6, 6.9)
scene.collection.objects.link(kit)


# ---------------------------------------------------------------- MATERIALS (Rich PBR Roughness/Bump/Coat)
def _alpha_setup(m, cull=False):
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    for k, v in (("use_transparent_shadow", False), ("use_backface_culling", cull)):
        try:
            setattr(m, k, v)
        except Exception:
            pass


def make_mat(name, color, rough=0.6, metal=0.0, alpha=1.0, noise_scale=0.0, color2=None,
             bump=0.0, coat=0.0, emis=None, emis_str=1.0, cull=False, wave=False, rough_var=0.14):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    if coat > 0:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.04
    if emis is not None:
        b.inputs["Emission Color"].default_value = emis
        b.inputs["Emission Strength"].default_value = emis_str
    if alpha < 0.999:
        _alpha_setup(m, cull)
    if noise_scale > 0 and color2 is not None:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp_t = nt.nodes.new("ShaderNodeMapping")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        if wave:
            # Fine stretched natural wood grain (no cartoon zig-zags!)
            mp_t.inputs["Scale"].default_value = (1.0, 9.0, 9.0)
            ns.inputs["Scale"].default_value = max(1.8, noise_scale * 0.45)
            ns.inputs["Detail"].default_value = 6.0
            ns.inputs["Roughness"].default_value = 0.58
        else:
            ns.inputs["Scale"].default_value = noise_scale
            ns.inputs["Detail"].default_value = 5.0
        rmp = nt.nodes.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].position = 0.30
        rmp.color_ramp.elements[0].color = color
        rmp.color_ramp.elements[1].position = 0.70
        rmp.color_ramp.elements[1].color = color2
        r_rmp = nt.nodes.new("ShaderNodeValToRGB")
        r_rmp.color_ramp.elements[0].color = (max(0.04, rough - rough_var),) * 3 + (1.0,)
        r_rmp.color_ramp.elements[1].color = (min(0.98, rough + rough_var),) * 3 + (1.0,)
        nt.links.new(tc.outputs["Object"], mp_t.inputs["Vector"])
        nt.links.new(mp_t.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
        nt.links.new(ns.outputs["Fac"], r_rmp.inputs["Fac"])
        nt.links.new(rmp.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(r_rmp.outputs["Color"], b.inputs["Roughness"])
        if bump > 0:
            bp_ = nt.nodes.new("ShaderNodeBump")
            bp_.inputs["Strength"].default_value = bump * (0.45 if wave else 1.0)
            nt.links.new(ns.outputs["Fac"], bp_.inputs["Height"])
            nt.links.new(bp_.outputs["Normal"], b.inputs["Normal"])
    else:
        b.inputs["Base Color"].default_value = color
    return m


def make_glass(name, tint=(0.88, 0.96, 1.0, 1.0), a0=0.10, a1=0.52, cull=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = tint
    b.inputs["Roughness"].default_value = 0.025
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.02
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = a0
    mr.inputs["To Max"].default_value = a1
    nt.links.new(lw.outputs["Fresnel"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Alpha"])
    _alpha_setup(m, cull)
    return m


def make_flow_water(name, base=(0.03, 0.44, 0.56, 1.0), foam=(0.45, 0.85, 0.90, 1.0),
                    a_clear=0.40, a_foam=0.70, wave_scale=1.8, foam_scale=2.2, flow=6.5,
                    coord="Object", direction="X", bump=0.035, cull=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = 0.025
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.015
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs[coord], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = direction
    wv.inputs["Scale"].default_value = wave_scale
    wv.inputs["Distortion"].default_value = 3.5
    wv.inputs["Detail"].default_value = 2.0
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.6
    ns.inputs["Detail"].default_value = 2.0
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(wv.outputs["Fac"], add.inputs[0])
    nt.links.new(ns.outputs["Fac"], add.inputs[1])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.02
    nt.links.new(add.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (1.2, 2.6, 1.0) if direction == "X" else (2.6, 1.2, 1.0)
    nt.links.new(mp.outputs["Vector"], mp2.inputs["Vector"])
    fw = nt.nodes.new("ShaderNodeTexNoise")
    fw.inputs["Scale"].default_value = foam_scale
    fw.inputs["Detail"].default_value = 3.0
    fw.inputs["Roughness"].default_value = 0.45
    nt.links.new(mp2.outputs["Vector"], fw.inputs["Vector"])
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.52
    rmp.color_ramp.elements[1].position = 0.84
    nt.links.new(fw.outputs["Fac"], rmp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = base
    mix.inputs[7].default_value = foam
    nt.links.new(rmp.outputs["Color"], mix.inputs[0])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = a_clear
    mr.inputs["To Max"].default_value = a_foam
    nt.links.new(rmp.outputs["Color"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Alpha"])
    _alpha_setup(m, cull)
    loc = mp.inputs["Location"]
    loc.default_value = (0.0, 0.0, 0.0)
    loc.keyframe_insert("default_value", frame=1)
    loc.default_value = (flow, 0.0, 0.0) if direction == "X" else (0.0, flow, 0.0)
    loc.keyframe_insert("default_value", frame=TOTAL_FRAMES)
    return m


mat_grass = make_mat("Grass", (0.07, 0.28, 0.05, 1.0), 0.84, noise_scale=1.8, color2=(0.18, 0.44, 0.09, 1.0), bump=0.10)
mat_grass_blade = make_mat("GrassBlade", (0.11, 0.42, 0.07, 1.0), 0.55, coat=0.25)
mat_fern = make_mat("FernLeaf", (0.06, 0.34, 0.07, 1.0), 0.48, coat=0.35)
mat_banana = make_mat("BananaLeaf", (0.10, 0.46, 0.08, 1.0), 0.32, coat=0.55, noise_scale=6.0, color2=(0.18, 0.56, 0.11, 1.0), bump=0.06)
mat_leaf = make_mat("PalmLeaf", (0.08, 0.38, 0.07, 1.0), 0.38, coat=0.45)
mat_leaf_dark = make_mat("TreeLeafDark", (0.04, 0.24, 0.05, 1.0), 0.62, noise_scale=3.0, color2=(0.09, 0.34, 0.07, 1.0), bump=0.08)
mat_leaf_bright = make_mat("TreeLeafSun", (0.14, 0.48, 0.09, 1.0), 0.52, coat=0.25)
mat_flower_w = make_mat("FlowerWhite", (0.98, 0.96, 0.88, 1.0), 0.4)
mat_flower_y = make_mat("FlowerYellow", (0.98, 0.78, 0.12, 1.0), 0.4)
mat_flower_p = make_mat("FlowerPink", (0.95, 0.38, 0.52, 1.0), 0.4)
mat_sand = make_mat("Sand", (0.44, 0.35, 0.22, 1.0), 0.86, noise_scale=3.2, color2=(0.30, 0.23, 0.14, 1.0), bump=0.08)
mat_stone = make_mat("StoneWet", (0.42, 0.42, 0.38, 1.0), 0.36, coat=0.65, noise_scale=4.5, color2=(0.24, 0.26, 0.22, 1.0), bump=0.16)
mat_stone_dark = make_mat("StoneDark", (0.22, 0.24, 0.21, 1.0), 0.42, coat=0.55, noise_scale=4.0, color2=(0.13, 0.15, 0.13, 1.0), bump=0.16)
mat_stone_warm = make_mat("StoneWarm", (0.48, 0.38, 0.28, 1.0), 0.58, noise_scale=4.0, color2=(0.34, 0.26, 0.18, 1.0), bump=0.14)
mat_step = make_mat("StepStone", (0.50, 0.49, 0.44, 1.0), 0.74, noise_scale=4.5, color2=(0.32, 0.36, 0.28, 1.0), bump=0.14)
mat_concrete = make_mat("Concrete", (0.52, 0.52, 0.50, 1.0), 0.78, noise_scale=6.0, color2=(0.38, 0.39, 0.36, 1.0), bump=0.10)
mat_wood = make_mat("Wood", (0.30, 0.17, 0.08, 1.0), 0.58, noise_scale=6.0, color2=(0.18, 0.10, 0.04, 1.0), bump=0.12, wave=True)
mat_wood_lt = make_mat("WoodLight", (0.50, 0.34, 0.18, 1.0), 0.54, noise_scale=6.0, color2=(0.36, 0.23, 0.11, 1.0), bump=0.10, wave=True)
mat_trunk = make_mat("PalmTrunk", (0.32, 0.23, 0.14, 1.0), 0.84, noise_scale=9.0, color2=(0.18, 0.12, 0.07, 1.0), bump=0.20, wave=True)
mat_coconut = make_mat("Coconut", (0.24, 0.38, 0.08, 1.0), 0.42, coat=0.3)
mat_terracotta = make_mat("Terracotta", (0.76, 0.28, 0.10, 1.0), 0.52, noise_scale=12.0, color2=(0.58, 0.20, 0.07, 1.0), bump=0.12)
mat_toren = make_mat("TorenOrange", (0.94, 0.40, 0.05, 1.0), 0.26, coat=0.65)
mat_iron = make_mat("CastIron", (0.11, 0.28, 0.38, 1.0), 0.32, metal=0.78, coat=0.35, noise_scale=10.0, color2=(0.07, 0.20, 0.28, 1.0), bump=0.06)
mat_iron_dark = make_mat("IronDark", (0.08, 0.09, 0.11, 1.0), 0.38, metal=0.82)
mat_bolt = make_mat("Bolt", (0.78, 0.80, 0.82, 1.0), 0.18, metal=0.95)
mat_valve = make_mat("ValveTeal", (0.06, 0.56, 0.54, 1.0), 0.26, metal=0.55, coat=0.45)
mat_orange = make_mat("FlapOrange", (0.98, 0.38, 0.05, 1.0), 0.28, metal=0.25, coat=0.4)
mat_cut = make_mat("CutEdge", (0.98, 0.68, 0.08, 1.0), 0.35)
mat_pvc = make_mat("PVCGrey", (0.66, 0.70, 0.74, 1.0), 0.28, coat=0.35)
mat_chrome = make_mat("Chrome", (0.90, 0.92, 0.94, 1.0), 0.08, metal=1.0)
mat_white = make_mat("White", (0.95, 0.95, 0.94, 1.0), 0.28)
mat_ceramic = make_mat("Ceramic", (0.96, 0.96, 0.96, 1.0), 0.12, coat=0.8)
mat_black = make_mat("Black", (0.03, 0.03, 0.035, 1.0), 0.20)
mat_mouth = make_mat("MouthDark", (0.20, 0.04, 0.05, 1.0), 0.45)
mat_tongue = make_mat("Tongue", (0.92, 0.40, 0.44, 1.0), 0.40)
mat_iris = make_mat("Iris", (0.24, 0.13, 0.06, 1.0), 0.22, coat=0.8)
mat_catch = make_mat("Catchlight", (1.0, 1.0, 1.0, 1.0), 0.1, emis=(1.0, 1.0, 1.0, 1.0), emis_str=2.5)
mat_skin = make_mat("Skin", (0.80, 0.56, 0.40, 1.0), 0.46, coat=0.12)
mat_hair = make_mat("Hair", (0.06, 0.04, 0.03, 1.0), 0.55)
mat_shirt = make_mat("ShirtBlue", (0.44, 0.72, 0.92, 1.0), 0.68)
mat_collar = make_mat("CollarBlue", (0.32, 0.58, 0.80, 1.0), 0.68)
mat_shorts = make_mat("ShortsKhaki", (0.64, 0.52, 0.34, 1.0), 0.76)
mat_straw = make_mat("Straw", (0.84, 0.70, 0.44, 1.0), 0.78, noise_scale=32.0, color2=(0.68, 0.54, 0.32, 1.0), bump=0.12)
mat_ribbon = make_mat("Ribbon", (0.28, 0.16, 0.08, 1.0), 0.55)
mat_sandal = make_mat("SandalBlue", (0.08, 0.40, 0.86, 1.0), 0.40)
mat_bucket = make_mat("BucketBlue", (0.08, 0.44, 0.88, 1.0), 0.28, coat=0.4)
mat_mug = make_mat("MugOrange", (0.94, 0.34, 0.08, 1.0), 0.22, coat=0.7)
mat_steam = make_mat("Steam", (0.96, 0.98, 1.0, 1.0), 0.6, alpha=0.16)
mat_curtain = make_mat("Curtain", (0.56, 0.80, 0.92, 1.0), 0.78)
mat_jar = make_mat("JarRed", (0.82, 0.18, 0.12, 1.0), 0.32, coat=0.5)
mat_jar2 = make_mat("JarYellow", (0.95, 0.74, 0.14, 1.0), 0.32, coat=0.5)
mat_fish = make_mat("Fish", (0.98, 0.42, 0.06, 1.0), 0.20, coat=0.75)
mat_bubble = make_mat("Bubble", (0.92, 0.98, 1.0, 1.0), 0.04, alpha=0.65, coat=1.0)
mat_droplet = make_mat("Droplet", (0.78, 0.94, 1.0, 1.0), 0.04, alpha=0.78, coat=1.0)
mat_glass = make_glass("GlassClear")
mat_pipe_clear = make_glass("PipeClear", tint=(0.90, 0.96, 1.0, 1.0), a0=0.14, a1=0.56, cull=False)
mat_river = make_flow_water("RiverWater", flow=6.5)
mat_pipe_water = make_flow_water("PipeWater", base=(0.08, 0.54, 0.88, 1.0), foam=(0.86, 0.96, 1.0, 1.0),
                                 a_clear=0.78, a_foam=0.95, wave_scale=6.0, foam_scale=6.0, flow=-14.0, coord="Generated", bump=0.0)
mat_fall = make_flow_water("WaterfallWater", base=(0.24, 0.70, 0.82, 1.0), foam=(0.96, 0.99, 1.0, 1.0),
                           a_clear=0.58, a_foam=0.94, wave_scale=3.0, foam_scale=4.0, flow=-10.0, direction="Y")


# ---------------------------------------------------------------- HELPERS
def set_smooth(o):
    if o.type == "MESH":
        for p in o.data.polygons:
            p.use_smooth = True


def add_sub(o, lv=1):
    md = o.modifiers.new("Sub", "SUBSURF")
    md.levels = lv
    md.render_levels = lv
    set_smooth(o)
    return o


def add_bevel(o, w=0.012, seg=2):
    md = o.modifiers.new("Bev", "BEVEL")
    md.width = w
    md.segments = seg
    return o


def box(loc, sc, mat, rot=(0, 0, 0), parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = sc
    o.data.materials.append(mat)
    if bevel > 0:
        add_bevel(o, bevel)
    if parent:
        o.parent = parent
    return o


def cyl(r, d, loc, mat, rot=(0, 0, 0), segs=20, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.data.materials.append(mat)
    set_smooth(o)
    if parent:
        o.parent = parent
    return o


def cone(r1, r2, d, loc, mat, rot=(0, 0, 0), segs=20, parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=segs, radius1=r1, radius2=r2, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.data.materials.append(mat)
    set_smooth(o)
    if parent:
        o.parent = parent
    return o


def ell(loc, sc, mat, parent=None, rot=(0, 0, 0), segs=18, sub=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=max(8, segs // 2), radius=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = sc
    o.data.materials.append(mat)
    set_smooth(o)
    if sub:
        add_sub(o, sub)
    if parent:
        o.parent = parent
    return o


def torus(R, r, loc, mat, rot=(0, 0, 0), parent=None, sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot,
                                     major_segments=32, minor_segments=10)
    o = bpy.context.active_object
    o.scale = sc
    o.data.materials.append(mat)
    set_smooth(o)
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    e.empty_display_size = 0.1
    if parent:
        e.parent = parent
    scene.collection.objects.link(e)
    return e


def curve_pipe(name, pts, r, mat, radii=None, res=6):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    cu.resolution_u = 10
    try:
        cu.bevel_factor_mapping_end = "SPLINE"
    except Exception:
        pass
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp_ = sp.bezier_points[i]
        bp_.co = p
        bp_.handle_left_type = "AUTO"
        bp_.handle_right_type = "AUTO"
        if radii:
            bp_.radius = radii[i]
    ob = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(ob)
    cu.materials.append(mat)
    return ob


def half_shell(r, h, loc, mat_outer, mat_rim, parent=None, thick=0.016):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=h, location=loc)
    o = bpy.context.active_object
    bm = bmesh.new()
    bm.from_mesh(o.data)
    dv = [v for v in bm.verts if v.co.y < -1e-4]
    bmesh.ops.delete(bm, geom=dv, context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    o.data.materials.append(mat_outer)
    o.data.materials.append(mat_rim)
    md = o.modifiers.new("Sol", "SOLIDIFY")
    md.thickness = thick
    md.use_rim = True
    md.material_offset_rim = 1
    set_smooth(o)
    if parent:
        o.parent = parent
    return o


def rock_mesh(name, seed, subd=2):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subd, radius=1.0)
    rr = random.Random(seed)
    for v in bm.verts:
        v.co *= 1.0 + rr.uniform(-0.15, 0.15)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def inst(name, mesh, loc, rot=(0, 0, 0), sc=(1, 1, 1), parent=None):
    o = bpy.data.objects.new(name, mesh)
    o.location = loc
    o.rotation_euler = rot
    o.scale = sc
    if parent:
        o.parent = parent
    scene.collection.objects.link(o)
    return o


def key_scale(o, frame, s):
    o.scale = s if isinstance(s, (tuple, list)) else (s, s, s)
    o.keyframe_insert(data_path="scale", frame=frame)


def show_between(o, t_on, t_off=None, full=None):
    full = tuple(o.scale) if full is None else full
    tiny = (0.0001, 0.0001, 0.0001)
    key_scale(o, 1, tiny)
    if t_on > 0.05:
        key_scale(o, max(1, f_at(t_on) - 1), tiny)
    key_scale(o, f_at(t_on), full)
    if t_off is not None:
        key_scale(o, max(f_at(t_on) + 1, f_at(t_off) - 1), full)
        key_scale(o, f_at(t_off), tiny)


# ---------------------------------------------------------------- TERRAIN & DISTANT HILLS
def terrain_z(x, y):
    if y < -0.6:
        return -0.45 + 0.03 * math.sin(x * 0.8)
    if y < 0.3:
        s = smooth01((y + 0.6) / 0.9)
        return -0.45 + 0.57 * s
    if y < 10.5:
        s = smooth01((y - 0.3) / 10.2)
        return 0.12 + 5.08 * s + 0.12 * math.sin(x * 0.7) * 4 * s * (1 - s)
    return 5.2 + 0.4 * max(0.0, (y - 14.0) * 0.25)


def stair_path(u):
    x = 0.85 * math.sin(u * math.pi * 1.35)
    y = 0.55 + u * 9.8
    return Vector((x, y, terrain_z(x, y)))


def stair_frame(u):
    p = stair_path(u)
    q = stair_path(min(1.0, u + 0.01)) if u < 0.99 else p + (p - stair_path(u - 0.01))
    t = Vector((q.x - p.x, q.y - p.y, 0.0)).normalized()
    n = Vector((t.y, -t.x, 0.0))
    return p, t, n


def stair_x(y):
    u = max(0.0, min(1.0, (y - 0.55) / 9.8))
    return 0.85 * math.sin(u * math.pi * 1.35)


bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=52, y_segments=60, size=18.0)
for v in bm.verts:
    v.co.z = terrain_z(v.co.x, v.co.y)
me_t = bpy.data.meshes.new("Terrain")
bm.to_mesh(me_t)
bm.free()
terrain = bpy.data.objects.new("Terrain", me_t)
scene.collection.objects.link(terrain)
terrain.data.materials.append(mat_grass)
terrain.data.materials.append(mat_sand)
for p in terrain.data.polygons:
    p.use_smooth = True
    if p.center.y < 0.08:
        p.material_index = 1

# Distant forested hills silhouette in background so horizon is never empty
for hx_, hy_, hr_, hh_ in [(-14, 24, 14, 8), (0, 28, 16, 10), (15, 23, 13, 7.5), (-22, 16, 12, 6)]:
    ell((hx_, hy_, 2.0), (hr_, hr_ * 0.7, hh_), mat_leaf_dark, segs=16)

# River + Upstream Pool
def water_grid(name, x0, x1, y0, y1, z):
    bm_ = bmesh.new()
    bmesh.ops.create_grid(bm_, x_segments=38, y_segments=12, size=1.0)
    for v in bm_.verts:
        x = x0 + (v.co.x + 1) * 0.5 * (x1 - x0)
        y = y0 + (v.co.y + 1) * 0.5 * (y1 - y0)
        v.co.x, v.co.y = x, y
        v.co.z = z + 0.015 * math.sin(x * 1.8 + y * 1.2)
    me_ = bpy.data.meshes.new(name)
    bm_.to_mesh(me_)
    bm_.free()
    o = bpy.data.objects.new(name, me_)
    scene.collection.objects.link(o)
    o.data.materials.append(mat_river)
    set_smooth(o)
    return o


river = water_grid("River", -18.0, 3.25, -6.0, -0.22, -0.06)
pool = water_grid("UpstreamPool", 3.25, 18.0, -6.0, -0.22, -0.06)
pool.location.z = 0.0
pool.keyframe_insert("location", frame=1)
pool.keyframe_insert("location", frame=f_at(t3 + 0.4))
pool.location.z = 0.24
pool.keyframe_insert("location", frame=f_at(t3 + 1.6))

# River pebbles & bank boulders (wet glossy stones!)
rock_meshes = [rock_mesh(f"Rock{i}", 100 + i) for i in range(4)]
for rm, mt in zip(rock_meshes, [mat_stone, mat_stone_dark, mat_stone_warm, mat_stone]):
    rm.materials.append(mt)
rng = random.Random(303)
for i in range(210):
    px = rng.uniform(-10.0, 8.0)
    py = rng.uniform(-5.2, -0.28)
    s = rng.uniform(0.06, 0.20)
    inst(f"Pebble{i}", rock_meshes[i % 4], (px, py, terrain_z(px, py) + s * 0.25),
         (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 6.28)), (s * 1.4, s, s * 0.55))
for i in range(60):
    px = rng.uniform(-10.0, 8.0)
    if 0.2 < px < 1.9:
        continue
    py = rng.uniform(-0.48, -0.02)
    s = rng.uniform(0.18, 0.38)
    inst(f"BankRock{i}", rock_meshes[i % 4], (px, py, terrain_z(px, py) + s * 0.25),
         (0, 0, rng.uniform(0, 6.28)), (s * 1.35, s, s * 0.72))

# 8 Orange Fish
fish = []
for i in range(8):
    body = ell((0, 0, -5), (0.11, 0.04, 0.05), mat_fish, sub=1)
    tail = cone(0.045, 0.002, 0.08, (0.13, 0, 0), mat_fish, rot=(0, math.radians(-90), 0), segs=8, parent=body)
    tail.scale = (1.0, 0.25, 1.0)
    fish.append((body, i))

# ---------------------------------------------------------------- STAIRS + RAILING
N_STEPS = 38
for k in range(N_STEPS):
    u = k / (N_STEPS - 1)
    p, t, n = stair_frame(u)
    ang = math.atan2(t.x, t.y)
    rr = random.Random(500 + k)
    box((p.x, p.y, p.z + 0.045), (1.28 + rr.uniform(-0.05, 0.05), 0.30, 0.15), mat_step,
        rot=(rr.uniform(-0.02, 0.02), rr.uniform(-0.02, 0.02), -ang), bevel=0.022)

rail_L_top, rail_L_mid, rail_R_top, rail_R_mid = [], [], [], []
for k in range(0, N_STEPS, 3):
    u = k / (N_STEPS - 1)
    p, t, n = stair_frame(u)
    for side, top, mid in ((-1, rail_L_top, rail_L_mid), (1, rail_R_top, rail_R_mid)):
        c = p + n * (0.72 * side)
        cz = terrain_z(c.x, c.y)
        cyl(0.036, 0.84, (c.x, c.y, cz + 0.42), mat_wood, segs=10)
        top.append((c.x, c.y, cz + 0.80))
        mid.append((c.x, c.y, cz + 0.45))
for nm, pts in (("RailLT", rail_L_top), ("RailLM", rail_L_mid), ("RailRT", rail_R_top), ("RailRM", rail_R_mid)):
    curve_pipe(nm, pts, 0.028, mat_wood_lt, res=3)

# ---------------------------------------------------------------- DENSE REALISTIC TROPICAL VEGETATION (Shared-Mesh Instancing!)
# 1) Pinnate Coconut Palm Frond (real rachis + 18 individual angled leaflets!)
def make_pinnate_frond_mesh():
    me = bpy.data.meshes.new("PinnateFrond")
    bm_ = bmesh.new()
    L = 1.85
    # Central arched stem (rachis)
    prev = None
    for i in range(11):
        u = i / 10
        x = u * L
        z = -0.68 * u * u + 0.12 * u
        v0 = bm_.verts.new((x, -0.015 * (1 - 0.7 * u), z))
        v1 = bm_.verts.new((x, 0.015 * (1 - 0.7 * u), z))
        if prev is not None:
            bm_.faces.new((prev[0], v0, v1, prev[1]))
        prev = (v0, v1)
        # Paired drooping leaflets on left & right sides
        if 1 <= i <= 9:
            l_len = 0.46 * math.sin(math.pi * u) + 0.10
            for sgn in (-1, 1):
                a0 = bm_.verts.new((x - 0.02, 0.0, z))
                a1 = bm_.verts.new((x + 0.02, 0.0, z))
                mid = bm_.verts.new((x + 0.07, sgn * l_len * 0.55, z + 0.03))
                tip = bm_.verts.new((x + 0.16, sgn * l_len, z - 0.18 * l_len))
                bm_.faces.new((a0, a1, tip, mid))
    bm_.to_mesh(me)
    bm_.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat_leaf)
    return me


# 2) Broad Tropical Banana / Taro Leaf (arched ribbed paddle leaf + central pseudostem)
def make_banana_plant_mesh():
    me = bpy.data.meshes.new("BananaPlant")
    bm_ = bmesh.new()
    # Central fibrous pseudostem base
    bmesh.ops.create_cone(bm_, cap_ends=True, cap_tris=False, segments=10, radius1=0.11, radius2=0.075, depth=0.42,
                          matrix=Vector((0, 0, 0.21)).to_track_quat('Z', 'Y').to_matrix().to_4x4())
    for v in bm_.verts:
        v.co.z += 0.20
    for k in range(7):
        ang = k * (2 * math.pi / 7) + 0.2
        pitch = 0.35 + (k % 2) * 0.25
        ca, sa = math.cos(ang), math.sin(ang)
        L = 1.25 + (k % 3) * 0.18
        rows = []
        for i in range(9):
            u = i / 8
            r = 0.05 + u * L
            z = 0.28 + u * 0.88 * pitch - 0.48 * u * u
            w = 0.22 * math.sin(math.pi * min(1.0, max(0.05, (u - 0.14) / 0.86))) if u > 0.14 else 0.022
            pL = (r * ca - w * sa, r * sa + w * ca, z - 0.045 * w)
            pM = (r * ca, r * sa, z + 0.02)
            pR = (r * ca + w * sa, r * sa - w * ca, z - 0.045 * w)
            rows.append((bm_.verts.new(pL), bm_.verts.new(pM), bm_.verts.new(pR)))
        for i in range(8):
            a, b = rows[i], rows[i + 1]
            bm_.faces.new((a[0], b[0], b[1], a[1]))
            bm_.faces.new((a[1], b[1], b[2], a[2]))
    bm_.to_mesh(me)
    bm_.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat_banana)
    return me


# 3) Realistic Pinnate Tropical Fern Cluster (Pakis — arched rachis + slender tapered leaflets!)
def make_fern_mesh():
    me = bpy.data.meshes.new("FernCluster")
    bm_ = bmesh.new()
    for k in range(9):
        ang = k * (2 * math.pi / 9) + (k % 2) * 0.15
        ca, sa = math.cos(ang), math.sin(ang)
        px, py = -sa, ca
        L = 0.62 + (k % 3) * 0.10
        h_arc = 0.34 + (k % 2) * 0.08
        # Continuous arched central stem (rachis)
        prev = None
        for i in range(11):
            u = i / 10
            r = 0.02 + u * L
            z = 0.02 + h_arc * u - 0.28 * u * u
            sw = 0.008 * (1.0 - 0.6 * u)
            v0 = bm_.verts.new((r * ca + sw * px, r * sa + sw * py, z))
            v1 = bm_.verts.new((r * ca - sw * px, r * sa - sw * py, z))
            if prev is not None:
                bm_.faces.new((prev[0], v0, v1, prev[1]))
            prev = (v0, v1)
            # Paired slender leaflets attached to rachis
            if 1 <= i <= 9:
                ll = (0.14 * math.sin(math.pi * u) + 0.03)
                for sgn in (-1, 1):
                    a0 = bm_.verts.new(((r - 0.012) * ca, (r - 0.012) * sa, z))
                    a1 = bm_.verts.new(((r + 0.012) * ca, (r + 0.012) * sa, z))
                    mid = bm_.verts.new(((r + 0.025) * ca + sgn * ll * 0.55 * px,
                                         (r + 0.025) * sa + sgn * ll * 0.55 * py, z + 0.01))
                    tip = bm_.verts.new(((r + 0.048) * ca + sgn * ll * px,
                                         (r + 0.048) * sa + sgn * ll * py, z - 0.025))
                    bm_.faces.new((a0, a1, tip, mid))
    bm_.to_mesh(me)
    bm_.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat_fern)
    return me


# 4) Multi-blade Grass Clump
def make_grass_mesh():
    me = bpy.data.meshes.new("GrassClump")
    bm_ = bmesh.new()
    rr = random.Random(19)
    for k in range(9):
        a = k * 2 * math.pi / 9 + rr.uniform(-0.25, 0.25)
        bx, by = math.cos(a) * 0.03, math.sin(a) * 0.03
        h = rr.uniform(0.18, 0.36)
        lean = rr.uniform(0.08, 0.16)
        px, py = -math.sin(a) * 0.016, math.cos(a) * 0.016
        v1 = bm_.verts.new((bx + px, by + py, 0))
        v2 = bm_.verts.new((bx - px, by - py, 0))
        v3 = bm_.verts.new((bx + math.cos(a) * lean, by + math.sin(a) * lean, h))
        bm_.faces.new((v1, v2, v3))
    bm_.to_mesh(me)
    bm_.free()
    me.materials.append(mat_grass_blade)
    return me


frond_me = make_pinnate_frond_mesh()
banana_me = make_banana_plant_mesh()
fern_me = make_fern_mesh()
grass_me = make_grass_mesh()
bush_dark = rock_mesh("BushDark", 77, 3); bush_dark.materials.append(mat_leaf_dark)
bush_sun = rock_mesh("BushSun", 88, 3); bush_sun.materials.append(mat_leaf_bright)

flower_proto_mats = [mat_flower_w, mat_flower_y, mat_flower_p]
flower_me = []
for idx_f, fm in enumerate(flower_proto_mats):
    me_f = bpy.data.meshes.new(f"Flower_{idx_f}")
    bm_f = bmesh.new()
    bmesh.ops.create_icosphere(bm_f, subdivisions=1, radius=0.038)
    bm_f.to_mesh(me_f)
    bm_f.free()
    me_f.materials.append(fm)
    flower_me.append(me_f)


def palm(x, y, h=3.8, lean=(0.4, 0.15)):
    z0 = terrain_z(x, y)
    pts = [(x + lean[0] * (i / 4) ** 2, y + lean[1] * (i / 4) ** 2, z0 + h * (i / 4)) for i in range(5)]
    curve_pipe(f"PalmTrunk_{x:.1f}_{y:.1f}", pts, 0.13, mat_trunk, radii=[1.05, 0.85, 0.74, 0.66, 0.58], res=4)
    crown = empty(f"PalmCrown_{x:.1f}_{y:.1f}", pts[-1])
    for k in range(10):
        a = k * (2 * math.pi / 10) + rng.uniform(-0.15, 0.15)
        inst(f"Frond_{x:.1f}_{y:.1f}_{k}", frond_me, (0, 0, 0),
             (0, rng.uniform(-0.32, 0.08), a), (rng.uniform(0.85, 1.15),) * 3, parent=crown)
    for k in range(3):
        a = k * 2.1
        ell((math.cos(a) * 0.12, math.sin(a) * 0.12, -0.11), (0.08, 0.08, 0.09), mat_coconut, parent=crown)


def shade_tree(x, y, h=3.2):
    z0 = terrain_z(x, y)
    cyl(0.18, h, (x, y, z0 + h * 0.48), mat_trunk, segs=12)
    top = Vector((x, y, z0 + h))
    # Forked upper branches
    for b_i in range(3):
        ba = b_i * 2.1 + rng.uniform(-0.2, 0.2)
        cyl(0.08, 1.0, (x + math.cos(ba) * 0.35, y + math.sin(ba) * 0.35, z0 + h - 0.1),
            mat_trunk, rot=(math.sin(ba) * 0.55, -math.cos(ba) * 0.55, 0), segs=8)
    for k in range(11):
        ang = k * (2 * math.pi / 10) + rng.uniform(-0.2, 0.2)
        r_ = (0.85 if k < 7 else 0.48) if k > 0 else 0.0
        dz = 0.45 if k == 0 else (rng.uniform(-0.22, 0.28) if k < 7 else rng.uniform(0.25, 0.55))
        s = rng.uniform(0.72, 1.15)
        inst(f"Canopy_{x:.1f}_{y:.1f}_{k}", bush_sun if dz > 0.12 else bush_dark,
             (top.x + math.cos(ang) * r_, top.y + math.sin(ang) * r_, top.z + dz),
             (0, 0, rng.uniform(0, 6.28)), (s, s, s * 0.72))


# 16 Lush Coconut Palms framing the hillside, river, and house!
palm_coords = [
    (-3.2, 1.8, 4.1), (3.4, 2.2, 3.7), (-2.6, 5.2, 4.4), (2.9, 5.8, 4.0),
    (-4.2, 8.2, 4.2), (4.6, 8.4, 4.5), (-6.2, 0.5, 4.6), (6.0, 0.8, 4.2),
    (-5.8, 4.2, 4.8), (6.2, 4.6, 4.4), (-3.8, 12.6, 4.8), (4.8, 12.2, 4.6),
    (-7.8, 8.5, 5.0), (8.0, 9.2, 4.9), (-1.8, 15.2, 5.2), (2.4, 15.5, 5.0)
]
for px, py, ph in palm_coords:
    palm(px, py, ph, (rng.uniform(-0.65, 0.65), rng.uniform(-0.25, 0.35)))

# 12 Broad-canopy Tropical Shade Trees on outer slopes & behind house
tree_coords = [
    (-5.4, 2.6, 2.8), (5.5, 2.8, 2.9), (-6.5, 6.6, 3.2), (6.8, 6.8, 3.1),
    (-5.2, 11.2, 3.4), (6.0, 11.0, 3.3), (-3.4, 14.2, 3.6), (3.8, 14.6, 3.5),
    (-8.2, 3.5, 3.4), (8.4, 4.0, 3.5), (0.2, 16.5, 3.8), (-6.8, 14.5, 3.7)
]
for tx, ty, th in tree_coords:
    shade_tree(tx, ty, th)

# 26 Broad-Leaf Banana / Taro Plants (near hillside, stairs, house — keep pump & river edge clear!)
for i in range(26):
    bx = rng.choice([-1, 1]) * rng.uniform(1.6, 6.8)
    by = rng.uniform(1.2, 12.5)
    if abs(bx - stair_x(by)) < 1.40 and by < 10.6:
        continue
    if -0.4 < bx < 2.6 and by < 1.9:
        continue
    if -2.2 < bx < 2.2 and 10.2 < by < 13.5:
        continue
    sc = rng.uniform(0.75, 1.30)
    inst(f"Banana{i}", banana_me, (bx, by, terrain_z(bx, by) - 0.02), (0, 0, rng.uniform(0, 6.28)), (sc, sc, sc))

# 65 Realistic Pinnate Ferns (Pakis) tucked cleanly along stair railings & hillside (clear of pump pad!)
for i in range(65):
    u = rng.uniform(0.10, 0.96)
    p, t_, n_ = stair_frame(u)
    side = rng.choice([-1, 1])
    c = p + n_ * (side * rng.uniform(1.05, 2.8))
    if c.y < 1.1 or (-0.3 < c.x < 2.6 and c.y < 1.85):
        continue
    sc = rng.uniform(0.72, 1.25)
    inst(f"Fern{i}", fern_me, (c.x, c.y, terrain_z(c.x, c.y) - 0.01), (0, 0, rng.uniform(0, 6.28)), (sc, sc, sc))

# 460 Dense Grass Clumps + 90 Wildflowers across hillside & stair margins (clear of pump pad!)
for i in range(460):
    gx = rng.uniform(-10.0, 10.0)
    gy = rng.uniform(0.55, 15.0)
    if abs(gx - stair_x(gy)) < 1.10 and gy < 10.6:
        continue
    if -0.4 < gx < 2.5 and gy < 1.65:
        continue
    if -2.0 < gx < 2.0 and 10.3 < gy < 13.3:
        continue
    sc = rng.uniform(0.75, 1.50)
    gz = terrain_z(gx, gy) - 0.01
    inst(f"Grass{i}", grass_me, (gx, gy, gz), (0, 0, rng.uniform(0, 6.28)), (sc, sc, sc))
    if i % 5 == 0:
        inst(f"Flower{i}", flower_me[i % 3], (gx + 0.06, gy + 0.04, gz + 0.22), (0, 0, 0), (1, 1, 1))

# 28 Layered Bushes
for i in range(28):
    bx = rng.choice([-1, 1]) * rng.uniform(1.6, 8.2)
    by = rng.uniform(0.6, 13.0)
    if -2.2 < bx < 2.2 and 10.2 < by < 13.4:
        continue
    for j in range(3):
        s = rng.uniform(0.28, 0.56)
        inst(f"Bush{i}_{j}", bush_dark if j % 2 == 0 else bush_sun,
             (bx + rng.uniform(-0.35, 0.35), by + rng.uniform(-0.35, 0.35), terrain_z(bx, by) + s * 0.45),
             (0, 0, rng.uniform(0, 6.28)), (s, s, s * 0.78))

# ---------------------------------------------------------------- HOUSE + DETAILED KITCHEN (summit)
house = empty("House", (0.0, 11.8, 5.2))
HW, HD, HH = 3.4, 2.6, 2.0
front_y = -HD / 2
box((0, 0, -0.06), (HW + 0.8, HD + 1.1, 0.14), mat_concrete, parent=house)
# Porch timber corner pillars
for px_ in (-HW / 2 - 0.15, HW / 2 + 0.15):
    box((px_, front_y - 0.35, HH * 0.5), (0.09, 0.09, HH), mat_wood, parent=house)

win_x0, win_x1, win_z0, win_z1 = -0.15, 1.55, 0.78, 1.66
for i in range(10):
    z = 0.10 + i * 0.2
    m = mat_wood_lt if i % 2 == 0 else mat_wood
    if win_z0 < z < win_z1:
        lw = win_x0 + HW / 2
        box((-HW / 2 + lw / 2, front_y, z), (lw, 0.07, 0.19), m, parent=house)
        rw = HW / 2 - win_x1
        box((win_x1 + rw / 2, front_y, z), (rw, 0.07, 0.19), m, parent=house)
    else:
        box((0, front_y, z), (HW, 0.07, 0.19), m, parent=house)
    box((0, HD / 2, z), (HW, 0.07, 0.19), m, parent=house)
    box((-HW / 2, 0, z), (0.07, HD, 0.19), m, parent=house)
    box((HW / 2, 0, z), (0.07, HD, 0.19), m, parent=house)
# Solid backing behind plank walls so no green grass slivers peek between boards
box((0, HD / 2 + 0.03, HH * 0.5), (HW, 0.02, HH), mat_wood, parent=house)
box((-HW / 2 - 0.03, 0, HH * 0.5), (0.02, HD, HH), mat_wood, parent=house)
box((HW / 2 + 0.03, 0, HH * 0.5), (0.02, HD, HH), mat_wood, parent=house)

wx, wz = (win_x0 + win_x1) / 2, (win_z0 + win_z1) / 2
ww, wh = win_x1 - win_x0, win_z1 - win_z0
box((wx, front_y - 0.04, win_z0), (ww + 0.14, 0.12, 0.07), mat_white, parent=house, bevel=0.01)
box((wx, front_y - 0.04, win_z1), (ww + 0.14, 0.12, 0.07), mat_white, parent=house, bevel=0.01)
box((win_x0, front_y - 0.04, wz), (0.07, 0.12, wh), mat_white, parent=house, bevel=0.01)
box((win_x1, front_y - 0.04, wz), (0.07, 0.12, wh), mat_white, parent=house, bevel=0.01)
box((win_x0 + 0.14, front_y + 0.08, wz), (0.22, 0.03, wh), mat_curtain, parent=house)
box((win_x1 - 0.14, front_y + 0.08, wz), (0.22, 0.03, wh), mat_curtain, parent=house)
box((-1.05, front_y - 0.04, 0.95), (0.75, 0.05, 1.7), mat_wood, parent=house, bevel=0.01)
ell((-0.78, front_y - 0.08, 0.95), (0.03, 0.03, 0.03), mat_chrome, parent=house)
rf = cone(2.85, 0.06, 1.18, (0, 0, HH + 0.62), mat_terracotta, rot=(0, 0, math.radians(45)), segs=4, parent=house)
add_bevel(rf, 0.03, 2)

# Kitchen Counter & Recessed Ceramic Sink
counter_y = front_y + 0.42
box((0.75, counter_y, 0.36), (1.7, 0.6, 0.72), mat_wood, parent=house, bevel=0.01)
sx, sy, sz = 0.70, counter_y, 0.76
box((0.15, counter_y, 0.82), (0.60, 0.66, 0.05), mat_wood_lt, parent=house)
box((1.30, counter_y, 0.82), (0.70, 0.66, 0.05), mat_wood_lt, parent=house)
box((sx, counter_y - 0.255, 0.82), (0.52, 0.15, 0.05), mat_wood_lt, parent=house)
box((sx, counter_y + 0.255, 0.82), (0.52, 0.15, 0.05), mat_wood_lt, parent=house)
box((sx, sy, sz - 0.08), (0.5, 0.36, 0.02), mat_ceramic, parent=house)
for dx, dy, w_, d_ in ((0, -0.18, 0.5, 0.02), (0, 0.18, 0.5, 0.02), (-0.25, 0, 0.02, 0.36), (0.25, 0, 0.02, 0.36)):
    box((sx + dx, sy + dy, sz + 0.01), (w_, d_, 0.18), mat_ceramic, parent=house)
for k in range(3):
    cyl(0.11, 0.014, (sx + 0.02 * k, sy, sz - 0.05 + 0.016 * k), mat_white, parent=house)

# Kitchen props: woven bamboo tray, cactus pot, striped towel, jars
cyl(0.18, 0.02, (0.12, HD / 2 - 0.06, 1.18), mat_straw, rot=(math.radians(90), 0, 0), parent=house)
cyl(0.05, 0.09, (1.18, counter_y - 0.12, 0.89), mat_terracotta, parent=house)
ell((1.18, counter_y - 0.12, 0.98), (0.04, 0.04, 0.07), mat_leaf, parent=house)
box((1.38, counter_y - 0.22, 0.72), (0.16, 0.02, 0.26), mat_jar, parent=house)
box((0.75, HD / 2 - 0.2, 1.48), (1.6, 0.24, 0.04), mat_wood_lt, parent=house)
for k, mt in enumerate([mat_jar, mat_jar2, mat_white, mat_jar, mat_jar2]):
    cyl(0.07, 0.18, (0.15 + k * 0.3, HD / 2 - 0.2, 1.59), mt, parent=house)
box((0.75, HD / 2 - 0.05, 1.16), (0.48, 0.02, 0.30), mat_white, parent=house)

# Chrome Faucet
hx, hy, hz = 0.0, 11.8, 5.2
faucet_pts = [(hx + sx, hy + sy + 0.22, hz + 0.85), (hx + sx, hy + sy + 0.22, hz + 1.18),
              (hx + sx, hy + sy + 0.10, hz + 1.24), (hx + sx, hy + sy - 0.02, hz + 1.10)]
curve_pipe("Faucet", faucet_pts, 0.022, mat_chrome, res=6)
cyl(0.03, 0.06, (hx + sx + 0.07, hy + sy + 0.22, hz + 0.98), mat_chrome, rot=(0, math.radians(90), 0))
faucet_tip = Vector((hx + sx, hy + sy - 0.02, hz + 1.08))
stream = cyl(0.014, 0.32, (faucet_tip.x, faucet_tip.y, faucet_tip.z - 0.16), mat_pipe_water, segs=12)
drip = ell((faucet_tip.x, faucet_tip.y, faucet_tip.z - 0.02), (0.014, 0.014, 0.018), mat_droplet)

# ---------------------------------------------------------------- WATER TOWER (toren)
tower = empty("Tower", (2.7, 11.0, 5.2))
LEG = 2.1
for tx in (-0.55, 0.55):
    for ty in (-0.55, 0.55):
        box((tx, ty, LEG / 2), (0.09, 0.09, LEG), mat_wood, parent=tower, bevel=0.01)
for side_y in (-0.55, 0.55):
    for sgn in (1, -1):
        box((0, side_y, LEG * 0.5), (0.05, 0.05, 1.55), mat_wood_lt, rot=(0, sgn * math.radians(40), 0), parent=tower)
for side_x in (-0.55, 0.55):
    for sgn in (1, -1):
        box((side_x, 0, LEG * 0.5), (0.05, 0.05, 1.55), mat_wood_lt, rot=(sgn * math.radians(40), 0, 0), parent=tower)
box((0, 0, LEG + 0.04), (1.35, 1.35, 0.08), mat_wood, parent=tower, bevel=0.01)
TOREN_H = 1.15
cyl(0.56, TOREN_H, (0, 0, LEG + 0.08 + TOREN_H / 2), mat_toren, segs=32, parent=tower)
for k in range(4):
    torus(0.565, 0.018, (0, 0, LEG + 0.2 + k * 0.28), mat_toren, parent=tower)
ell((0, 0, LEG + 0.08 + TOREN_H), (0.56, 0.56, 0.16), mat_toren, parent=tower, segs=32)
cyl(0.16, 0.08, (0, 0, LEG + 0.08 + TOREN_H + 0.14), mat_toren, parent=tower)
g_base = LEG + 0.14
cyl(0.04, 1.0, (0, -0.60, g_base + 0.5), mat_glass, segs=14, parent=tower)
gauge = cyl(0.028, 1.0, (0, -0.60, g_base + 0.5), mat_pipe_water, segs=14, parent=tower)
tw = Vector((2.7, 11.0, 5.2))
curve_pipe("HousePipe", [(tw.x - 0.3, tw.y + 0.2, tw.z + LEG + 0.12), (tw.x - 0.35, tw.y + 0.2, tw.z + 1.0),
                         (tw.x - 0.9, tw.y + 0.5, tw.z + 0.9), (HW / 2 + 0.05, 11.8 + 0.5, 5.2 + 0.9)], 0.035, mat_pvc)

# ---------------------------------------------------------------- STONE DAM
dam = empty("StoneDam", (0, 0, 0))
for k in range(36):
    layer = k % 2
    yy = -5.0 + (k // 2) * 0.28 + rng.uniform(-0.05, 0.05)
    xx = 3.25 + (0.12 if layer else -0.12) + rng.uniform(-0.06, 0.06)
    s = rng.uniform(0.20, 0.32)
    inst(f"DamRock{k}", rock_meshes[k % 4], (xx, yy, -0.45 + s * (0.7 + layer * 0.9)),
         (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 6)), (s * 1.25, s, s * 0.9), parent=dam)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=4, y_segments=28, size=1.0)
for v in bm.verts:
    u = (v.co.x + 1) * 0.5
    v.co.y = -5.0 + (v.co.y + 1) * 0.5 * 4.7
    v.co.x = 3.05 - 0.25 * u
    v.co.z = 0.18 - 0.30 * u * u
fall_me = bpy.data.meshes.new("Waterfall")
bm.to_mesh(fall_me)
bm.free()
fall = bpy.data.objects.new("Waterfall", fall_me)
scene.collection.objects.link(fall)
fall.data.materials.append(mat_fall)
fall.parent = dam

# ---------------------------------------------------------------- PIPES & DETAILED RAM PUMP
PUMP = Vector((1.05, 0.05, terrain_z(1.05, 0.05) + 0.03))
OUTLET = PUMP + Vector((0.10, 0.20, 0.40))

deliv_pts = [tuple(OUTLET), tuple(PUMP + Vector((0.10, 0.34, 0.20)))]
for i in range(26):
    u = i / 25
    p, t_, n_ = stair_frame(u)
    c = p + n_ * 0.95
    deliv_pts.append((c.x, c.y, terrain_z(c.x, c.y) + 0.10))
deliv_pts += [(tw.x - 0.62, tw.y - 0.62, tw.z + 0.12), (tw.x - 0.62, tw.y - 0.62, tw.z + LEG + 0.9),
              (tw.x - 0.3, tw.y - 0.3, tw.z + LEG + 1.42), (tw.x - 0.1, tw.y - 0.1, tw.z + LEG + 1.36)]
deliv_pipe = curve_pipe("DeliveryPipe", deliv_pts, 0.045, mat_pipe_clear)
deliv_water = curve_pipe("DeliveryWater", deliv_pts, 0.032, mat_pipe_water)

lens = [0.0]
for i in range(1, len(deliv_pts)):
    lens.append(lens[-1] + (Vector(deliv_pts[i]) - Vector(deliv_pts[i - 1])).length)


def frac_at_u(u):
    fi = 2 + u * 25
    i0 = int(fi)
    a = fi - i0
    l = lens[i0] + a * (lens[min(i0 + 1, len(lens) - 1)] - lens[i0])
    return l / lens[-1]


STEP2 = frac_at_u(2 / (N_STEPS - 1))
STEP8 = frac_at_u(8 / (N_STEPS - 1))

intake_pts = [(1.55, -1.3, -0.30), (1.45, -0.55, -0.08), (1.25, 0.05, 0.25), tuple(OUTLET)]
intake_pipe = curve_pipe("IntakePipe", intake_pts, 0.045, mat_pipe_clear)
intake_water = curve_pipe("IntakeWater", intake_pts, 0.032, mat_pipe_water)
strainer = cyl(0.075, 0.16, intake_pts[0], mat_iron_dark, rot=(math.radians(80), 0, 0))

drive_pts = [(3.75, -1.6, -0.18), (3.3, -0.9, 0.12), (2.5, -0.35, 0.22), (1.9, 0.05, 0.25), tuple(PUMP + Vector((0.52, 0, 0.22)))]
drive_pipe = curve_pipe("DrivePipe", drive_pts, 0.07, mat_iron)
drive_strainer = cyl(0.10, 0.18, drive_pts[0], mat_iron_dark, rot=(math.radians(70), 0, 0))

ram = empty("RamPump", tuple(PUMP))
box((0, 0.05, 0.05), (1.48, 0.82, 0.12), mat_concrete, parent=ram, bevel=0.02)
cyl(0.085, 1.06, (0, 0, 0.22), mat_iron, rot=(0, math.radians(90), 0), parent=ram)
# Structural cast-iron ribs & bolted flanges
for fx in (-0.52, -0.12, 0.30, 0.52):
    cyl(0.135, 0.042, (fx, 0, 0.22), mat_iron, rot=(0, math.radians(90), 0), parent=ram)
    for bi in range(6):
        a = bi * math.pi / 3
        cyl(0.013, 0.072, (fx, math.cos(a) * 0.108, 0.22 + math.sin(a) * 0.108), mat_bolt,
            rot=(0, math.radians(90), 0), segs=6, parent=ram)
for rx_ in (-0.38, -0.26, 0.02, 0.18):
    box((rx_, 0, 0.12), (0.04, 0.18, 0.10), mat_iron_dark, parent=ram)

gate = empty("GateValve", (-0.32, 0, 0.30), parent=ram)
cyl(0.06, 0.12, (0, 0, 0.02), mat_valve, parent=gate)
cyl(0.015, 0.22, (0, 0, 0.17), mat_bolt, parent=gate)
gate_wheel = empty("GateWheel", (0, 0, 0.28), parent=gate)
torus(0.105, 0.016, (0, 0, 0), mat_valve, parent=gate_wheel)
for k in range(4):
    box((0, 0, 0), (0.21, 0.014, 0.014), mat_valve, rot=(0, 0, k * math.pi / 4), parent=gate_wheel)

waste = empty("WasteValve", (-0.32, 0, 0.22), parent=ram)
half_shell(0.132, 0.34, (0, 0, 0.17), mat_iron, mat_cut, parent=waste)
cyl(0.134, 0.34, (0, 0, 0.17), mat_glass, segs=32, parent=waste)
cyl(0.055, 0.02, (0, 0, 0.06), mat_iron_dark, parent=waste)
disc = empty("WasteDisc", (0, 0, 0.10), parent=waste)
cyl(0.092, 0.024, (0, 0, 0), mat_orange, parent=disc)
cyl(0.012, 0.26, (0, 0, 0.12), mat_bolt, parent=disc)
torus(0.026, 0.006, (0, 0, 0.27), mat_bolt, parent=disc)

check = empty("CheckValve", (0.10, 0, 0.30), parent=ram)
half_shell(0.112, 0.24, (0, 0, 0.0), mat_iron, mat_cut, parent=check)
cyl(0.114, 0.24, (0, 0, 0.0), mat_glass, segs=32, parent=check)
flap = empty("CheckFlap", (0, 0.08, -0.02), parent=check)
box((0, -0.08, 0), (0.17, 0.16, 0.022), mat_orange, parent=flap, bevel=0.005)
cyl(0.01, 0.18, (0, 0, 0), mat_bolt, rot=(0, math.radians(90), 0), parent=flap)
cyl(0.022, 0.16, (0, 0.13, 0.10), mat_iron, rot=(math.radians(90), 0, 0), parent=check)

air = empty("AirChamber", (0.10, 0, 0.42), parent=ram)
cyl(0.145, 0.05, (0, 0, 0.0), mat_iron, parent=air)
cyl(0.132, 0.62, (0, 0, 0.33), mat_glass, segs=32, parent=air)
ell((0, 0, 0.64), (0.132, 0.132, 0.10), mat_glass, parent=air, segs=32)
cyl(0.145, 0.04, (0, 0, 0.64), mat_iron, parent=air)
# Pressure gauge dial with visible red/black needle facing camera
cyl(0.046, 0.032, (-0.145, -0.04, 0.48), mat_chrome, rot=(math.radians(90), 0, 0), parent=air)
cyl(0.038, 0.036, (-0.145, -0.044, 0.48), mat_white, rot=(math.radians(90), 0, 0), parent=air)
box((-0.145, -0.064, 0.49), (0.005, 0.004, 0.026), mat_jar, rot=(0, math.radians(-32), 0), parent=air)
cyl(0.014, 0.06, (-0.125, -0.02, 0.48), mat_iron, rot=(0, math.radians(90), 0), parent=air)
air_water = empty("AirWater", (0, 0, 0.02), parent=air)
cyl(0.118, 1.0, (0, 0, 0.5), mat_pipe_water, segs=32, parent=air_water)

geyser_root = empty("GeyserRoot", tuple(PUMP + Vector((-0.12, 0, 0.30))))
geyser = cone(0.052, 0.085, 1.85, (0, 0, 0.92), mat_pipe_water, segs=16, parent=geyser_root)
# Organic foamy spray crown at the top of the geyser instead of a flat cone cap!
ell((0, 0, 1.84), (0.11, 0.11, 0.14), mat_droplet, parent=geyser_root, segs=14)
for ci_ in range(6):
    ca_ = ci_ * math.pi / 3
    ell((math.cos(ca_) * 0.085, math.sin(ca_) * 0.085, 1.82 + (ci_ % 2) * 0.05), (0.052, 0.052, 0.065), mat_bubble, parent=geyser_root, segs=10)
splash = torus(0.16, 0.035, (0, 0, 0.02), mat_droplet, parent=geyser_root, sc=(1, 1, 0.5))
droplets = [(ell((0, 0, -5), (0.025, 0.025, 0.03), mat_droplet, segs=10), k) for k in range(22)]
bubbles = [(ell((0, 0, -5), (0.018, 0.018, 0.018), mat_bubble, segs=10), k) for k in range(36)]

# ---------------------------------------------------------------- HERO (Snug proportions, expressive + steaming coffee mug!)
hero = empty("Hero", (0, 0, 0))
pelvis = empty("Pelvis", (0, 0, 0.63), parent=hero)
pelv_m = cyl(0.138, 0.18, (0, 0, 0.02), mat_shorts, parent=pelvis, segs=24)
pelv_m.scale = (1.0, 0.80, 1.0)
belt_m = cyl(0.141, 0.032, (0, 0, 0.105), mat_ribbon, parent=pelvis, segs=24)
belt_m.scale = (1.0, 0.81, 1.0)

legs = {}
for side, sx_ in (("L", -0.085), ("R", 0.085)):
    hip = empty("Hip" + side, (sx_, 0, -0.02), parent=pelvis)
    cyl(0.072, 0.15, (0, 0, -0.075), mat_shorts, parent=hip, segs=20)
    ell((0, 0, -0.02), (0.074, 0.074, 0.065), mat_shorts, parent=hip, sub=1)
    cyl(0.056, 0.18, (0, 0, -0.21), mat_skin, parent=hip, segs=18)
    knee = empty("Knee" + side, (0, 0, -0.30), parent=hip)
    ell((0, 0, 0), (0.054, 0.054, 0.054), mat_skin, parent=knee)
    cyl(0.050, 0.27, (0, 0, -0.145), mat_skin, parent=knee, segs=18)
    ankle = empty("Ankle" + side, (0, 0, -0.29), parent=knee)
    ell((0, -0.035, -0.02), (0.045, 0.085, 0.032), mat_skin, parent=ankle, sub=1)
    box((0, -0.04, -0.055), (0.11, 0.24, 0.022), mat_sandal, parent=ankle, bevel=0.01)
    for dx in (-0.04, 0.04):
        cyl(0.007, 0.10, (dx * 0.6, -0.08, -0.03), mat_sandal,
            rot=(0, math.radians(90 - (25 if dx > 0 else -25)), math.radians(60 if dx > 0 else -60)), parent=ankle, segs=6)
    legs[side] = (hip, knee)

spine = empty("Spine", (0, 0, 0.08), parent=pelvis)
torso = cyl(0.148, 0.34, (0, 0, 0.20), mat_shirt, parent=spine, segs=28)
torso.scale = (1.0, 0.78, 1.0)
ell((0, 0, 0.365), (0.148, 0.115, 0.055), mat_shirt, parent=spine, segs=24)
torus(0.068, 0.020, (0, 0, 0.405), mat_collar, parent=spine, sc=(1.05, 0.9, 0.7))
for dx in (-0.04, 0.04):
    box((dx, -0.075, 0.38), (0.055, 0.012, 0.042), mat_collar,
        rot=(math.radians(-25), 0, math.radians(-28 if dx < 0 else 28)), parent=spine)
for k in range(3):
    ell((0, -0.121, 0.31 - k * 0.065), (0.009, 0.005, 0.009), mat_white, parent=spine)
box((0, -0.119, 0.24), (0.020, 0.005, 0.22), mat_collar, parent=spine)

arms = {}
for side, sx_ in (("L", -0.172), ("R", 0.172)):
    sh = empty("Shoulder" + side, (sx_, 0, 0.355), parent=spine)
    ell((0, 0, -0.04), (0.064, 0.064, 0.082), mat_shirt, parent=sh, sub=1)
    cyl(0.041, 0.17, (0, 0, -0.165), mat_skin, parent=sh, segs=18)
    el = empty("Elbow" + side, (0, 0, -0.25), parent=sh)
    ell((0, 0, 0), (0.040, 0.040, 0.040), mat_skin, parent=el)
    cyl(0.037, 0.21, (0, 0, -0.115), mat_skin, parent=el, segs=18)
    wr = empty("Wrist" + side, (0, 0, -0.23), parent=el)
    ell((0, 0, -0.042), (0.034, 0.022, 0.044), mat_skin, parent=wr, sub=1)
    fing = empty("Fingers" + side, (0, -0.004, -0.075), parent=wr)
    ell((0, 0, -0.022), (0.031, 0.022, 0.032), mat_skin, parent=fing, sub=1)
    th = empty("Thumb" + side, (-0.024 if side == "R" else 0.024, -0.022, -0.032), parent=wr)
    ell((0, 0, -0.024), (0.013, 0.013, 0.032), mat_skin, parent=th, sub=1)
    arms[side] = (sh, el, wr, fing, th)

cyl(0.05, 0.10, (0, 0, 0.45), mat_skin, parent=spine)
head = empty("Head", (0, 0, 0.47), parent=spine)
ell((0, 0, 0.13), (0.135, 0.14, 0.155), mat_skin, parent=head, sub=1, segs=24)
ell((0, 0.035, 0.19), (0.142, 0.13, 0.12), mat_hair, parent=head, sub=1)
for dx in (-0.135, 0.135):
    ell((dx, 0.01, 0.12), (0.022, 0.03, 0.042), mat_skin, parent=head, sub=1)
ell((0, -0.142, 0.10), (0.022, 0.025, 0.03), mat_skin, parent=head, sub=1)

lids, brows = [], []
for dx in (-0.05, 0.05):
    ell((dx, -0.118, 0.135), (0.030, 0.016, 0.038), mat_white, parent=head)
    ell((dx, -0.130, 0.132), (0.019, 0.008, 0.023), mat_iris, parent=head)
    ell((dx, -0.136, 0.132), (0.010, 0.005, 0.012), mat_black, parent=head)
    ell((dx + 0.007, -0.139, 0.142), (0.004, 0.003, 0.004), mat_catch, parent=head, segs=8)
    lid = ell((dx, -0.120, 0.172), (0.034, 0.020, 0.010), mat_skin, parent=head)
    lids.append(lid)
    br = empty("Brow", (dx, -0.128, 0.19), parent=head)
    box((0, 0, 0), (0.05, 0.012, 0.011), mat_hair, parent=br, bevel=0.004)
    brows.append(br)

mouth_root = empty("MouthRoot", (0, -0.126, 0.055), parent=head)
m_effort = empty("MouthEffort", (0, 0, 0), parent=mouth_root)
box((0, 0, 0), (0.05, 0.010, 0.009), mat_mouth, rot=(0, math.radians(12), 0), parent=m_effort)
m_shock = empty("MouthShock", (0, 0, 0), parent=mouth_root)
ell((0, 0, 0), (0.022, 0.010, 0.032), mat_mouth, parent=m_shock)
ell((0, -0.004, -0.016), (0.014, 0.006, 0.010), mat_tongue, parent=m_shock)
m_focus = empty("MouthFocus", (0, 0, 0), parent=mouth_root)
ell((0, 0, 0), (0.032, 0.008, 0.008), mat_mouth, parent=m_focus)
m_smile = empty("MouthSmile", (0, 0, 0), parent=mouth_root)
# Warm crescent smile (friendly grin, never looks like screaming!)
ell((0, 0, -0.002), (0.046, 0.008, 0.014), mat_mouth, parent=m_smile)
box((0, -0.006, 0.004), (0.052, 0.005, 0.007), mat_white, parent=m_smile)
ell((0, -0.005, -0.009), (0.022, 0.005, 0.005), mat_tongue, parent=m_smile)
# Curved smile corners
for sx_m in (-0.040, 0.040):
    ell((sx_m, 0.001, 0.005), (0.011, 0.006, 0.007), mat_mouth, parent=m_smile)
mouths = {"effort": m_effort, "shock": m_shock, "focus": m_focus, "smile": m_smile}

# Straw Hat
ell((0, 0, 0.275), (0.150, 0.150, 0.085), mat_straw, parent=head, sub=1)
brim = cone(0.31, 0.17, 0.045, (0, 0, 0.225), mat_straw, parent=head, segs=32)
add_sub(brim, 1)
cyl(0.152, 0.035, (0, 0, 0.25), mat_ribbon, parent=head, segs=32)

# Bucket in Right Hand (v01) + Steaming Orange Coffee Mug in Left Hand (v07 outro!)
wrR, wrL = arms["R"][2], arms["L"][2]
bucket = empty("Bucket", (0, 0, -0.10), parent=wrR)
bk = cone(0.115, 0.145, 0.25, (0, 0, -0.17), mat_bucket, parent=bucket, segs=24)
bm = bmesh.new()
bm.from_mesh(bk.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9], context="FACES_ONLY")
bm.to_mesh(bk.data)
bm.free()
bk.modifiers.new("Sol", "SOLIDIFY").thickness = 0.008
torus(0.147, 0.008, (0, 0, -0.045), mat_bucket, parent=bucket)
torus(0.14, 0.005, (0, 0, -0.045), mat_bolt, rot=(math.radians(90), 0, 0), parent=bucket, sc=(1, 1, 0.75))
cyl(0.13, 0.01, (0, 0, -0.08), mat_pipe_water, parent=bucket, segs=24)

hero_mug = empty("HeroMug", (0.0, -0.035, -0.065), parent=wrL)
# Upright mug cup + dark coffee surface inside + handle + rising steam
cyl(0.046, 0.095, (0, 0, 0), mat_mug, parent=hero_mug, segs=20)
cyl(0.040, 0.008, (0, 0, 0.044), mat_hair, parent=hero_mug, segs=18)
torus(0.028, 0.008, (-0.046, 0, 0), mat_mug, rot=(math.radians(90), 0, 0), parent=hero_mug)
steam_puffs = [ell((0, 0, 0.07 + k * 0.045), (0.018, 0.018, 0.022), mat_steam, parent=hero_mug, segs=8) for k in range(3)]

# ---------------------------------------------------------------- VISIBILITY TIMELINE
show_between(dam, t3)
show_between(intake_pipe, t2, t4)
show_between(intake_water, t2, t4)
show_between(strainer, t2, t4)
show_between(deliv_pipe, t2)
show_between(drive_pipe, t4)
show_between(drive_strainer, t4)
show_between(ram, t4)
show_between(gate, t4, t6)
show_between(waste, t6)
show_between(check, t5)
show_between(air, t6)
show_between(bucket, 0.0, t2)
show_between(hero_mug, t7)
show_between(stream, t7 + 2.2)
show_between(geyser_root, t4 + 2.0, t5 - 0.2)

dw = deliv_water.data
for fr, val in ((1, 0.0), (f_at(t2 + 0.6), 0.0), (f_at(t2 + 2.6), STEP2), (f_at(t3 + 2.4), STEP2),
                (f_at(t3 + 4.2), STEP8), (f_at(t5 + 1.0), STEP8), (f_at(t6 + 3.5), 0.72), (f_at(t7 + 2.0), 1.0)):
    dw.bevel_factor_end = val
    dw.keyframe_insert("bevel_factor_end", frame=fr)
iw = intake_water.data
for fr, val in ((1, 0.0), (f_at(t2 + 0.4), 0.0), (f_at(t2 + 1.0), 1.0)):
    iw.bevel_factor_end = val
    iw.keyframe_insert("bevel_factor_end", frame=fr)

for fr, lvl in ((1, 0.06), (f_at(t6 + 2.0), 0.06), (f_at(t7 + 2.2), 0.95)):
    gauge.scale = (1, 1, lvl)
    gauge.location.z = g_base + lvl * 0.5
    gauge.keyframe_insert("scale", frame=fr)
    gauge.keyframe_insert("location", frame=fr)

# ---------------------------------------------------------------- LIVELY ACTING ANIMATION (ANTI-ROBOT!)
def poly_point(pts, u):
    seg_len = [0.0]
    for i in range(1, len(pts)):
        seg_len.append(seg_len[-1] + (Vector(pts[i]) - Vector(pts[i - 1])).length)
    L = seg_len[-1] * u
    for i in range(1, len(pts)):
        if seg_len[i] >= L:
            a = (L - seg_len[i - 1]) / max(1e-6, seg_len[i] - seg_len[i - 1])
            return Vector(pts[i - 1]).lerp(Vector(pts[i]), a)
    return Vector(pts[-1])


def mouth_state(t):
    if t < t2:
        return "effort"
    if t < t4:
        return "focus" if t < t2 + 2.6 else "effort"
    if t < t5:
        return "shock" if t > t4 + 2.0 else "focus"
    if t < t7:
        return "focus"
    return "smile"


hipL, kneeL = legs["L"]
hipR, kneeR = legs["R"]
shL, elL, wrL_, fgL, thL = arms["L"]
shR, elR, wrR_, fgR, thR = arms["R"]
anim_objs = [hero, pelvis, spine, head, hipL, hipR, kneeL, kneeR, shL, shR, elL, elR, wrL_, wrR_, fgL, fgR, thL, thR] + brows + lids
GEY_FR = PUMP + Vector((-0.12, 0, 0.30))

for fr in range(1, TOTAL_FRAMES + 1):
    t = (fr - 1) / FPS
    P = {o.name: [0.0, 0.0, 0.0] for o in anim_objs}
    pelvis_z = 0.63
    spine_x, spine_y, spine_z = 0.0, 0.0, 0.0
    fistL, fistR = 1.0, 1.0
    brow_rot, brow_z = 0.0, 0.0

    if t < t2:
        # Climbing winding stairs with natural torso sway, hip bob & head glance up!
        u = 0.02 + 0.28 * smooth01((t - (t1 + 0.6)) / max(0.5, t2 - t1 - 0.6))
        p, tg, n_ = stair_frame(u)
        hero_loc = (p.x, p.y, p.z + 0.12)
        hero_rz = math.atan2(tg.x, -tg.y)
        ph = t * 6.4
        sw = math.sin(ph)
        P["HipL"][0] = -0.52 * sw - 0.18
        P["HipR"][0] = 0.52 * sw - 0.18
        P["KneeL"][0] = 0.22 + 0.68 * max(0.0, sw)
        P["KneeR"][0] = 0.22 + 0.68 * max(0.0, -sw)
        P["ShoulderL"][0] = 0.52 * sw
        P["ElbowL"][0] = -0.35 - 0.20 * max(0.0, -sw)
        P["ShoulderR"][1] = -0.22
        P["ElbowR"][0] = -0.08 + 0.08 * math.sin(ph - 0.6)
        spine_x = 0.18 + 0.04 * abs(sw)
        spine_y = 0.06 * sw
        spine_z = -0.14 * sw
        P["Head"][0] = -0.18 + 0.08 * math.sin(t * 2.2)
        pelvis_z = 0.61 + 0.022 * abs(math.cos(ph))
        brow_rot = 0.22
    elif t < t3:
        # Inspecting stopped water at step 2: leans down, points with right hand, scratches head!
        hero_loc = (0.35, -0.05, terrain_z(0.35, -0.05) + 0.02)
        hero_rz = math.radians(-145)
        lean = 0.32 * smooth01((t - t2) / 0.8)
        spine_x = lean + 0.04 * math.sin(t * 3.0)
        spine_z = 0.16 * math.sin((t - t2) * 1.4)
        P["Head"][0] = -0.28 + 0.12 * math.sin(t * 2.5)
        P["Head"][2] = 0.18 * math.sin(t * 1.6)
        P["ShoulderR"][0] = -0.85 - 0.18 * math.sin(t * 3.6)  # pointing toward pipe
        P["ElbowR"][0] = -0.35
        P["ShoulderL"][0] = -0.35  # hand on hip
        P["ShoulderL"][1] = 0.38
        P["ElbowL"][0] = -1.2
        brow_rot = 0.20
    elif t < t4:
        # Building stone dam: energetic torso twist & pushing motions!
        hero_loc = (2.55, -0.05, terrain_z(2.55, -0.05) + 0.02)
        hero_rz = math.radians(-115)
        push = math.sin((t - t3) * 4.2)
        spine_x = 0.30 + 0.14 * push
        spine_z = 0.22 * push
        P["HipL"][0] = -0.25; P["KneeL"][0] = 0.45
        P["HipR"][0] = 0.15; P["KneeR"][0] = 0.20
        P["ShoulderR"][0] = -1.05 - 0.35 * push; P["ElbowR"][0] = -0.45 + 0.25 * push
        P["ShoulderL"][0] = -0.95 - 0.35 * push; P["ElbowL"][0] = -0.50 + 0.25 * push
        P["Head"][0] = -0.22
        brow_rot = 0.18
    elif t < t7:
        # Crouching by Ram Pump: twisting gate valve -> SHOCKED RECOIL on geyser -> nodding to tek-tek-tek!
        hero_loc = (PUMP.x - 0.78, PUMP.y - 0.35, PUMP.z)
        hero_rz = math.radians(108)
        pelvis_z = 0.34
        P["HipL"][0] = -1.45; P["HipR"][0] = -1.35
        P["KneeL"][0] = 2.0; P["KneeR"][0] = 1.9
        P["HipL"][1] = 0.16; P["HipR"][1] = -0.16
        if t < t4 + 2.0:
            # Twisting valve wheel vigorously
            tw_ = math.sin((t - t4) * 7.5)
            spine_x = 0.32 + 0.06 * tw_
            spine_z = 0.12 * tw_
            P["ShoulderR"][0] = -1.10; P["ElbowR"][0] = -0.55
            P["WristR"][1] = 0.55 * tw_
            P["ShoulderL"][0] = -0.80; P["ElbowL"][0] = -0.75
            P["Head"][0] = -0.20
        elif t < t5:
            # SHOCKED RECOIL watching geyser shoot up!
            rec = smooth01((t - (t4 + 2.0)) / 0.35)
            spine_x = 0.32 - 0.42 * rec
            pelvis_z = 0.34 + 0.04 * rec
            P["Head"][0] = -0.15 + 0.55 * rec + 0.06 * math.sin(t * 9.0)
            P["ShoulderL"][0] = -0.80 - 0.75 * rec; P["ShoulderL"][1] = 0.45 * rec; P["ElbowL"][0] = -0.95
            P["ShoulderR"][0] = -1.05 - 0.65 * rec; P["ShoulderR"][1] = -0.45 * rec; P["ElbowR"][0] = -0.90
            brow_z = 0.015
        else:
            # Watching automatic tek-tek-tek & wiping brow then cheering!
            nod = math.sin(t * 6.5)
            spine_x = 0.22 + 0.05 * nod
            P["Head"][0] = -0.14 + 0.14 * nod
            if t < t6 + 2.2:
                P["ShoulderR"][0] = -1.05; P["ElbowR"][0] = -0.55
                P["ShoulderL"][0] = -2.15 + 0.15 * math.sin(t * 6.0); P["ElbowL"][0] = -1.45  # wiping brow
            else:
                # Excited fist pump while crouching!
                P["ShoulderL"][0] = -1.85 + 0.35 * math.sin(t * 8.0); P["ElbowL"][0] = -0.85
                P["ShoulderR"][0] = -1.85 - 0.35 * math.sin(t * 8.0); P["ElbowR"][0] = -0.85
    else:
        # LIVELY FINALE (NO STATIC ROBOT, FACE 100% CLEAR, MUG ALWAYS UPRIGHT!):
        dt_end = t - t7
        hero_loc = (-0.82, 10.12, 5.22)
        sway = math.sin(dt_end * 2.2)
        hero_rz = math.radians(-16) + 0.08 * sway
        pelvis_z = 0.63 + 0.012 * abs(math.sin(dt_end * 4.4))
        spine_y = 0.05 * sway
        spine_z = 0.10 * math.sin(dt_end * 1.9)
        P["Head"][1] = 0.07 * math.sin(dt_end * 2.4)
        P["Head"][2] = -0.10 * math.sin(dt_end * 1.9)
        P["HipL"][0] = 0.06 * sway; P["HipR"][0] = -0.06 * sway
        P["KneeL"][0] = 0.08 * max(0, sway); P["KneeR"][0] = 0.08 * max(0, -sway)

        if dt_end < 5.0:
            # Left hand holds steaming upright coffee mug near chest (face & smile 100% unobstructed!)
            sip = smooth01((dt_end - 3.6) / 0.8) * (1.0 - smooth01((dt_end - 4.7) / 0.5))
            P["ShoulderL"][0] = -0.40 - 0.22 * sip
            P["ShoulderL"][1] = 0.24
            P["ElbowL"][0] = -1.02 - 0.25 * sip
            P["Head"][0] = -0.03 + 0.10 * sip
            # Right arm lifts UP & OUT to side waving happily beside the window!
            wave_osc = math.sin(dt_end * 7.5)
            P["ShoulderR"][0] = -0.48
            P["ShoulderR"][1] = -1.05 - 0.10 * wave_osc
            P["ElbowR"][0] = -1.55
            P["ElbowR"][1] = -0.20 + 0.34 * wave_osc
            fistL = 0.55
        else:
            # Holds steaming mug relaxed + enthusiastic right-hand thumbs-up lifted cheerfully!
            dt_w = dt_end - 5.0
            pump_osc = math.sin(dt_w * 6.0)
            P["ShoulderL"][0] = -0.38 + 0.08 * math.sin(dt_w * 3.5)
            P["ShoulderL"][1] = 0.26
            P["ElbowL"][0] = -1.02
            P["ShoulderR"][0] = -0.78 - 0.16 * pump_osc
            P["ShoulderR"][1] = -0.58
            P["ElbowR"][0] = -1.25 + 0.18 * pump_osc
            P["WristR"][1] = -0.45
            P["Head"][0] = 0.08 * math.sin(dt_w * 4.5)
            fistL, fistR = 0.55, 0.38
        brow_z = 0.008 + 0.004 * math.sin(dt_end * 3.5)
        # Keep coffee mug strictly upright regardless of arm bend!
        hero_mug.rotation_euler = (-(P["ShoulderL"][0] + P["ElbowL"][0]), -P["ShoulderL"][1], 0.0)
        if fr % 2 == 1 or fr == TOTAL_FRAMES:
            hero_mug.keyframe_insert("rotation_euler", frame=fr)

    hero.location = hero_loc
    hero.rotation_euler = (0, 0, hero_rz)
    pelvis.location = (0, 0, pelvis_z)
    spine.rotation_euler = (spine_x, spine_y, spine_z)
    for o in anim_objs[3:18]:
        if o.name in P:
            o.rotation_euler = tuple(P[o.name])
    fgL.scale = (1, 1, fistL)
    fgR.scale = (1, 1, fistR)
    for i, br in enumerate(brows):
        br.rotation_euler = (0, brow_rot * (1 if i == 0 else -1), 0)
        br.location.z = 0.19 + brow_z
    blink = (t % 3.2) > 3.08
    for lid in lids:
        lid.location.z = 0.142 if blink else 0.172
        lid.scale.z = 0.034 if blink else 0.010

    # Subtle wispy steam rising from coffee mug in v07
    for idx_s, sp_ in enumerate(steam_puffs):
        u_s = (t * 0.8 + idx_s / 3.0) % 1.0
        sp_.location = (-0.015 + 0.012 * math.sin(t * 4 + idx_s), 0, 0.055 + u_s * 0.12)
        sc_s = 0.010 + 0.011 * math.sin(math.pi * u_s)
        sp_.scale = (sc_s, sc_s, sc_s * 1.25)
        if fr % 3 == 1:
            sp_.keyframe_insert("location", frame=fr)
            sp_.keyframe_insert("scale", frame=fr)

    if fr % 2 == 1 or fr == TOTAL_FRAMES:
        hero.keyframe_insert("location", frame=fr)
        hero.keyframe_insert("rotation_euler", frame=fr)
        pelvis.keyframe_insert("location", frame=fr)
        for o in anim_objs[2:18]:
            o.keyframe_insert("rotation_euler", frame=fr)
        fgL.keyframe_insert("scale", frame=fr)
        fgR.keyframe_insert("scale", frame=fr)
        for o in brows + lids:
            o.keyframe_insert("location", frame=fr)
            o.keyframe_insert("rotation_euler", frame=fr)
            o.keyframe_insert("scale", frame=fr)

    st = mouth_state(t)
    prev = mouth_state(max(0.0, t - 1.0 / FPS))
    if fr == 1 or st != prev:
        for k, mo in mouths.items():
            if fr > 1:
                key_scale(mo, fr - 1, 1.0 if k == prev else 0.0001)
            key_scale(mo, fr, 1.0 if k == st else 0.0001)

    for body, idx in fish:
        a = t * (0.9 + idx * 0.07) + idx * 0.8
        cx = -2.0 + (idx % 4) * 1.3
        body.location = (cx + 1.1 * math.cos(a), -2.4 + (idx // 4) * 1.1 + 0.6 * math.sin(a), -0.28)
        body.rotation_euler = (0, 0, a + math.pi)
        if fr % 3 == 1:
            body.keyframe_insert("location", frame=fr)
            body.keyframe_insert("rotation_euler", frame=fr)

    if t < t1 + 1.0:
        k_ = (t * 1.3) % 1.0
        drip.location = (faucet_tip.x, faucet_tip.y, faucet_tip.z - 0.02 - 0.28 * k_ * k_)
        drip.scale = (0.014, 0.014, 0.018)
    else:
        drip.scale = (0.0001, 0.0001, 0.0001)
    if fr % 2 == 1:
        drip.keyframe_insert("location", frame=fr)
        drip.keyframe_insert("scale", frame=fr)

    if t4 <= t < t6 and fr % 2 == 1:
        gate_wheel.rotation_euler = (0, 0, t * 3.5)
        gate_wheel.keyframe_insert("rotation_euler", frame=fr)
    if t >= t6 and fr % 2 == 1:
        pulse = 0.5 + 0.5 * math.sin(t * 13.0)
        disc.location.z = 0.08 + pulse * 0.12
        disc.keyframe_insert("location", frame=fr)
    if t >= t5 and fr % 2 == 1:
        pulse = 0.5 + 0.5 * math.sin(t * 13.0)
        flap.rotation_euler = (-(1 - pulse) * 0.9, 0, 0)
        flap.keyframe_insert("rotation_euler", frame=fr)
    if t >= t6 and fr % 2 == 1:
        pulse = 0.5 + 0.5 * math.sin(t * 13.0 - 0.6)
        air_water.scale = (1, 1, 0.32 + 0.06 * pulse)
        air_water.keyframe_insert("scale", frame=fr)

    for d_, k in droplets:
        if t4 + 2.0 <= t < t5 - 0.2:
            ph = ((t - t4) * 0.9 + k / 22.0) % 1.0
            ang = k * 2.4
            r_ = 0.9 * ph
            d_.location = (GEY_FR.x + math.cos(ang) * r_, GEY_FR.y + math.sin(ang) * r_, GEY_FR.z + 2.0 * (1 - (2 * ph - 1) ** 2) * 0.9 + 0.2)
            d_.scale = (0.025, 0.025, 0.03)
        else:
            d_.location = (0, 0, -5)
            d_.scale = (0.0001, 0.0001, 0.0001)
        if fr % 2 == 1:
            d_.keyframe_insert("location", frame=fr)
            d_.keyframe_insert("scale", frame=fr)

    for b_, k in bubbles:
        if t >= t5:
            ph = (t * 0.55 + k / 36.0) % 1.0
            grp = k % 3
            if grp == 0:
                pos = poly_point(drive_pts, ph)
            elif grp == 1 and t >= t6:
                pos = PUMP + Vector((0.10 + 0.05 * math.sin(k), 0.02 * math.cos(k), 0.30 + ph * 0.62))
            else:
                pos = poly_point(deliv_pts[:8], ph)
            b_.location = pos
            b_.scale = (0.018, 0.018, 0.018)
        else:
            b_.location = (0, 0, -5)
            b_.scale = (0.0001, 0.0001, 0.0001)
        if fr % 2 == 1:
            b_.keyframe_insert("location", frame=fr)
            b_.keyframe_insert("scale", frame=fr)

# ---------------------------------------------------------------- MULTI-SHOT CAMERA
cam_data = bpy.data.cameras.new("MainCam")
cam_data.lens = 32
cam_data.clip_end = 200
cam = bpy.data.objects.new("MainCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
tgt = empty("CamTarget", (0, 0, 0))
tr = cam.constraints.new(type="TRACK_TO")
tr.target = tgt
tr.track_axis = "TRACK_NEGATIVE_Z"
tr.up_axis = "UP_Y"

SHOTS = [
    (0.0, (0.75, 9.55, 6.55), (0.70, 11.15, 6.15), 30),
    (t1 + 1.0, (-3.4, -0.8, 2.3), (0.2, 2.8, 1.5), 30),
    (t2, (3.1, -2.5, 1.5), (0.50, 0.85, 0.65), 30),
    (t3, (1.6, -5.6, 1.4), (3.2, -2.4, 0.0), 32),
    (t3 + 2.4, (3.2, 0.6, 2.6), (0.7, 3.2, 1.4), 32),
    (t4, (3.0, -1.9, 1.3), (1.0, 0.05, 0.9), 30),
    (t5, (1.30, -0.95, 0.62), (1.13, 0.05, 0.38), 40),
    (t6, (0.82, -1.25, 0.82), (0.95, 0.05, 0.62), 36),
    (t7, (5.2, 7.6, 7.8), (2.6, 11.0, 7.2), 32),
    (t7 + 2.2, (0.75, 9.55, 6.55), (0.70, 11.15, 6.15), 30),
    (t7 + 3.8, (-1.95, 8.05, 6.38), (-0.52, 10.35, 6.16), 30),
]
for i, (st, pos, look, lens_mm) in enumerate(SHOTS):
    f0 = f_at(st)
    f1 = (f_at(SHOTS[i + 1][0]) - 1) if i + 1 < len(SHOTS) else TOTAL_FRAMES
    p0, l0 = Vector(pos), Vector(look)
    p1 = p0.lerp(l0, 0.08)
    cam.location = p0
    tgt.location = l0
    cam_data.lens = lens_mm
    cam.keyframe_insert("location", frame=f0)
    tgt.keyframe_insert("location", frame=f0)
    cam_data.keyframe_insert("lens", frame=f0)
    cam.location = p1
    cam.keyframe_insert("location", frame=max(f0 + 1, f1))
    tgt.keyframe_insert("location", frame=max(f0 + 1, f1))
    cam_data.keyframe_insert("lens", frame=max(f0 + 1, f1))

blend_path = os.path.join(PROJ, "pompa_hidram.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print(f"SAVED {blend_path} TOTAL_FRAMES={TOTAL_FRAMES} DUR={TOTAL_DUR:.2f}s")
