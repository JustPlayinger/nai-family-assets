import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix, Euler

# ==============================================================================
# Paths
# ==============================================================================
BASE_DIR = r"f:\project\Selfie\ShortCut\assets\characters-3d\naiwa"
RENDERS_DIR = os.path.join(BASE_DIR, "renders")
STICKERS_DIR = os.path.join(RENDERS_DIR, "stickers")
BLEND_PATH = os.path.join(BASE_DIR, "naiwa.blend")
GLB_PATH = os.path.join(BASE_DIR, "naiwa.glb")
os.makedirs(RENDERS_DIR, exist_ok=True)
os.makedirs(STICKERS_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def smoothstep(edge0, edge1, x):
    if edge0 == edge1:
        return 0.0 if x < edge0 else 1.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def lerp_color(c1, c2, t):
    return (
        c1[0] + (c2[0] - c1[0]) * t,
        c1[1] + (c2[1] - c1[1]) * t,
        c1[2] + (c2[2] - c1[2]) * t,
        1.0,
    )


def point_to_segment_dist(p, a, b):
    ab = b - a
    len_sq = ab.length_squared
    if len_sq < 1e-10:
        return (p - a).length
    t = max(0.0, min(1.0, (p - a).dot(ab) / len_sq))
    proj = a + ab * t
    return (p - proj).length


def apply_subsurf(obj, levels=2):
    mod = obj.modifiers.new(name="Subsurf", type='SUBSURF')
    mod.levels = levels
    mod.render_levels = levels
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def create_lofted_mesh(name, rings, segments=64, subsurf_levels=2):
    bm = bmesh.new()
    ring_verts = []

    for z, rx, ry_front, ry_back, y_off in rings:
        verts = []
        for i in range(segments):
            theta = (2.0 * math.pi * i) / segments
            cx = math.cos(theta)
            sy = math.sin(theta)
            x = rx * cx
            y = y_off + (ry_front * sy if sy < 0 else ry_back * sy)
            verts.append(bm.verts.new((x, y, z)))
        ring_verts.append(verts)

    for r in range(len(ring_verts) - 1):
        r0 = ring_verts[r]
        r1 = ring_verts[r + 1]
        for i in range(segments):
            ni = (i + 1) % segments
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))

    z_bot, _, _, _, y_off_bot = rings[0]
    c_bot = bm.verts.new((0.0, y_off_bot, z_bot - 0.002))
    for i in range(segments):
        ni = (i + 1) % segments
        bm.faces.new((c_bot, ring_verts[0][ni], ring_verts[0][i]))

    z_top, _, _, _, y_off_top = rings[-1]
    c_top = bm.verts.new((0.0, y_off_top, z_top + 0.002))
    for i in range(segments):
        ni = (i + 1) % segments
        bm.faces.new((c_top, ring_verts[-1][i], ring_verts[-1][ni]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if subsurf_levels > 0:
        apply_subsurf(obj, subsurf_levels)
    return obj


def create_tube_along_points(name, points_radii, segments=28, subsurf_levels=2):
    bm = bmesh.new()
    rings = []
    n = len(points_radii)

    for idx, (pt, rx, ry) in enumerate(points_radii):
        if idx == 0:
            tangent = (points_radii[1][0] - pt).normalized()
        elif idx == n - 1:
            tangent = (pt - points_radii[idx - 1][0]).normalized()
        else:
            tangent = (points_radii[idx + 1][0] - points_radii[idx - 1][0]).normalized()

        up_ref = Vector((0, 1, 0)) if abs(tangent.y) < 0.9 else Vector((1, 0, 0))
        binormal = tangent.cross(up_ref).normalized()
        normal = binormal.cross(tangent).normalized()

        ring = []
        for i in range(segments):
            theta = (2.0 * math.pi * i) / segments
            offset = binormal * (math.cos(theta) * rx) + normal * (math.sin(theta) * ry)
            ring.append(bm.verts.new(pt + offset))
        rings.append(ring)

    for r in range(n - 1):
        r0 = rings[r]
        r1 = rings[r + 1]
        for i in range(segments):
            ni = (i + 1) % segments
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))

    p_start, rx0, ry0 = points_radii[0]
    t_start = (points_radii[1][0] - p_start).normalized()
    c0 = bm.verts.new(p_start - t_start * (0.35 * (rx0 + ry0)))
    for i in range(segments):
        ni = (i + 1) % segments
        bm.faces.new((c0, rings[0][ni], rings[0][i]))

    p_end, rxn, ryn = points_radii[-1]
    t_end = (p_end - points_radii[-2][0]).normalized()
    cn = bm.verts.new(p_end + t_end * (0.35 * (rxn + ryn)))
    for i in range(segments):
        ni = (i + 1) % segments
        bm.faces.new((cn, rings[-1][i], rings[-1][ni]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if subsurf_levels > 0:
        apply_subsurf(obj, subsurf_levels)
    return obj


def create_ellipsoid(name, location, scale, subdivisions=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=1.0)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
        v.co += Vector(location)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def build_torso():
    """
    Re-sculpted chunky, plush, fleshy proportions matching bus_lookdev_ref.jpg:
      - Much fuller, wider, rounder head & soft jowl/neck transition (no skinny bowling pin!)
      - Generous, heavy, round potbelly with plush weight
      - Soft organic S-curve back
    """
    rings = [
        (0.252, 0.065, 0.055, 0.055, 0.010),
        (0.270, 0.145, 0.135, 0.125, 0.004),
        (0.312, 0.205, 0.198, 0.170, -0.008),
        (0.368, 0.242, 0.252, 0.192, -0.018),
        (0.435, 0.258, 0.278, 0.202, -0.022),  # lush heavy lower-mid potbelly
        (0.505, 0.256, 0.268, 0.204, -0.018),
        (0.575, 0.242, 0.238, 0.200, -0.008),
        (0.640, 0.218, 0.198, 0.190, 0.002),
        (0.700, 0.190, 0.165, 0.176, 0.008),   # thick plush upper chest/shoulders
        (0.755, 0.165, 0.144, 0.162, 0.008),   # full chubby neck (not pinched!)
        (0.805, 0.148, 0.138, 0.150, 0.002),   # soft cheek/jaw fullness
        (0.848, 0.142, 0.148, 0.144, -0.006),  # cute chin/lower face
        (0.888, 0.138, 0.156, 0.138, -0.012),  # plush snout/lip fullness
        (0.928, 0.128, 0.138, 0.128, -0.010),  # eye level (wide round head!)
        (0.964, 0.106, 0.110, 0.108, -0.004),  # full dome forehead
        (0.990, 0.070, 0.072, 0.072, 0.000),   # plush round crown
        (1.004, 0.030, 0.030, 0.030, 0.002),
    ]
    return create_lofted_mesh("Torso_Base", rings, segments=72, subsurf_levels=2)


def build_arm(side=1):
    """
    Chubby, soft, plush arms in a clean A-pose with plump rounded 4-fingered mittens
    matching bus_lookdev_ref.jpg's adorable thick fingers!
    """
    parts = []
    arm_pts = [
        (Vector((side * 0.165, 0.008, 0.680)), 0.068, 0.068),  # deep inside plush shoulder
        (Vector((side * 0.228, 0.006, 0.635)), 0.064, 0.064),  # thick upper arm
        (Vector((side * 0.292, 0.000, 0.575)), 0.059, 0.059),
        (Vector((side * 0.342, -0.008, 0.506)), 0.053, 0.054), # soft chubby elbow
        (Vector((side * 0.382, -0.018, 0.440)), 0.046, 0.047), # thick forearm
        (Vector((side * 0.410, -0.025, 0.390)), 0.040, 0.040), # plush wrist
        (Vector((side * 0.428, -0.029, 0.356)), 0.036, 0.033), # plump palm
    ]
    parts.append(create_tube_along_points(f"Arm_{side}", arm_pts, segments=32, subsurf_levels=2))

    parts.append(create_ellipsoid(
        f"Palm_{side}",
        (side * 0.432, -0.029, 0.348),
        (0.032, 0.036, 0.032),
        subdivisions=3
    ))

    # 4 chubby, soft sausage-like rounded fingers (just like bus_lookdev_ref.jpg!)
    finger_specs = [
        # Chubby thumb (front-inward)
        [
            (Vector((side * 0.424, -0.050, 0.355)), 0.016, 0.015),
            (Vector((side * 0.418, -0.072, 0.338)), 0.014, 0.013),
            (Vector((side * 0.415, -0.080, 0.326)), 0.012, 0.011),
        ],
        # Index finger
        [
            (Vector((side * 0.440, -0.044, 0.332)), 0.0145, 0.014),
            (Vector((side * 0.456, -0.048, 0.304)), 0.0130, 0.0125),
            (Vector((side * 0.464, -0.048, 0.288)), 0.0115, 0.011),
        ],
        # Middle finger
        [
            (Vector((side * 0.446, -0.024, 0.328)), 0.0145, 0.014),
            (Vector((side * 0.464, -0.025, 0.298)), 0.0130, 0.0125),
            (Vector((side * 0.474, -0.025, 0.281)), 0.0115, 0.011),
        ],
        # Ring/pinky finger
        [
            (Vector((side * 0.440, -0.004, 0.332)), 0.0140, 0.0135),
            (Vector((side * 0.456, -0.004, 0.306)), 0.0125, 0.012),
            (Vector((side * 0.464, -0.004, 0.291)), 0.0110, 0.0105),
        ],
    ]
    for i, fpts in enumerate(finger_specs):
        parts.append(create_tube_along_points(f"Finger_{side}_{i}", fpts, segments=18, subsurf_levels=1))

    return parts


def build_leg_and_foot(side=1):
    parts = []
    # Plump thighs tapering to cute frog ankles
    leg_pts = [
        (Vector((side * 0.122, 0.004, 0.322)), 0.088, 0.090),
        (Vector((side * 0.128, 0.010, 0.235)), 0.068, 0.070),
        (Vector((side * 0.132, 0.018, 0.155)), 0.048, 0.050),
        (Vector((side * 0.136, 0.024, 0.088)), 0.033, 0.035),
        (Vector((side * 0.138, 0.022, 0.036)), 0.030, 0.032),
    ]
    parts.append(create_tube_along_points(f"Leg_{side}", leg_pts, segments=32, subsurf_levels=2))

    parts.append(create_ellipsoid(
        f"FootBase_{side}",
        (side * 0.140, -0.002, 0.023),
        (0.042, 0.068, 0.022),
        subdivisions=3
    ))

    toe_specs = [
        [
            (Vector((side * 0.126, -0.022, 0.018)), 0.018, 0.014),
            (Vector((side * 0.098, -0.088, 0.014)), 0.015, 0.012),
            (Vector((side * 0.076, -0.142, 0.012)), 0.013, 0.010),
        ],
        [
            (Vector((side * 0.142, -0.025, 0.018)), 0.019, 0.014),
            (Vector((side * 0.152, -0.102, 0.014)), 0.016, 0.012),
            (Vector((side * 0.160, -0.168, 0.012)), 0.014, 0.010),
        ],
        [
            (Vector((side * 0.156, -0.020, 0.018)), 0.018, 0.014),
            (Vector((side * 0.192, -0.080, 0.014)), 0.015, 0.012),
            (Vector((side * 0.218, -0.126, 0.012)), 0.013, 0.010),
        ],
    ]
    for i, tpts in enumerate(toe_specs):
        parts.append(create_tube_along_points(f"Toe_{side}_{i}", tpts, segments=16, subsurf_levels=1))

    parts.append(create_ellipsoid(
        f"Web1_{side}",
        (side * 0.122, -0.088, 0.011),
        (0.036, 0.048, 0.008),
        subdivisions=2
    ))
    parts.append(create_ellipsoid(
        f"Web2_{side}",
        (side * 0.176, -0.082, 0.011),
        (0.034, 0.044, 0.008),
        subdivisions=2
    ))

    return parts


def build_smile_cutter():
    """Subtle, clean, deadpan-cute recessed mouth slit matching bus_lookdev_ref.jpg."""
    pts = []
    num = 15
    for i in range(num):
        t = (i / (num - 1)) * 2.0 - 1.0
        x = t * 0.042
        z = 0.878 + 0.0035 * (t * t)
        y = -0.164 + 0.010 * (t * t)
        r = 0.0036 * (1.0 - 0.35 * (t * t))
        pts.append((Vector((x, y, z)), r, r))
    return create_tube_along_points("SmileCutter", pts, segments=14, subsurf_levels=1)


def assemble_and_remesh_body():
    parts = [build_torso()]
    parts.extend(build_arm(1))
    parts.extend(build_arm(-1))
    parts.extend(build_leg_and_foot(1))
    parts.extend(build_leg_and_foot(-1))

    bpy.ops.object.select_all(action='DESELECT')
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    body = bpy.context.active_object
    body.name = "Naiwa_Body"

    # High-density watertight Voxel Remesh for plush organic sculpting
    body.data.remesh_voxel_size = 0.0036
    body.data.remesh_voxel_adaptivity = 0.0
    body.data.use_remesh_preserve_volume = True
    bpy.ops.object.voxel_remesh()

    smooth_mod = body.modifiers.new(name="SmoothOrganic", type='SMOOTH')
    smooth_mod.factor = 0.5
    smooth_mod.iterations = 18
    bpy.ops.object.modifier_apply(modifier=smooth_mod.name)

    smile_cutter = build_smile_cutter()
    bpy.context.view_layer.objects.active = body
    bool_mod = body.modifiers.new(name="SmileBool", type='BOOLEAN')
    bool_mod.operation = 'DIFFERENCE'
    bool_mod.object = smile_cutter
    bool_mod.solver = 'EXACT'
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    bpy.data.objects.remove(smile_cutter, do_unlink=True)

    bpy.context.view_layer.objects.active = body
    smooth_mod2 = body.modifiers.new(name="SmoothFinal", type='SMOOTH')
    smooth_mod2.factor = 0.35
    smooth_mod2.iterations = 3
    bpy.ops.object.modifier_apply(modifier=smooth_mod2.name)

    min_z = min(v.co.z for v in body.data.vertices)
    for v in body.data.vertices:
        v.co.z -= min_z
        if v.co.z < 0.0015:
            v.co.z = 0.0

    for p in body.data.polygons:
        p.use_smooth = True

    return body


def paint_body_vertex_colors(body):
    """
    Color-matched directly to bus_lookdev_ref.jpg:
      - Deep, rich, warm mustard-canary yellow skin (never pale!)
      - Plush smooth matte-ivory belly patch
      - Muted olive-moss-taupe hands & webbed feet (#666644 feel, NOT shiny charcoal!)
    """
    mesh = body.data
    # Use FLOAT_COLOR (true linear space!) so colors never shift to peach via sRGB conversion
    color_attr = mesh.color_attributes.new(name="Col", type='FLOAT_COLOR', domain='CORNER')
    mesh.color_attributes.active_color = color_attr

    # True linear RGB calibrated to bus_lookdev_ref.jpg under AgX (rich mustard-gold, NEVER peach!)
    col_yellow = (0.78, 0.54, 0.018)       # rich golden-canary yellow (R:G ratio ~ 1.44 -> pure warm yellow!)
    col_yellow_warm = (0.52, 0.28, 0.006)  # deep warm ochre shadow tone
    col_yellow_top = (0.86, 0.64, 0.030)   # warm bright crown
    col_belly = (0.56, 0.51, 0.44)         # rich matte warm-ivory belly (no clipped white!)
    col_olive_hand = (0.068, 0.072, 0.028) # deep muted olive-moss-taupe hands & feet
    col_mouth = (0.055, 0.022, 0.012)      # crisp dark lip slit

    hand_seg_L = (Vector((0.395, -0.020, 0.425)), Vector((0.468, -0.036, 0.285)))
    hand_seg_R = (Vector((-0.395, -0.020, 0.425)), Vector((-0.468, -0.036, 0.285)))

    verts = mesh.vertices
    v_colors = [None] * len(verts)

    for i, v in enumerate(verts):
        p = v.co
        x, y, z = p.x, p.y, p.z
        nz = v.normal.z

        top_t = smoothstep(0.68, 0.99, z)
        low_t = smoothstep(0.42, 0.16, z)
        base = lerp_color(col_yellow, col_yellow_top, top_t * 0.50)
        base = lerp_color(base, col_yellow_warm, low_t * 0.45)

        under_t = smoothstep(-0.10, -0.80, nz) * smoothstep(0.20, 0.72, z)
        base = lerp_color(base, col_yellow_warm, under_t * 0.28)

        # Large plush oval belly patch
        if y < -0.06:
            bx = x / 0.192
            bz = (z - 0.495) / 0.172
            if bz > 0:
                bx *= (1.0 + 0.14 * bz)
            dist = math.sqrt(bx * bx + bz * bz)
            belly_mask = 1.0 - smoothstep(0.84, 1.04, dist)
            front_mask = smoothstep(-0.08, -0.16, y) * (1.0 - smoothstep(0.20, 0.24, abs(x)))
            base = lerp_color(base, col_belly, belly_mask * front_mask)

        # Smooth airbrushed olive-moss-taupe hands
        if abs(x) > 0.32 and z < 0.46:
            d_hand = point_to_segment_dist(p, hand_seg_L[0], hand_seg_L[1]) if x > 0 else point_to_segment_dist(p, hand_seg_R[0], hand_seg_R[1])
            rad_mask = 1.0 - smoothstep(0.055, 0.082, d_hand)
            z_mask = 1.0 - smoothstep(0.355, 0.435, z)
            base = lerp_color(base, col_olive_hand, rad_mask * z_mask)

        # Olive-taupe webbed feet
        if z < 0.115:
            foot_t = 1.0 - smoothstep(0.032, 0.095, z)
            base = lerp_color(base, col_olive_hand, foot_t)

        # Subtle mouth crease
        if y < -0.130 and 0.865 < z < 0.895 and abs(x) < 0.048:
            t_x = x / 0.042
            z_smile = 0.878 + 0.0035 * (t_x * t_x)
            d_smile = abs(z - z_smile)
            if d_smile < 0.0055:
                m_t = (1.0 - smoothstep(0.0018, 0.0052, d_smile)) * (1.0 - smoothstep(0.84, 1.04, abs(t_x)))
                base = lerp_color(base, col_mouth, m_t * 0.88)

        v_colors[i] = base

    for poly in mesh.polygons:
        for loop_idx in poly.loop_indices:
            v_idx = mesh.loops[loop_idx].vertex_index
            color_attr.data[loop_idx].color = v_colors[v_idx]


def make_velvet_silicone_material():
    """
    True photographic velvety-matte soft-touch silicone / plush vinyl shader
    calibrated directly to bus_lookdev_ref.jpg:
      - Zero glossy plastic shine (Roughness 0.58 - 0.68, Specular IOR 0.22)
      - Deep warm Ambient Occlusion in armpits, finger crevices, and under-belly
      - Ultra-fine micro-grain soft-touch tactile bump
      - Subtle warm subsurface depth (never washing out color)
    """
    mat = bpy.data.materials.new(name="Mat_Naiwa_Silicone")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    attr_col = nt.nodes.new("ShaderNodeAttribute")
    attr_col.attribute_name = "Col"
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")

    # 1. Deep photographic Ambient Occlusion warmth in creases & folds
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.18

    ao_ramp = nt.nodes.new("ShaderNodeValToRGB")
    ao_ramp.color_ramp.elements[0].position = 0.10
    ao_ramp.color_ramp.elements[0].color = (0.38, 0.16, 0.03, 1.0)
    ao_ramp.color_ramp.elements[1].position = 0.88
    ao_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.80

    nt.links.new(ao.outputs["AO"], ao_ramp.inputs["Fac"])
    nt.links.new(attr_col.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(ao_ramp.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # 2. Ultra-fine soft-touch matte silicone grain (photographic micro-texture)
    noise_micro = nt.nodes.new("ShaderNodeTexNoise")
    noise_micro.inputs["Scale"].default_value = 620.0
    noise_micro.inputs["Detail"].default_value = 8.0
    noise_micro.inputs["Roughness"].default_value = 0.70

    noise_macro = nt.nodes.new("ShaderNodeTexNoise")
    noise_macro.inputs["Scale"].default_value = 24.0
    noise_macro.inputs["Detail"].default_value = 3.0

    mix_n = nt.nodes.new("ShaderNodeMath")
    mix_n.operation = 'ADD'
    nt.links.new(tex_coord.outputs["Object"], noise_micro.inputs["Vector"])
    nt.links.new(tex_coord.outputs["Object"], noise_macro.inputs["Vector"])
    nt.links.new(noise_micro.outputs["Fac"], mix_n.inputs[0])
    nt.links.new(noise_macro.outputs["Fac"], mix_n.inputs[1])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.045
    bump.inputs["Distance"].default_value = 0.0018
    nt.links.new(mix_n.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. True velvety matte roughness (0.58 - 0.68 -> zero cheap plastic shine!)
    rough_map = nt.nodes.new("ShaderNodeMapRange")
    rough_map.inputs["From Min"].default_value = 0.25
    rough_map.inputs["From Max"].default_value = 0.75
    rough_map.inputs["To Min"].default_value = 0.58
    rough_map.inputs["To Max"].default_value = 0.68
    nt.links.new(noise_macro.outputs["Fac"], rough_map.inputs["Value"])
    nt.links.new(rough_map.outputs["Result"], bsdf.inputs["Roughness"])

    bsdf.inputs["Specular IOR Level"].default_value = 0.22
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.02
    if "Subsurface Scale" in bsdf.inputs:
        bsdf.inputs["Subsurface Scale"].default_value = 0.008
    if "Subsurface Radius" in bsdf.inputs:
        bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.40, 0.08)
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.35
    if "Sheen Roughness" in bsdf.inputs:
        bsdf.inputs["Sheen Roughness"].default_value = 0.65
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_bus_iris_material():
    """
    Soft misty sage-mint green iris with subtle darker outer rim, matching bus_lookdev_ref.jpg!
    """
    mat = bpy.data.materials.new(name="Mat_Eye_SageMint")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.12
    ramp.color_ramp.elements[0].color = (0.48, 0.64, 0.40, 1.0)  # soft misty mint-sage center
    e_mid = ramp.color_ramp.elements.new(0.62)
    e_mid.color = (0.28, 0.42, 0.22, 1.0)                        # muted sage green
    ramp.color_ramp.elements[-1].position = 0.92
    ramp.color_ramp.elements[-1].color = (0.12, 0.20, 0.10, 1.0) # soft natural edge

    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.14
    bsdf.inputs["Specular IOR Level"].default_value = 0.65
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.85
        bsdf.inputs["Coat Roughness"].default_value = 0.03
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_simple_material(name, color, roughness=0.22, specular=0.65, coat=0.0, coat_rough=0.03):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = specular
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    return mat


def build_neutral_eyes():
    """
    Natural, flush-nested eyes with LARGE deep pure-black pupils & soft misty sage-mint iris
    matching bus_lookdev_ref.jpg!
    """
    mat_iris = make_bus_iris_material()
    mat_pupil = make_simple_material("Mat_Eye_Pupil", (0.004, 0.004, 0.006), roughness=0.03, specular=0.95, coat=1.0, coat_rough=0.015)

    eye_objs = []
    for side in (-1, 1):
        # Nestled naturally into the wider, fuller melon-dome head!
        cx = side * 0.076
        cy = -0.112
        cz = 0.922

        iris = create_ellipsoid(f"EyeIris_{side}", (cx, cy, cz), (0.032, 0.018, 0.036), subdivisions=3)
        iris.rotation_euler = Euler((0.0, 0.0, side * -0.34), 'XYZ')
        iris.data.materials.append(mat_iris)
        for p in iris.data.polygons:
            p.use_smooth = True
        eye_objs.append(iris)

        # Large deep expressive black pupil (62% of iris!)
        pupil = create_ellipsoid(f"EyePupil_{side}", (cx + side * 0.004, cy - 0.0115, cz - 0.001), (0.021, 0.0105, 0.0245), subdivisions=3)
        pupil.rotation_euler = Euler((0.0, 0.0, side * -0.30), 'XYZ')
        pupil.data.materials.append(mat_pupil)
        for p in pupil.data.polygons:
            p.use_smooth = True
        eye_objs.append(pupil)

    return eye_objs


def build_laughing_face():
    mat_dark = make_simple_material("Mat_Laugh_Dark", (0.015, 0.008, 0.005), roughness=0.35, specular=0.20)
    mat_cavity = make_simple_material("Mat_Laugh_Cavity", (0.038, 0.009, 0.008), roughness=0.45, specular=0.15)
    mat_teeth = make_simple_material("Mat_Laugh_Teeth", (0.92, 0.90, 0.86), roughness=0.16, specular=0.60, coat=0.5)
    mat_tongue = make_simple_material("Mat_Laugh_Tongue", (0.38, 0.085, 0.080), roughness=0.28, specular=0.45, coat=0.45)

    laugh_objs = []
    for side in (-1, 1):
        pts = []
        num = 13
        for i in range(num):
            u = (i / (num - 1)) * 2.0 - 1.0
            x = side * (0.068 + u * 0.030)
            z = 0.922 + 0.013 * (1.0 - u * u) - 0.003 * u
            y = -math.sqrt(max(0.002, 0.145 * 0.145 - x * x)) - 0.003
            r = 0.0058 * (1.0 - 0.55 * u * u)
            pts.append((Vector((x, y, z)), r * 1.15, r * 0.85))
        eye_arc = create_tube_along_points(f"LaughEye_{side}", pts, segments=16, subsurf_levels=1)
        eye_arc.data.materials.append(mat_dark)
        for p in eye_arc.data.polygons:
            p.use_smooth = True
        laugh_objs.append(eye_arc)

    bm = bmesh.new()
    segs = 36
    center_z = 0.862
    rx = 0.064
    rz_bot = 0.048

    rim_verts = []
    inner_verts = []
    for i in range(segs):
        theta = (2.0 * math.pi * i) / segs
        ct = math.cos(theta)
        st = math.sin(theta)
        x = rx * ct
        if st >= 0:
            z = center_z + 0.016 + 0.009 * (ct * ct) + 0.005 * st
        else:
            z = center_z + 0.016 + rz_bot * st
        face_r = 0.158 - 0.03 * abs(z - 0.885)
        y_surf = -math.sqrt(max(0.002, face_r * face_r - x * x)) - 0.007
        rim_verts.append(bm.verts.new((x, y_surf, z)))
        inner_verts.append(bm.verts.new((x * 0.72, y_surf - 0.002, center_z - 0.004 + (z - (center_z - 0.004)) * 0.72)))

    c_back = bm.verts.new((0.0, -0.161, center_z - 0.005))
    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((rim_verts[i], rim_verts[ni], inner_verts[ni], inner_verts[i]))
        bm.faces.new((inner_verts[i], inner_verts[ni], c_back))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("LaughMouth_Cavity")
    bm.to_mesh(mesh)
    bm.free()
    mouth_obj = bpy.data.objects.new("LaughMouth_Cavity", mesh)
    bpy.context.collection.objects.link(mouth_obj)
    apply_subsurf(mouth_obj, 1)
    mouth_obj.data.materials.append(mat_cavity)
    for p in mouth_obj.data.polygons:
        p.use_smooth = True
    laugh_objs.append(mouth_obj)

    teeth_pts = []
    for i in range(13):
        u = (i / 12.0) * 2.0 - 1.0
        x = u * 0.046
        z = center_z + 0.015 + 0.006 * (u * u)
        face_r = 0.159
        y = -math.sqrt(max(0.002, face_r * face_r - x * x)) - 0.0085
        r = 0.0062 * (1.0 - 0.35 * u * u)
        teeth_pts.append((Vector((x, y, z)), r * 0.7, r * 1.0))
    teeth_obj = create_tube_along_points("LaughMouth_Teeth", teeth_pts, segments=14, subsurf_levels=1)
    teeth_obj.data.materials.append(mat_teeth)
    for p in teeth_obj.data.polygons:
        p.use_smooth = True
    laugh_objs.append(teeth_obj)

    tongue_obj = create_ellipsoid("LaughMouth_Tongue", (0.0, -0.159, center_z - 0.020), (0.028, 0.010, 0.013), subdivisions=3)
    tongue_obj.data.materials.append(mat_tongue)
    for p in tongue_obj.data.polygons:
        p.use_smooth = True
    laugh_objs.append(tongue_obj)

    return laugh_objs


def build_headphones():
    """
    Iconic matte-black over-ear studio headphones (like bus_lookdev_ref.jpg)
    as a toggleable accessory parented to the Head bone!
    """
    mat_band = make_simple_material("Mat_HP_Body", (0.025, 0.025, 0.028), roughness=0.45, specular=0.35)
    mat_pad = make_simple_material("Mat_HP_Leather", (0.015, 0.015, 0.017), roughness=0.32, specular=0.45)

    hp_objs = []

    # Curved headband arching neatly over the crown
    band_pts = []
    num = 17
    for i in range(num):
        t = (i / (num - 1)) * 2.0 - 1.0  # -1 to +1
        angle = t * (math.pi * 0.52)
        x = math.sin(angle) * 0.146
        z = 0.905 + math.cos(angle) * 0.118
        y = 0.004 - 0.012 * (1.0 - t * t)
        band_pts.append((Vector((x, y, z)), 0.008, 0.018))
    band = create_tube_along_points("Headphones_Band", band_pts, segments=16, subsurf_levels=1)
    band.data.materials.append(mat_band)
    for p in band.data.polygons:
        p.use_smooth = True
    hp_objs.append(band)

    # Soft leather ear cushions + matte earcups on both sides
    for side in (-1, 1):
        pad = create_ellipsoid(f"HP_Pad_{side}", (side * 0.142, 0.006, 0.895), (0.022, 0.052, 0.058), subdivisions=3)
        pad.data.materials.append(mat_pad)
        for p in pad.data.polygons:
            p.use_smooth = True
        hp_objs.append(pad)

        cup = create_ellipsoid(f"HP_Cup_{side}", (side * 0.162, 0.006, 0.895), (0.020, 0.044, 0.048), subdivisions=3)
        cup.data.materials.append(mat_band)
        for p in cup.data.polygons:
            p.use_smooth = True
        hp_objs.append(cup)

    return hp_objs


def build_rig_and_skin(body, neutral_eyes, laugh_face, hp_objs):
    arm_data = bpy.data.armatures.new("Naiwa_Rig_Data")
    arm_obj = bpy.data.objects.new("Naiwa_Rig", arm_data)
    bpy.context.collection.objects.link(arm_obj)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones

    bones_def = [
        ("Root", (0, 0, 0), (0, 0, 0.14), None, False, False),
        ("Pelvis", (0, 0, 0.34), (0, 0, 0.48), "Root", False, True),
        ("Spine", (0, 0, 0.48), (0, 0, 0.68), "Pelvis", True, True),
        ("Chest", (0, 0, 0.68), (0, 0, 0.83), "Spine", True, True),
        ("Head", (0, 0, 0.83), (0, -0.01, 1.00), "Chest", True, True),
    ]
    for side, sfx in ((1, "L"), (-1, "R")):
        bones_def.extend([
            (f"UpperArm.{sfx}", (side * 0.228, 0.006, 0.635), (side * 0.342, -0.008, 0.506), "Chest", False, True),
            (f"ForeArm.{sfx}", (side * 0.342, -0.008, 0.506), (side * 0.410, -0.025, 0.390), f"UpperArm.{sfx}", True, True),
            (f"Hand.{sfx}", (side * 0.410, -0.025, 0.390), (side * 0.460, -0.032, 0.295), f"ForeArm.{sfx}", True, True),
            (f"Thigh.{sfx}", (side * 0.122, 0.006, 0.315), (side * 0.132, 0.018, 0.155), "Pelvis", False, True),
            (f"Shin.{sfx}", (side * 0.132, 0.018, 0.155), (side * 0.138, 0.022, 0.036), f"Thigh.{sfx}", True, True),
            (f"Foot.{sfx}", (side * 0.138, 0.022, 0.036), (side * 0.152, -0.135, 0.014), f"Shin.{sfx}", True, True),
        ])

    created = {}
    deform_segments = []
    for name, head, tail, parent_name, connected, is_deform in bones_def:
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_deform = is_deform
        if parent_name:
            b.parent = created[parent_name]
            b.use_connect = connected
        created[name] = b
        if is_deform:
            deform_segments.append((name, Vector(head), Vector(tail)))

    bpy.ops.object.mode_set(mode='OBJECT')

    body.parent = arm_obj
    arm_mod = body.modifiers.new(name="Armature", type='ARMATURE')
    arm_mod.object = arm_obj

    cs_mod = body.modifiers.new(name="CorrectiveSmooth", type='CORRECTIVE_SMOOTH')
    cs_mod.factor = 0.55
    cs_mod.iterations = 8
    cs_mod.smooth_type = 'LENGTH_WEIGHTED'

    vgroups = {name: body.vertex_groups.new(name=name) for name, _, _ in deform_segments}

    for v in body.data.vertices:
        p = v.co
        weights = []
        for name, a, b in deform_segments:
            d = point_to_segment_dist(p, a, b)
            if name.endswith(".L"):
                d += 0.42 * (1.0 - smoothstep(-0.04, 0.08, p.x))
            elif name.endswith(".R"):
                d += 0.42 * smoothstep(-0.08, 0.04, p.x)
            if "Arm" in name or "Hand" in name:
                d += 0.30 * (1.0 - smoothstep(0.20, 0.28, abs(p.x)))
                d += 0.22 * (1.0 - smoothstep(0.24, 0.34, p.z))
            if "Thigh" in name or "Shin" in name or "Foot" in name:
                d += 0.25 * smoothstep(0.28, 0.42, p.z)
            w = 1.0 / ((d + 0.034) ** 3.6)
            weights.append((w, name))

        weights.sort(reverse=True)
        top4 = weights[:4]
        total = sum(w for w, _ in top4)
        for w, name in top4:
            nw = w / total
            if nw > 0.002:
                vgroups[name].add([v.index], nw, 'REPLACE')

    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
    bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=16)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    bpy.ops.object.mode_set(mode='OBJECT')

    for obj in neutral_eyes + laugh_face + hp_objs:
        obj.parent = arm_obj
        emod = obj.modifiers.new(name="Armature", type='ARMATURE')
        emod.object = arm_obj
        vg = obj.vertex_groups.new(name="Head")
        vg.add([v.index for v in obj.data.vertices], 1.0, 'REPLACE')

    return arm_obj


def set_visibility(objs, visible, frame=None):
    for obj in objs:
        obj.hide_viewport = not visible
        obj.hide_render = not visible
        if frame is not None:
            obj.keyframe_insert(data_path="hide_viewport", frame=frame)
            obj.keyframe_insert(data_path="hide_render", frame=frame)


def apply_pose_keyframes(arm_obj, neutral_eyes, laugh_face, hp_objs):
    """
    4 Cinematic Poses in naiwa.blend:
      - Frame 1:  Cinema Bus-Mood Pose (Hands gently resting on belly + Headphones!)
      - Frame 10: Iconic Laughing Belly-Clasp (no headphones)
      - Frame 20: Running Stride (no headphones)
      - Frame 30: Clean Neutral Stand (no headphones)
    """
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = 'XYZ'

    def reset_pose():
        for pb in arm_obj.pose.bones:
            pb.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
            pb.location = Vector((0.0, 0.0, 0.0))

    def keyframe_all(frame):
        for pb in arm_obj.pose.bones:
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
            pb.keyframe_insert(data_path="location", frame=frame)

    pb = arm_obj.pose.bones

    # --- Frame 1: Cinema Bus-Mood LookDev (hands gently resting on belly + headphones!) ---
    bpy.context.scene.frame_set(1)
    reset_pose()
    pb["Head"].rotation_euler = Euler((math.radians(-4), math.radians(0), math.radians(-16)), 'XYZ')
    pb["UpperArm.L"].rotation_euler = Euler((math.radians(-38), 0.0, math.radians(-26)), 'XYZ')
    pb["ForeArm.L"].rotation_euler = Euler((math.radians(-46), 0.0, math.radians(-52)), 'XYZ')
    pb["Hand.L"].rotation_euler = Euler((math.radians(-6), 0.0, math.radians(-10)), 'XYZ')
    pb["UpperArm.R"].rotation_euler = Euler((math.radians(-38), 0.0, math.radians(26)), 'XYZ')
    pb["ForeArm.R"].rotation_euler = Euler((math.radians(-46), 0.0, math.radians(52)), 'XYZ')
    pb["Hand.R"].rotation_euler = Euler((math.radians(-6), 0.0, math.radians(10)), 'XYZ')
    keyframe_all(1)
    set_visibility(neutral_eyes, True, frame=1)
    set_visibility(laugh_face, False, frame=1)
    set_visibility(hp_objs, True, frame=1)

    # --- Frame 10: Iconic Laughing Belly-Clasp ---
    bpy.context.scene.frame_set(10)
    reset_pose()
    pb["Spine"].rotation_euler = Euler((math.radians(9), math.radians(-5), math.radians(-5)), 'XYZ')
    pb["Chest"].rotation_euler = Euler((math.radians(9), math.radians(-6), math.radians(-6)), 'XYZ')
    pb["Head"].rotation_euler = Euler((math.radians(-7), math.radians(-6), math.radians(-9)), 'XYZ')
    pb["UpperArm.L"].rotation_euler = Euler((math.radians(-44), 0.0, math.radians(-30)), 'XYZ')
    pb["ForeArm.L"].rotation_euler = Euler((math.radians(-50), 0.0, math.radians(-56)), 'XYZ')
    pb["Hand.L"].rotation_euler = Euler((math.radians(-8), 0.0, math.radians(-14)), 'XYZ')
    pb["UpperArm.R"].rotation_euler = Euler((math.radians(-44), 0.0, math.radians(30)), 'XYZ')
    pb["ForeArm.R"].rotation_euler = Euler((math.radians(-50), 0.0, math.radians(56)), 'XYZ')
    pb["Hand.R"].rotation_euler = Euler((math.radians(-8), 0.0, math.radians(14)), 'XYZ')
    keyframe_all(10)
    set_visibility(neutral_eyes, False, frame=10)
    set_visibility(laugh_face, True, frame=10)
    set_visibility(hp_objs, False, frame=10)

    # --- Frame 20: Running Stride ---
    bpy.context.scene.frame_set(20)
    reset_pose()
    pb["Pelvis"].location = Vector((0.0, 0.0, 0.028))
    pb["Spine"].rotation_euler = Euler((math.radians(11), 0.0, math.radians(-7)), 'XYZ')
    pb["Head"].rotation_euler = Euler((math.radians(-7), 0.0, math.radians(6)), 'XYZ')
    pb["UpperArm.L"].rotation_euler = Euler((math.radians(26), 0.0, math.radians(-16)), 'XYZ')
    pb["ForeArm.L"].rotation_euler = Euler((math.radians(-46), 0.0, math.radians(-12)), 'XYZ')
    pb["UpperArm.R"].rotation_euler = Euler((math.radians(-40), 0.0, math.radians(16)), 'XYZ')
    pb["ForeArm.R"].rotation_euler = Euler((math.radians(-54), 0.0, math.radians(12)), 'XYZ')
    pb["Thigh.L"].rotation_euler = Euler((math.radians(-28), 0.0, 0.0), 'XYZ')
    pb["Shin.L"].rotation_euler = Euler((math.radians(28), 0.0, 0.0), 'XYZ')
    pb["Thigh.R"].rotation_euler = Euler((math.radians(30), 0.0, 0.0), 'XYZ')
    pb["Shin.R"].rotation_euler = Euler((math.radians(18), 0.0, 0.0), 'XYZ')
    keyframe_all(20)
    set_visibility(neutral_eyes, True, frame=20)
    set_visibility(laugh_face, False, frame=20)
    set_visibility(hp_objs, False, frame=20)

    # --- Frame 30: Clean Neutral Stand ---
    bpy.context.scene.frame_set(30)
    reset_pose()
    pb["UpperArm.L"].rotation_euler = Euler((0.0, 0.0, math.radians(-20)), 'XYZ')
    pb["UpperArm.R"].rotation_euler = Euler((0.0, 0.0, math.radians(20)), 'XYZ')
    keyframe_all(30)
    set_visibility(neutral_eyes, True, frame=30)
    set_visibility(laugh_face, False, frame=30)
    set_visibility(hp_objs, False, frame=30)

    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 30
    bpy.context.scene.frame_set(1)


def setup_moody_cinema_lighting():
    """
    True photographic filmic lighting inspired directly by bus_lookdev_ref.jpg:
      - Directional cool rainy-daylight window key from camera-right (wraps soft across face & belly!)
      - Deep, moody shadow falloff (very low ambient so 3D volume & velvet texture shine!)
      - Warm subtle tungsten interior bounce from upper-left rear
      - Rich dark slate-blue studio backdrop so the warm golden character pops like a movie still!
    """
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'

    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    # Moody dark slate-blue rainy atmosphere world (NO flat washed-out white bounce!)
    world = bpy.data.worlds.new("CinemaMoodWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    mix = nt.nodes.new("ShaderNodeMixShader")
    lp = nt.nodes.new("ShaderNodeLightPath")
    bg_light = nt.nodes.new("ShaderNodeBackground")
    bg_cam = nt.nodes.new("ShaderNodeBackground")

    bg_light.inputs["Color"].default_value = (0.14, 0.18, 0.24, 1.0)
    bg_light.inputs["Strength"].default_value = 0.25
    bg_cam.inputs["Color"].default_value = (0.045, 0.055, 0.072, 1.0)  # deep moody blue-slate cinema backdrop
    bg_cam.inputs["Strength"].default_value = 1.0

    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bg_light.outputs["Background"], mix.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

    # Dark matte floor for realistic soft contact shadow
    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0, 0, 0))
    floor = bpy.context.active_object
    floor.name = "Studio_Floor"
    floor.is_shadow_catcher = True

    def add_area_light(name, loc, target, energy, size, color=(1.0, 1.0, 1.0), spread=math.radians(85)):
        ldata = bpy.data.lights.new(name=name, type='AREA')
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        if hasattr(ldata, "spread"):
            ldata.spread = spread
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        bpy.context.collection.objects.link(lobj)
        lobj.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        lobj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        return lobj

    # 1. Large Soft Rainy Window Key Light (properly exposed — NO highlight blowout!)
    add_area_light("Window_Key_Cool", (1.85, -1.35, 1.45), (0, -0.05, 0.62), energy=52.0, size=1.8, color=(0.86, 0.93, 1.0), spread=math.radians(78))
    # 2. Warm Bus-Interior Tungsten Back-Rim (from Upper-Left Rear)
    add_area_light("Interior_Warm_Rim", (-1.55, 1.30, 1.85), (0, 0, 0.65), energy=36.0, size=0.9, color=(1.0, 0.72, 0.36), spread=math.radians(65))
    # 3. Very subtle front fill so shadow side keeps deep cinematic contrast!
    add_area_light("Subtle_Fill", (-1.90, -1.50, 0.90), (0, 0, 0.50), energy=8.0, size=2.2, color=(0.75, 0.82, 0.95))

    cam_data = bpy.data.cameras.new("Studio_Camera")
    cam_obj = bpy.data.objects.new("Studio_Camera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj, floor


def render_view(cam_obj, floor, loc, target, filepath, lens=55.0, transparent=False, dof=True):
    scene = bpy.context.scene
    scene.render.film_transparent = transparent
    floor.hide_render = transparent
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam_obj.data.type = 'PERSP'
    cam_obj.data.lens = lens
    cam_obj.data.dof.use_dof = dof
    if dof:
        cam_obj.data.dof.focus_distance = direction.length
        cam_obj.data.dof.aperture_fstop = 2.8
    scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)


def main():
    clear_scene()
    body = assemble_and_remesh_body()
    paint_body_vertex_colors(body)
    body.data.materials.append(make_velvet_silicone_material())

    neutral_eyes = build_neutral_eyes()
    laugh_face = build_laughing_face()
    hp_objs = build_headphones()
    rig = build_rig_and_skin(body, neutral_eyes, laugh_face, hp_objs)
    apply_pose_keyframes(rig, neutral_eyes, laugh_face, hp_objs)
    cam_obj, floor = setup_moody_cinema_lighting()

    bpy.context.scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

    # Export clean rigged .glb
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    body.select_set(True)
    for e in neutral_eyes + hp_objs:
        e.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=GLB_PATH,
        export_format='GLB',
        use_selection=True,
        export_apply=False,
        export_skins=True,
        export_animations=True,
    )

    # 1. Cinema Close-up Bus-Mood Hero (Frame 1: Headphones + Hands on Belly + Moody Window Light!)
    bpy.context.scene.frame_set(1)
    render_view(
        cam_obj, floor,
        (-0.58, -1.28, 0.78), (0.02, -0.02, 0.68),
        os.path.join(RENDERS_DIR, "cinema_lookdev_closeup.png"),
        lens=52.0, transparent=False, dof=True
    )

    # 2. Full-body Cinema Laughing Pose (Frame 10) + Alpha Sticker
    bpy.context.scene.frame_set(10)
    render_view(
        cam_obj, floor,
        (-0.78, -2.15, 0.72), (0.0, -0.02, 0.50),
        os.path.join(RENDERS_DIR, "laughing_pose.png"),
        lens=62.0, transparent=False, dof=True
    )
    render_view(
        cam_obj, floor,
        (-0.78, -2.15, 0.72), (0.0, -0.02, 0.50),
        os.path.join(STICKERS_DIR, "naiwa_laughing_alpha.png"),
        lens=62.0, transparent=True, dof=False
    )

    # 3. Full-body Cinema Running Pose (Frame 20) + Alpha Sticker
    bpy.context.scene.frame_set(20)
    render_view(
        cam_obj, floor,
        (-1.18, -2.05, 0.68), (0.0, 0.0, 0.49),
        os.path.join(RENDERS_DIR, "running_pose.png"),
        lens=62.0, transparent=False, dof=True
    )
    render_view(
        cam_obj, floor,
        (-1.18, -2.05, 0.68), (0.0, 0.0, 0.49),
        os.path.join(STICKERS_DIR, "naiwa_running_alpha.png"),
        lens=62.0, transparent=True, dof=False
    )

    print("DONE CINEMA LOOKDEV v7!")


if __name__ == "__main__":
    main()
