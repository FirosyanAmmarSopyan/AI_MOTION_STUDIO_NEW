import bpy
import bmesh
import json
import math
import os
import random

PROJ = os.path.dirname(os.path.abspath(__file__))
FPS = 24
TOTAL_DUR = 16.5
TOTAL_FRAMES = int(TOTAL_DUR * FPS)  # 396 frames

def f_at(t):
    return max(1, min(TOTAL_FRAMES, int(round(t * FPS)) + 1))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 75
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = TOTAL_FRAMES

scene.eevee.taa_render_samples = 8
scene.eevee.use_raytracing = True
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = 0.08
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass

# Compositor: Emissive Bloom (FOG_GLOW) + Color Grading (ColorBalance)
scene.use_nodes = True
comp = bpy.data.node_groups.new("WarungComp", "CompositorNodeTree")
scene.compositing_node_group = comp
comp.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
rl = comp.nodes.new("CompositorNodeRLayers")
glare = comp.nodes.new("CompositorNodeGlare")
glare.inputs["Type"].default_value = "Bloom"
glare.inputs["Threshold"].default_value = 0.85
glare.inputs["Strength"].default_value = 0.65
glare.inputs["Size"].default_value = 7
cbal = comp.nodes.new("CompositorNodeColorBalance")
cbal.inputs["Factor"].default_value = 0.45
cbal.inputs[4].default_value = (0.94, 0.97, 1.03, 1.0)   # Lift (cool shadows)
cbal.inputs[6].default_value = (1.00, 1.00, 1.00, 1.0)   # Gamma
cbal.inputs[8].default_value = (1.06, 1.02, 0.94, 1.0)   # Gain (warm golden highlights)
c_out = comp.nodes.new("NodeGroupOutput")
comp.links.new(rl.outputs["Image"], glare.inputs["Image"])
comp.links.new(glare.outputs["Image"], cbal.inputs["Image"])
comp.links.new(cbal.outputs["Image"], c_out.inputs["Image"])

# Sky & Lighting (Bright Indonesian morning/afternoon daylight)
world = bpy.data.worlds.new("SkyWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
out_w = wn.new("ShaderNodeOutputWorld")
bg = wn.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.48
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "PREETHAM"
sky.sun_elevation = math.radians(40)
sky.sun_rotation = math.radians(42)
wl.new(sky.outputs["Color"], bg.inputs["Color"])
wl.new(bg.outputs["Background"], out_w.inputs["Surface"])

sun_data = bpy.data.lights.new("Sun", type="SUN")
sun_data.energy = 3.8
sun_data.angle = math.radians(2.0)
sun_obj = bpy.data.objects.new("Sun", sun_data)
sun_obj.rotation_euler = (math.radians(48), math.radians(16), math.radians(42))
scene.collection.objects.link(sun_obj)

fill_data = bpy.data.lights.new("SkyFill", type="AREA")
fill_data.energy = 150
fill_data.size = 10.0
fill_data.color = (0.78, 0.90, 1.0)
fill_obj = bpy.data.objects.new("SkyFill", fill_data)
fill_obj.location = (-3.5, -5.0, 5.5)
fill_obj.rotation_euler = (math.radians(40), math.radians(-18), 0)
scene.collection.objects.link(fill_obj)

# Warm interior warung bulb (bright emissive for Bloom!)
bulb_data = bpy.data.lights.new("WarungBulb", type="POINT")
bulb_data.energy = 160
bulb_data.color = (1.0, 0.84, 0.56)
bulb_obj = bpy.data.objects.new("WarungBulb", bulb_data)
bulb_obj.location = (0.0, 0.1, 2.15)
scene.collection.objects.link(bulb_obj)

# Volumetric Light Domain Box (subtle golden sunbeams & mist)
vol_mat = bpy.data.materials.new("VolumetricMist")
vol_mat.use_nodes = True
vnt = vol_mat.node_tree
vnt.nodes.clear()
v_out = vnt.nodes.new("ShaderNodeOutputMaterial")
v_scat = vnt.nodes.new("ShaderNodeVolumeScatter")
v_scat.inputs["Color"].default_value = (0.95, 0.92, 0.84, 1.0)
v_scat.inputs["Density"].default_value = 0.012
v_scat.inputs["Anisotropy"].default_value = 0.55
vnt.links.new(v_scat.outputs["Volume"], v_out.inputs["Volume"])
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.0, -1.5, 2.6))
vol_box = bpy.context.active_object
vol_box.name = "VolumetricBox"
vol_box.scale = (14.0, 12.0, 6.0)
vol_box.data.materials.append(vol_mat)

def make_mat(name, color, rough=0.6, metal=0.0, alpha=1.0, noise_scale=0.0, color2=None, bump=0.0, emis=None, wave_grain=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Alpha"].default_value = alpha
    if emis is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emis
        bsdf.inputs["Emission Strength"].default_value = 14.0
    if noise_scale > 0 and color2 is not None:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexWave" if wave_grain else "ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale
        if not wave_grain:
            ns.inputs["Detail"].default_value = 5.0
        else:
            ns.inputs["Distortion"].default_value = 4.5
        rmp = nt.nodes.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].position = 0.35
        rmp.color_ramp.elements[0].color = color
        rmp.color_ramp.elements[1].position = 0.68
        rmp.color_ramp.elements[1].color = color2
        # PBR Roughness Map variation
        r_rmp = nt.nodes.new("ShaderNodeValToRGB")
        r_rmp.color_ramp.elements[0].color = (max(0.05, rough - 0.18),)*3 + (1.0,)
        r_rmp.color_ramp.elements[1].color = (min(0.98, rough + 0.15),)*3 + (1.0,)
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
        nt.links.new(ns.outputs["Fac"], r_rmp.inputs["Fac"])
        nt.links.new(rmp.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(r_rmp.outputs["Color"], bsdf.inputs["Roughness"])
        if bump > 0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = color
    return mat

mat_grass = make_mat("Grass", (0.08, 0.30, 0.06, 1.0), rough=0.86, noise_scale=2.8, color2=(0.18, 0.45, 0.11, 1.0), bump=0.08)
mat_road = make_mat("Road", (0.14, 0.14, 0.15, 1.0), rough=0.58, noise_scale=4.0, color2=(0.22, 0.22, 0.23, 1.0), bump=0.06)
mat_puddle = make_mat("WetPuddle", (0.08, 0.09, 0.10, 1.0), rough=0.03, metal=0.15)
mat_dirt = make_mat("Dirt", (0.24, 0.16, 0.09, 1.0), rough=0.90, noise_scale=5.0, color2=(0.34, 0.24, 0.14, 1.0), bump=0.12)
mat_concrete = make_mat("Concrete", (0.45, 0.46, 0.45, 1.0), rough=0.82, noise_scale=6.0, color2=(0.36, 0.37, 0.36, 1.0), bump=0.08)
mat_wood = make_mat("Wood", (0.28, 0.16, 0.08, 1.0), rough=0.64, noise_scale=6.0, color2=(0.18, 0.10, 0.05, 1.0), bump=0.12, wave_grain=True)
mat_wood_lt = make_mat("WoodLight", (0.44, 0.28, 0.15, 1.0), rough=0.62, noise_scale=6.0, color2=(0.32, 0.19, 0.09, 1.0), bump=0.10, wave_grain=True)
mat_zinc = make_mat("Zinc", (0.48, 0.52, 0.55, 1.0), rough=0.38, metal=0.75)
mat_glass = make_mat("Glass", (0.88, 0.96, 1.0, 1.0), rough=0.05, alpha=0.20)
if hasattr(mat_glass, "surface_render_method"):
    mat_glass.surface_render_method = "BLENDED"
mat_kerupuk = make_mat("Kerupuk", (0.88, 0.78, 0.52, 1.0), rough=0.85)
mat_red = make_mat("Red", (0.78, 0.12, 0.10, 1.0), rough=0.35)
mat_blue = make_mat("Blue", (0.10, 0.38, 0.78, 1.0), rough=0.35)
mat_green = make_mat("Green", (0.16, 0.56, 0.22, 1.0), rough=0.38)
mat_yellow = make_mat("Yellow", (0.88, 0.68, 0.12, 1.0), rough=0.38)
mat_lpg = make_mat("LPG", (0.24, 0.58, 0.24, 1.0), rough=0.32, metal=0.2)
mat_fridge = make_mat("Fridge", (0.86, 0.88, 0.90, 1.0), rough=0.28)
mat_bark = make_mat("Bark", (0.22, 0.14, 0.08, 1.0), rough=0.92, noise_scale=6.0, color2=(0.15, 0.09, 0.05, 1.0), bump=0.18)
mat_leaf = make_mat("Leaf", (0.10, 0.36, 0.08, 1.0), rough=0.78, noise_scale=3.5, color2=(0.20, 0.48, 0.12, 1.0))
mat_skin = make_mat("Skin", (0.78, 0.58, 0.44, 1.0), rough=0.52)
mat_shirt = make_mat("Shirt", (0.18, 0.48, 0.65, 1.0), rough=0.65)
mat_pants = make_mat("Pants", (0.18, 0.20, 0.26, 1.0), rough=0.78)
mat_hair = make_mat("Hair", (0.06, 0.05, 0.05, 1.0), rough=0.72)
mat_white = make_mat("White", (0.95, 0.95, 0.95, 1.0), rough=0.25)
mat_black = make_mat("Black", (0.04, 0.04, 0.05, 1.0), rough=0.20)
mat_bulb = make_mat("Bulb", (1.0, 0.92, 0.72, 1.0), rough=0.1, emis=(1.0, 0.88, 0.6, 1.0))

def box(loc, sc, mat, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = sc
    o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def cyl(r, d, loc, mat, rot=(0, 0, 0), segs=16, parent=None, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.data.materials.append(mat)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

# 1. ENVIRONMENT: GROUND, VILLAGE ROAD + PLANAR REFLECTION PUDDLE + PROCEDURAL INSTANCING
box((0, 1.5, -0.05), (26, 20, 0.1), mat_grass)
box((0, -3.2, 0.01), (26, 3.2, 0.03), mat_road)
box((0, -1.45, 0.015), (26, 0.55, 0.04), mat_dirt)
box((0, -1.68, 0.05), (26, 0.14, 0.10), mat_concrete)

# Planar Reflection wet puddle in front of warung + Reflection Plane Probe
cyl(1.45, 0.012, (0.2, -2.65, 0.024), mat_puddle, segs=28)
bpy.ops.object.lightprobe_add(type="PLANE", location=(0.2, -2.65, 0.032))
rprobe = bpy.context.active_object
rprobe.scale = (3.8, 2.2, 1.0)

# Procedural Instancing (shared mesh data-blocks for 140 grass blades + 40 stones!)
bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.045, radius2=0.005, depth=0.22, location=(0, 0, -5))
grass_proto = bpy.context.active_object
grass_proto.data.materials.append(mat_leaf)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.12, location=(0, 0, -5))
stone_proto = bpy.context.active_object
stone_proto.data.materials.append(mat_concrete)

rng = random.Random(2026)
for i in range(140):
    gx = rng.uniform(-7.5, 7.5)
    gy = rng.uniform(-1.3, 4.5)
    if -1.9 < gx < 1.9 and -1.1 < gy < 1.5:
        continue
    inst = bpy.data.objects.new(f"GrassInst_{i}", grass_proto.data)
    inst.location = (gx, gy, 0.08)
    inst.rotation_euler = (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0, 6.28))
    sc = rng.uniform(0.7, 1.4)
    inst.scale = (sc, sc, sc)
    scene.collection.objects.link(inst)
    if i % 4 == 0:
        s_inst = bpy.data.objects.new(f"StoneInst_{i}", stone_proto.data)
        s_inst.location = (gx + 0.14, gy, 0.04)
        s_inst.scale = (1.3, 1.0, 0.55)
        scene.collection.objects.link(s_inst)

# Two detailed shade trees flanking the warung
def add_shade_tree(tx, ty):
    cyl(0.20, 2.6, (tx, ty, 1.3), mat_bark, segs=12)
    cyl(0.11, 1.5, (tx + 0.35, ty - 0.2, 2.7), mat_bark, rot=(0.3, 0.5, 0), segs=10)
    cyl(0.10, 1.4, (tx - 0.35, ty + 0.2, 2.6), mat_bark, rot=(-0.2, -0.5, 0), segs=10)
    for cx, cy, cz, cr in [(0, 0, 3.4, 1.25), (0.8, -0.3, 3.1, 0.95), (-0.75, 0.3, 3.0, 0.90), (0.1, 0.7, 3.2, 0.85)]:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=cr, location=(tx + cx, ty + cy, cz))
        lf = bpy.context.active_object
        lf.scale = (1.15, 1.15, 0.72)
        lf.data.materials.append(mat_leaf)
        for p in lf.data.polygons: p.use_smooth = True

add_shade_tree(-2.9, 1.2)
add_shade_tree(3.2, 2.0)

# Wooden utility pole + hanging wire + bamboo neighbor fence
cyl(0.09, 5.2, (-4.2, -1.55, 2.6), mat_wood, segs=10)
box((-4.2, -1.55, 4.9), (0.8, 0.08, 0.08), mat_wood)
for fx in [-4.5, -3.5, -2.5, 2.5, 3.5, 4.5]:
    cyl(0.04, 1.0, (fx, 1.8, 0.5), mat_wood_lt, segs=8)
box((-3.5, 1.8, 0.75), (2.4, 0.04, 0.06), mat_wood_lt)
box((3.5, 1.8, 0.75), (2.4, 0.04, 0.06), mat_wood_lt)

# 2. WARUNG BUILDING (Wood planks, corrugated zinc roof, awning, bench, counter)
warung = bpy.data.objects.new("Warung", None)
scene.collection.objects.link(warung)

# Concrete plinth + wooden floor
box((0, 0.1, 0.06), (3.1, 2.3, 0.12), mat_concrete, parent=warung)
# Corner posts
for px in [-1.42, 1.42]:
    for py in [-0.95, 1.15]:
        box((px, py, 1.28), (0.10, 0.10, 2.32), mat_wood, parent=warung)

# Horizontal wood planks for left, right, back, and lower front counter wall
for i in range(11):
    pz = 0.22 + i * 0.19
    box((-1.42, 0.10, pz), (0.04, 2.1, 0.175), mat_wood_lt if i % 2 == 0 else mat_wood, parent=warung)
    box((1.42, 0.10, pz), (0.04, 2.1, 0.175), mat_wood_lt if i % 2 == 0 else mat_wood, parent=warung)
    box((0, 1.15, pz), (2.85, 0.04, 0.175), mat_wood_lt if i % 2 == 0 else mat_wood, parent=warung)
for i in range(5):
    pz = 0.22 + i * 0.19
    box((0, -0.95, pz), (2.85, 0.04, 0.175), mat_wood_lt if i % 2 == 0 else mat_wood, parent=warung)

# Countertop + Glass Etalase display case on left side of counter
box((0, -0.95, 1.06), (2.95, 0.48, 0.06), mat_wood, parent=warung)
box((-0.72, -0.96, 1.32), (1.15, 0.36, 0.46), mat_glass, parent=warung)
# Etalase frame bars
for fx in [-1.28, -0.16]:
    box((fx, -0.96, 1.32), (0.03, 0.36, 0.46), mat_zinc, parent=warung)
box((-0.72, -0.96, 1.55), (1.16, 0.38, 0.03), mat_zinc, parent=warung)

# Propped-open upper window awning + support sticks
box((0, -1.28, 2.18), (2.88, 0.85, 0.04), mat_wood_lt, rot=(math.radians(24), 0, 0), parent=warung)
cyl(0.02, 0.72, (-1.30, -1.32, 1.72), mat_wood, rot=(math.radians(-42), 0, 0), parent=warung)
cyl(0.02, 0.72, (1.30, -1.32, 1.72), mat_wood, rot=(math.radians(-42), 0, 0), parent=warung)

# Corrugated Zinc Roof (pitched toward front)
box((0, 0.05, 2.52), (3.45, 2.75, 0.04), mat_zinc, rot=(math.radians(-11), 0, 0), parent=warung)
for ri in range(-12, 13):
    cyl(0.032, 2.76, (ri * 0.135, 0.05, 2.55), mat_zinc, rot=(math.radians(79), 0, 0), segs=8, parent=warung)

# Signboard "WARUNG" on roof edge
box((0, -1.32, 2.42), (1.15, 0.05, 0.30), mat_yellow, parent=warung)
bpy.ops.object.text_add(location=(-0.44, -1.355, 2.34), rotation=(math.radians(90), 0, 0))
txt_obj = bpy.context.active_object
txt_obj.data.body = "WARUNG"
txt_obj.data.size = 0.22
txt_obj.data.extrude = 0.015
txt_obj.data.materials.append(mat_red)
txt_obj.parent = warung

# Wooden bench (dingklik) in front of warung
box((0.25, -1.48, 0.42), (1.65, 0.34, 0.05), mat_wood_lt, parent=warung)
for bx in [-0.45, 0.95]:
    box((bx, -1.48, 0.21), (0.08, 0.28, 0.42), mat_wood, parent=warung)

# Hanging Bulb inside warung
cyl(0.01, 0.35, (0, 0.1, 2.35), mat_black, parent=warung)
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.06, location=(0, 0.1, 2.15))
b_mesh = bpy.context.active_object
b_mesh.data.materials.append(mat_bulb)
b_mesh.parent = warung

# 3. DETAILED MERCHANDISE (Kerupuk Jars, Bottles, Sachets, Gallon, LPG, Fridge, Scale)
# Two transparent Kerupuk Jars on counter right
for jx, lid_mat in [(0.35, mat_red), (0.72, mat_blue)]:
    cyl(0.13, 0.34, (jx, -0.95, 1.26), mat_glass, parent=warung)
    cyl(0.135, 0.04, (jx, -0.95, 1.44), lid_mat, parent=warung)
    for ki in range(4):
        cyl(0.095, 0.03, (jx, -0.95, 1.13 + ki * 0.055), mat_kerupuk, rot=(0.15 * ki, 0.1, 0), parent=warung)

# Bottles inside Etalase & on back shelf
bottle_mats = [mat_red, mat_green, mat_yellow, mat_blue]
for bi in range(6):
    bx = -1.16 + bi * 0.17
    bm = bottle_mats[bi % 4]
    cyl(0.042, 0.16, (bx, -0.96, 1.17), bm, parent=warung)
    cyl(0.018, 0.07, (bx, -0.96, 1.28), bm, parent=warung)
    cyl(0.020, 0.02, (bx, -0.96, 1.32), mat_white, parent=warung)

# Back shelf rack with instant noodle boxes & jars
box((0, 0.96, 1.35), (2.4, 0.30, 0.04), mat_wood, parent=warung)
box((0, 0.96, 1.75), (2.4, 0.30, 0.04), mat_wood, parent=warung)
for mi, mm in enumerate([mat_red, mat_yellow, mat_green, mat_red]):
    box((-0.9 + mi * 0.44, 0.94, 1.50), (0.34, 0.24, 0.24), mm, parent=warung)
for bi in range(8):
    bx = -1.0 + bi * 0.22
    cyl(0.05, 0.22, (bx, 0.94, 1.88), bottle_mats[bi % 4], parent=warung)

# Hanging Sachet Strips (Rentengan) along top of open window
sachet_mats = [mat_red, mat_yellow, mat_green, mat_blue, mat_red]
for si in range(5):
    sx = -1.05 + si * 0.52
    sm = sachet_mats[si]
    for row in range(4):
        box((sx, -1.00, 1.98 - row * 0.11), (0.09, 0.015, 0.095), sm, parent=warung)

# Glass-door Beverage Fridge on right interior
box((1.05, 0.68, 0.92), (0.58, 0.52, 1.56), mat_fridge, parent=warung)
box((1.05, 0.41, 0.96), (0.48, 0.03, 1.24), mat_glass, parent=warung)

# Blue Water Gallon & Green 3kg LPG Gas Cylinder outside right corner
cyl(0.15, 0.38, (1.78, -0.78, 0.31), mat_blue, parent=warung)
cyl(0.045, 0.10, (1.78, -0.78, 0.54), mat_blue, parent=warung)
cyl(0.14, 0.26, (1.78, -0.35, 0.25), mat_lpg, parent=warung)
bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.015, location=(1.78, -0.35, 0.40))
lpg_ring = bpy.context.active_object
lpg_ring.data.materials.append(mat_lpg)
lpg_ring.parent = warung

# 4. DETAILED HOWCOME-STYLE SHOPKEEPER CHARACTER (Centered in open gap, warm smile!)
hero = bpy.data.objects.new("Shopkeeper", None)
hero.location = (0.04, -0.35, 0.12)
scene.collection.objects.link(hero)

# Legs + sandals
for lx in [-0.10, 0.10]:
    cyl(0.068, 0.44, (lx, 0, 0.62), mat_pants, parent=hero)
    cyl(0.056, 0.40, (lx, 0, 0.22), mat_pants, parent=hero)
    box((lx, -0.04, 0.03), (0.09, 0.20, 0.04), mat_blue, parent=hero)

# Torso + collar
cyl(0.18, 0.54, (0, 0, 1.08), mat_shirt, parent=hero)
cyl(0.06, 0.12, (0, 0, 1.38), mat_skin, parent=hero)

# Head + Face (facing -Y toward camera/road!)
head = bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.16, location=(0, 0, 1.54))
head_obj = bpy.context.active_object
head_obj.data.materials.append(mat_skin)
for p in head_obj.data.polygons: p.use_smooth = True
head_obj.parent = hero

# Hair cap
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.166, location=(0, 0.02, 1.58))
hair_obj = bpy.context.active_object
hair_obj.scale = (1.0, 1.0, 0.85)
hair_obj.data.materials.append(mat_hair)
hair_obj.parent = hero

# Expressive Eyes, Pupils, Friendly Eyebrows, Nose, Warm Smile
for ex, sgn in [(-0.055, -1), (0.055, 1)]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.026, location=(ex, -0.145, 1.55))
    ew = bpy.context.active_object; ew.scale = (1.0, 0.4, 1.2); ew.data.materials.append(mat_white); ew.parent = hero
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.013, location=(ex, -0.156, 1.55))
    ep = bpy.context.active_object; ep.scale = (1.0, 0.4, 1.1); ep.data.materials.append(mat_black); ep.parent = hero
    box((ex, -0.152, 1.598), (0.046, 0.014, 0.010), mat_hair, rot=(0, sgn * 0.10, 0), parent=hero)

# Nose + Friendly Smile
bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.022, location=(0, -0.162, 1.52))
ns_obj = bpy.context.active_object; ns_obj.data.materials.append(mat_skin); ns_obj.parent = hero
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.032, depth=0.016, location=(0, -0.152, 1.48), rotation=(math.radians(90), 0, 0))
sm_obj = bpy.context.active_object; sm_obj.scale = (1.2, 0.55, 1.0); sm_obj.data.materials.append(mat_red); sm_obj.parent = hero

# Left arm resting, Right arm articulated for friendly wave!
cyl(0.05, 0.28, (-0.23, 0, 1.16), mat_shirt, rot=(0, math.radians(-14), 0), parent=hero)
cyl(0.042, 0.26, (-0.27, -0.05, 0.92), mat_skin, rot=(math.radians(25), 0, 0), parent=hero)

uarm_r = bpy.data.objects.new("ArmR", None)
uarm_r.location = (0.21, 0, 1.28)
uarm_r.parent = hero
scene.collection.objects.link(uarm_r)
cyl(0.05, 0.28, (0.05, 0, -0.12), mat_shirt, rot=(0, math.radians(25), 0), parent=uarm_r)
cyl(0.042, 0.26, (0.12, -0.04, -0.34), mat_skin, rot=(math.radians(25), 0, 0), parent=uarm_r)
bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.05, location=(0.12, -0.10, -0.48))
hand_r = bpy.context.active_object; hand_r.data.materials.append(mat_skin); hand_r.parent = uarm_r

# Wave animation on Shopkeeper's right arm (upward friendly wave at t=10.5..16.5s)
for fr in range(1, TOTAL_FRAMES + 1):
    t = (fr - 1) / FPS
    if t < 10.5:
        uarm_r.rotation_euler = (0, 0, 0)
    else:
        wave = math.sin((t - 10.5) * 7.0) * 0.28
        uarm_r.rotation_euler = (math.radians(-20), math.radians(135) + wave, 0)
    if fr % 2 == 1:
        uarm_r.keyframe_insert(data_path="rotation_euler", frame=fr)

# 5. CAMERA (15s Showcase: Wide street+trees -> Counter+Merchandise -> Shopkeeper wave)
cam_data = bpy.data.cameras.new("MainCam")
cam_data.lens = 35
cam_obj = bpy.data.objects.new("MainCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

tgt = bpy.data.objects.new("CamTarget", None)
scene.collection.objects.link(tgt)
tr = cam_obj.constraints.new(type="TRACK_TO")
tr.target = tgt
tr.track_axis = "TRACK_NEGATIVE_Z"
tr.up_axis = "UP_Y"

# Smooth 3-shot arc across 15s (360 frames)
KEYS = [
    (0.0, (-3.4, -6.2, 2.2), (0.0, 0.0, 1.2)),      # Wide establishing: street, shade trees, warung
    (5.5, (2.2, -4.6, 1.55), (0.35, -0.4, 1.15)),   # Orbit right: gallon, LPG, kerupuk jars, bottles
    (11.0, (0.35, -2.8, 1.55), (0.04, -0.5, 1.38)), # Push-in to counter & shopkeeper
    (16.5, (0.0, -2.4, 1.65), (0.04, -0.35, 1.50))  # Close-up shopkeeper smiling & waving
]
for kt, pos, look in KEYS:
    fr = f_at(kt)
    cam_obj.location = pos
    tgt.location = look
    cam_obj.keyframe_insert(data_path="location", frame=fr)
    tgt.keyframe_insert(data_path="location", frame=fr)

blend_path = os.path.join(PROJ, "warung.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print(f"SAVED {blend_path} TOTAL_FRAMES={TOTAL_FRAMES}")
