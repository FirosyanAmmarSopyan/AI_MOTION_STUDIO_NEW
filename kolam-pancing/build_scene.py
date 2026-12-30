import bpy
import bmesh
import json
import math
import os
import random
from mathutils import Vector

PROJ = os.path.dirname(os.path.abspath(__file__))
DUR_PATH = os.path.join(PROJ, "out", "voice", "dur.json")

# Load voice durations or fallback
durs = {"v01": 5.5, "v02": 5.5, "v03": 5.0, "v04": 6.0, "v05": 6.0, "v06": 6.0, "v07": 4.5}
if os.path.exists(DUR_PATH):
    with open(DUR_PATH, "r", encoding="utf-8") as f:
        durs.update(json.load(f))

# Build exact VO schedule
FPS = 24
VO = []
t_cur = 1.2
for vid in ["v01", "v02", "v03", "v04", "v05", "v06", "v07"]:
    d = float(durs[vid])
    VO.append((vid, t_cur, t_cur + d))
    t_cur += d + 0.85

TOTAL_DUR = t_cur + 2.5
TOTAL_FRAMES = int(math.ceil(TOTAL_DUR * FPS))

def f_at(t):
    return int(round(t * FPS)) + 1

# Clear scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 75
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = TOTAL_FRAMES

# EEVEE quality settings (rich HOWCOME contrast, fast 8-sample render)
scene.eevee.taa_render_samples = 8
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass

# World Sky (Bright tropical daylight, balanced strength so shadows stay rich)
world = bpy.data.worlds.new("SkyWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
out_w = wn.new("ShaderNodeOutputWorld")
bg = wn.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.45
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "PREETHAM"
sky.sun_elevation = math.radians(42)
sky.sun_rotation = math.radians(35)
wl.new(sky.outputs["Color"], bg.inputs["Color"])
wl.new(bg.outputs["Background"], out_w.inputs["Surface"])

# Sun Light + Fill Light
sun_data = bpy.data.lights.new("Sun", type="SUN")
sun_data.energy = 3.8
sun_data.angle = math.radians(2.0)
sun_obj = bpy.data.objects.new("Sun", sun_data)
sun_obj.rotation_euler = (math.radians(46), math.radians(15), math.radians(38))
scene.collection.objects.link(sun_obj)

fill_data = bpy.data.lights.new("SkyFill", type="AREA")
fill_data.energy = 140
fill_data.size = 12.0
fill_data.color = (0.78, 0.90, 1.0)
fill_obj = bpy.data.objects.new("SkyFill", fill_data)
fill_obj.location = (-4.0, -5.0, 7.0)
fill_obj.rotation_euler = (math.radians(35), math.radians(-20), 0)
scene.collection.objects.link(fill_obj)

# Helper: Create procedural Principled BSDF material with ColorRamp + Bump
def make_mat(name, color, rough=0.6, metal=0.0, trans=0.0, noise_scale=0.0, color2=None, bump=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = trans
    if noise_scale > 0 and color2 is not None:
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 5.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.35
        ramp.color_ramp.elements[0].color = color
        ramp.color_ramp.elements[1].position = 0.68
        ramp.color_ramp.elements[1].color = color2
        nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        if bump > 0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump
            nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = color
    return mat

mat_grass = make_mat("Grass", (0.08, 0.28, 0.06, 1.0), rough=0.88, noise_scale=2.5, color2=(0.18, 0.44, 0.11, 1.0), bump=0.08)
mat_soil = make_mat("Soil", (0.14, 0.08, 0.04, 1.0), rough=0.92, noise_scale=5.0, color2=(0.24, 0.14, 0.07, 1.0), bump=0.14)
mat_liner = make_mat("Liner", (0.03, 0.20, 0.32, 1.0), rough=0.35)
mat_concrete = make_mat("Concrete", (0.44, 0.46, 0.45, 1.0), rough=0.82, noise_scale=6.0, color2=(0.34, 0.36, 0.35, 1.0), bump=0.08)
mat_stone = make_mat("Stone", (0.28, 0.30, 0.27, 1.0), rough=0.76, noise_scale=4.5, color2=(0.18, 0.20, 0.18, 1.0), bump=0.15)
mat_wood = make_mat("Wood", (0.26, 0.14, 0.06, 1.0), rough=0.70, noise_scale=8.0, color2=(0.18, 0.09, 0.04, 1.0), bump=0.10)
mat_bamboo = make_mat("Bamboo", (0.55, 0.44, 0.20, 1.0), rough=0.52)
mat_thatch = make_mat("Thatch", (0.42, 0.31, 0.14, 1.0), rough=0.92)
mat_pvc = make_mat("PVC", (0.72, 0.75, 0.78, 1.0), rough=0.35)
mat_pump = make_mat("PumpBlue", (0.08, 0.35, 0.72, 1.0), rough=0.35, metal=0.4)
mat_glass = make_mat("Glass", (0.85, 0.95, 1.0, 1.0), rough=0.08, trans=0.85)
mat_zeolite = make_mat("Zeolite", (0.58, 0.65, 0.56, 1.0), rough=0.85)
mat_charcoal = make_mat("Charcoal", (0.08, 0.09, 0.10, 1.0), rough=0.9)
mat_bioball = make_mat("BioBall", (0.12, 0.42, 0.75, 1.0), rough=0.4)
mat_fish = make_mat("Fish", (0.95, 0.32, 0.06, 1.0), rough=0.25)
mat_bubble = make_mat("Bubble", (0.88, 0.96, 1.0, 1.0), rough=0.1, trans=0.7)
mat_skin = make_mat("Skin", (0.78, 0.58, 0.44, 1.0), rough=0.55)
mat_shirt = make_mat("Shirt", (0.45, 0.72, 0.92, 1.0), rough=0.65)
mat_shorts = make_mat("Shorts", (0.62, 0.50, 0.34, 1.0), rough=0.75)
mat_hat = make_mat("Hat", (0.78, 0.68, 0.46, 1.0), rough=0.8)
mat_dark = make_mat("Dark", (0.08, 0.08, 0.09, 1.0), rough=0.4)

# Animated Water Material (transitions clear -> murky -> crystal clear!)
mat_water = bpy.data.materials.new("PondWater")
mat_water.use_nodes = True
wnt = mat_water.node_tree
wbsdf = wnt.nodes.get("Principled BSDF")
wbsdf.inputs["Base Color"].default_value = (0.06, 0.58, 0.74, 1.0)
wbsdf.inputs["Roughness"].default_value = 0.08
if "Transmission Weight" in wbsdf.inputs:
    wbsdf.inputs["Transmission Weight"].default_value = 0.68
w_bump = wnt.nodes.new("ShaderNodeBump")
w_bump.inputs["Strength"].default_value = 0.08
w_noise = wnt.nodes.new("ShaderNodeTexNoise")
w_noise.inputs["Scale"].default_value = 6.0
w_noise.inputs["Detail"].default_value = 3.0
wnt.links.new(w_noise.outputs["Fac"], w_bump.inputs["Height"])
wnt.links.new(w_bump.outputs["Normal"], wbsdf.inputs["Normal"])

# 1. TERRAIN WITH EXCAVATED POND PIT
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=48, y_segments=48, size=14.0)
for v in bm.verts:
    x, y = v.co.x, v.co.y
    # Pond pit: x in [-2.0, 2.0], y in [-1.4, 1.4]
    dx = max(0.0, abs(x) - 1.65)
    dy = max(0.0, abs(y) - 1.05)
    dist = math.sqrt(dx * dx + dy * dy)
    if dist < 0.45:
        t_pit = 1.0 - (dist / 0.45)
        v.co.z = -0.88 * (t_pit * t_pit * (3 - 2 * t_pit))
    elif y > 3.5:
        # Rolling hills in background
        v.co.z = 0.35 * math.sin(x * 0.4) + 0.18 * (y - 3.5)
    else:
        v.co.z = 0.04 * math.sin(x * 0.9) * math.cos(y * 0.9)

mesh_terrain = bpy.data.meshes.new("TerrainMesh")
bm.to_mesh(mesh_terrain)
bm.free()
for p in mesh_terrain.polygons:
    p.use_smooth = True
obj_terrain = bpy.data.objects.new("Terrain", mesh_terrain)
obj_terrain.data.materials.append(mat_grass)
# Assign soil material to pit faces
obj_terrain.data.materials.append(mat_soil)
for p in obj_terrain.data.polygons:
    c = p.center
    if abs(c.x) < 2.05 and abs(c.y) < 1.45 and c.z < -0.05:
        p.material_index = 1
scene.collection.objects.link(obj_terrain)

# 2. BACKGROUND TREES & FENCE
rng = random.Random(101)
def add_palm(x, y, z, h=3.8):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.12, depth=h, location=(x, y, z + h * 0.5))
    trunk = bpy.context.active_object
    trunk.data.materials.append(mat_wood)
    for p in trunk.data.polygons: p.use_smooth = True
    for i in range(6):
        ang = i * (2 * math.pi / 6)
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.38, radius2=0.02, depth=1.6, location=(x + math.cos(ang)*0.65, y + math.sin(ang)*0.65, z + h - 0.1))
        leaf = bpy.context.active_object
        leaf.rotation_euler = (math.radians(65) * math.sin(ang), -math.radians(65) * math.cos(ang), ang)
        leaf.scale = (0.45, 1.0, 1.0)
        leaf.data.materials.append(mat_grass)

for px, py in [(-4.8, 4.5), (-2.2, 6.2), (3.4, 5.4), (5.5, 4.0)]:
    add_palm(px, py, 0.2, h=rng.uniform(3.4, 4.6))

# Wooden backyard fence
for fx in range(-6, 7, 2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(fx, 3.6, 0.45))
    post = bpy.context.active_object
    post.scale = (0.08, 0.08, 0.9)
    post.data.materials.append(mat_wood)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 3.6, 0.65))
rail = bpy.context.active_object
rail.scale = (12.5, 0.05, 0.08)
rail.data.materials.append(mat_wood)

# 3. WATERPROOF LINER & CONCRETE RIM (Pop in at v02)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.42))
liner = bpy.context.active_object
liner.name = "PondLiner"
liner.scale = (3.7, 2.5, 0.84)
bpy.ops.object.modifier_add(type="SOLIDIFY")
liner.modifiers["Solidify"].thickness = 0.04
liner.data.materials.append(mat_liner)
# Cut open top
bpy.ops.object.mode_set(mode="EDIT")
bm_l = bmesh.from_edit_mesh(liner.data)
for f in bm_l.faces:
    if f.normal.z > 0.8:
        bmesh.ops.delete(bm_l, geom=[f], context="FACES")
bmesh.update_edit_mesh(liner.data)
bpy.ops.object.mode_set(mode="OBJECT")

# Concrete rim around pond
rim_parts = []
for rx, ry, sx, sy in [(0, 1.32, 4.0, 0.24), (0, -1.32, 4.0, 0.24), (1.92, 0, 0.24, 2.4), (-1.92, 0, 0.24, 2.4)]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(rx, ry, 0.06))
    r = bpy.context.active_object
    r.scale = (sx, sy, 0.16)
    r.data.materials.append(mat_concrete)
    rim_parts.append(r)

# 4. POND WATER MESH (transparent enough to see fish swimming!)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.5))
water = bpy.context.active_object
water.name = "PondWaterObj"
water.scale = (3.44, 2.24, 0.78)
wbsdf.inputs["Alpha"].default_value = 0.76
water.data.materials.append(mat_water)

# 5. MULTI-CHAMBER FILTER BOX + PUMP + PVC PIPES (Open-front cutaway at -Y!)
filter_grp = bpy.data.objects.new("FilterGroup", None)
filter_grp.location = (2.65, 0.4, 0.0)
scene.collection.objects.link(filter_grp)

def add_to_grp(obj, grp):
    obj.parent = grp
    return obj

# U-shaped cutaway filter box (back, bottom, left, right — front open with glass!)
for loc, sc in [
    ((0, 0.24, 0.35), (1.18, 0.08, 0.70)),
    ((0, 0.05, 0.04), (1.18, 0.46, 0.08)),
    ((-0.55, 0.05, 0.35), (0.08, 0.46, 0.70)),
    ((0.55, 0.05, 0.35), (0.08, 0.46, 0.70)),
]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    fb = add_to_grp(bpy.context.active_object, filter_grp)
    fb.scale = sc
    fb.data.materials.append(mat_concrete)

# 3 filter media layers clearly visible inside cutaway
for mx, mmat in [(-0.33, mat_zeolite), (0.0, mat_charcoal), (0.33, mat_bioball)]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(mx, 0.03, 0.30))
    m = add_to_grp(bpy.context.active_object, filter_grp)
    m.scale = (0.28, 0.26, 0.48)
    m.data.materials.append(mmat)

# Blue circulation pump + PVC pipe
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.14, depth=0.32, location=(-0.75, -0.1, 0.16))
pump = add_to_grp(bpy.context.active_object, filter_grp)
pump.rotation_euler = (0, math.radians(90), 0)
pump.data.materials.append(mat_pump)

bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.045, depth=1.1, location=(-0.55, -0.1, 0.55))
pipe_in = add_to_grp(bpy.context.active_object, filter_grp)
pipe_in.rotation_euler = (0, math.radians(90), 0)
pipe_in.data.materials.append(mat_pvc)

# 6. AERATOR STONE, BUBBLES & OVERFLOW PIPE (Pop in at v05)
bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.14, depth=0.08, location=(-0.9, -0.4, -0.80))
aerator = bpy.context.active_object
aerator.data.materials.append(mat_stone)

bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.045, depth=0.8, location=(-1.75, 0.9, -0.06))
overflow = bpy.context.active_object
overflow.rotation_euler = (0, math.radians(90), 0)
overflow.data.materials.append(mat_pvc)

bubbles = []
for i in range(14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.035, location=(-0.9 + rng.uniform(-0.12, 0.12), -0.4 + rng.uniform(-0.12, 0.12), -0.75))
    b = bpy.context.active_object
    b.data.materials.append(mat_bubble)
    bubbles.append((b, i * 0.12))

# 7. NATURAL RIVER STONES AROUND RIM + BAMBOO GAZEBO (SAUNG) + FISH + HERO (v06)
stones_grp = bpy.data.objects.new("StonesGroup", None)
scene.collection.objects.link(stones_grp)
for i in range(28):
    ang = i * (2 * math.pi / 28)
    sx = 2.02 * math.cos(ang) + rng.uniform(-0.08, 0.08)
    sy = 1.38 * math.sin(ang) + rng.uniform(-0.08, 0.08)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(0.16, 0.26), location=(sx, sy, 0.12))
    st = add_to_grp(bpy.context.active_object, stones_grp)
    st.scale = (1.3, 1.0, 0.58)
    st.rotation_euler = (0, 0, rng.uniform(0, 3.14))
    st.data.materials.append(mat_stone)
    for p in st.data.polygons: p.use_smooth = True

saung_grp = bpy.data.objects.new("SaungGroup", None)
saung_grp.location = (-2.95, 0.1, 0.0)
scene.collection.objects.link(saung_grp)

# Saung deck + 4 bamboo posts + thatched roof
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.28))
deck = add_to_grp(bpy.context.active_object, saung_grp)
deck.scale = (1.5, 1.7, 0.1)
deck.data.materials.append(mat_bamboo)

for px in [-0.65, 0.65]:
    for py in [-0.75, 0.75]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.055, depth=1.8, location=(px, py, 1.15))
        p = add_to_grp(bpy.context.active_object, saung_grp)
        p.data.materials.append(mat_bamboo)

bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.35, radius2=0.05, depth=0.85, location=(0, 0, 2.35))
roof = add_to_grp(bpy.context.active_object, saung_grp)
roof.rotation_euler = (0, 0, math.radians(45))
roof.data.materials.append(mat_thatch)

# Hero Fisherman sitting/standing at Saung holding Fishing Rod
hero_grp = bpy.data.objects.new("HeroGroup", None)
hero_grp.location = (-2.35, 0.0, 0.34)
scene.collection.objects.link(hero_grp)

# Legs, torso, head, hat, arms, rod
for lx, ly in [(0.1, 0.11), (0.1, -0.11)]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.075, depth=0.52, location=(lx, ly, 0.26))
    leg = add_to_grp(bpy.context.active_object, hero_grp)
    leg.data.materials.append(mat_shorts)
bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.17, depth=0.52, location=(0, 0, 0.74))
torso = add_to_grp(bpy.context.active_object, hero_grp)
torso.data.materials.append(mat_shirt)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.15, location=(0, 0, 1.16))
head = add_to_grp(bpy.context.active_object, hero_grp)
head.data.materials.append(mat_skin)
for p in head.data.polygons: p.use_smooth = True
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.28, depth=0.04, location=(0, 0, 1.27))
brim = add_to_grp(bpy.context.active_object, hero_grp)
brim.data.materials.append(mat_hat)
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.16, depth=0.12, location=(0, 0, 1.33))
crown = add_to_grp(bpy.context.active_object, hero_grp)
crown.data.materials.append(mat_hat)

# Fishing rod extending over pond
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.018, depth=2.1, location=(0.95, 0.15, 1.12))
rod = add_to_grp(bpy.context.active_object, hero_grp)
rod.rotation_euler = (0, math.radians(66), 0)
rod.data.materials.append(mat_bamboo)

# 6 Orange Koi/Carp Fish
fish_list = []
for i in range(6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.09, location=(0, 0, -0.35))
    f = bpy.context.active_object
    f.scale = (1.9, 0.65, 0.75)
    f.data.materials.append(mat_fish)
    for p in f.data.polygons: p.use_smooth = True
    fish_list.append((f, i))

# 8. ANIMATION KEYFRAMES
def set_scale(obj, frame, val):
    obj.scale = (val, val, val) if isinstance(val, (int, float)) else val
    obj.keyframe_insert(data_path="scale", frame=frame)

def hide_until(obj, t_show):
    f0 = max(1, f_at(t_show) - 1)
    f1 = f_at(t_show)
    f2 = f_at(t_show + 0.35)
    orig = tuple(obj.scale)
    obj.scale = (0.001, 0.001, 0.001)
    obj.keyframe_insert(data_path="scale", frame=1)
    obj.keyframe_insert(data_path="scale", frame=f0)
    obj.scale = orig
    obj.keyframe_insert(data_path="scale", frame=f2)

# Hide progressive elements initially
t1, t2, t3, t4, t5, t6, t7 = [v[1] for v in VO]
hide_until(liner, t2)
for r in rim_parts:
    hide_until(r, t2)
hide_until(filter_grp, t4)
hide_until(aerator, t5)
hide_until(overflow, t5)
hide_until(stones_grp, t6)
hide_until(saung_grp, t6)
hide_until(hero_grp, t6)

# Animate water height: pours in then drains in v01, fills & stays in v02+
water.location.z = -1.25
water.keyframe_insert(data_path="location", frame=1)
water.location.z = -0.58
water.keyframe_insert(data_path="location", frame=f_at(t1 + 2.2))
water.location.z = -1.22
water.keyframe_insert(data_path="location", frame=f_at(t1 + 4.8))
water.location.z = -1.22
water.keyframe_insert(data_path="location", frame=f_at(t2))
water.location.z = -0.43
water.keyframe_insert(data_path="location", frame=f_at(t2 + 3.0))

# Animate water color: crystal -> murky (v03) -> crystal (v04)
bc_sock = wbsdf.inputs["Base Color"]
bc_sock.default_value = (0.06, 0.58, 0.74, 1.0)
bc_sock.keyframe_insert(data_path="default_value", frame=f_at(t2))
bc_sock.keyframe_insert(data_path="default_value", frame=f_at(t3 - 0.5))
bc_sock.default_value = (0.28, 0.36, 0.14, 1.0)
bc_sock.keyframe_insert(data_path="default_value", frame=f_at(t3 + 2.2))
bc_sock.keyframe_insert(data_path="default_value", frame=f_at(t4))
bc_sock.default_value = (0.05, 0.62, 0.78, 1.0)
bc_sock.keyframe_insert(data_path="default_value", frame=f_at(t4 + 3.5))

# Animate fish swimming & bubbles rising per frame
for fr in range(1, TOTAL_FRAMES + 1):
    t = (fr - 1) / FPS
    vis_fish = t >= t3 - 0.3
    for f_obj, idx in fish_list:
        if not vis_fish:
            f_obj.scale = (0.001, 0.001, 0.001)
            if fr in (1, f_at(t3 - 0.5)):
                f_obj.keyframe_insert(data_path="scale", frame=fr)
            continue
        if fr == f_at(t3):
            f_obj.scale = (0.17, 0.06, 0.07)
            f_obj.keyframe_insert(data_path="scale", frame=fr)
        sp = 0.45 if (t3 <= t < t4 + 1.0) else 1.25
        ang = t * sp + idx * (2 * math.pi / 6)
        rx = 0.85 + 0.35 * (idx % 2)
        ry = 0.55 + 0.25 * ((idx + 1) % 2)
        f_obj.location = (rx * math.cos(ang), ry * math.sin(ang), -0.25 - 0.08 * (idx % 3))
        f_obj.rotation_euler = (0, 0, ang + math.pi * 0.5)
        if fr % 4 == 1:
            f_obj.keyframe_insert(data_path="location", frame=fr)
            f_obj.keyframe_insert(data_path="rotation_euler", frame=fr)

    # Bubbles
    vis_bub = t >= t5
    for b_obj, ph in bubbles:
        if not vis_bub:
            b_obj.location.z = -1.5
        else:
            u = ((t - t5) * 0.75 + ph) % 1.0
            b_obj.location.z = -0.76 + u * 0.72
        if fr % 3 == 1:
            b_obj.keyframe_insert(data_path="location", frame=fr)

# 9. MULTI-SHOT VERTICAL CAMERA
cam_data = bpy.data.cameras.new("MainCam")
cam_data.lens = 36
cam_obj = bpy.data.objects.new("MainCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

target_empty = bpy.data.objects.new("CamTarget", None)
scene.collection.objects.link(target_empty)
track = cam_obj.constraints.new(type="TRACK_TO")
track.target = target_empty
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

CAM_SHOTS = [
    (0.0, (-3.6, -5.8, 3.8), (0.0, 0.0, -0.2)),
    (t2, (3.2, -5.2, 3.2), (0.0, 0.0, -0.2)),
    (t3, (-1.8, -3.6, 2.2), (0.0, 0.0, -0.25)),
    (t4, (2.65, -2.5, 1.05), (2.65, 0.1, 0.30)),   # Cutaway filter close-up!
    (t5, (-2.6, -3.4, 1.45), (-1.1, 0.0, -0.25)),  # Aerator & overflow!
    (t6, (-5.2, -6.2, 3.4), (-0.4, 0.0, 0.35)),    # Saung + hero + full pond!
    (t7, (-4.4, -7.2, 4.2), (-0.2, 0.2, 0.45)),    # Wide outro!
]

for idx, (st, pos, tgt) in enumerate(CAM_SHOTS):
    fr = f_at(st)
    cam_obj.location = pos
    target_empty.location = tgt
    cam_obj.keyframe_insert(data_path="location", frame=fr)
    target_empty.keyframe_insert(data_path="location", frame=fr)
    if idx + 1 < len(CAM_SHOTS):
        fr_end = max(fr + 1, f_at(CAM_SHOTS[idx + 1][0]) - 2)
        cam_obj.keyframe_insert(data_path="location", frame=fr_end)
        target_empty.keyframe_insert(data_path="location", frame=fr_end)

# Save .blend for inspection
blend_path = os.path.join(PROJ, "kolam_pancing.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print(f"SAVED {blend_path} TOTAL_FRAMES={TOTAL_FRAMES} DUR={TOTAL_DUR:.2f}s")
