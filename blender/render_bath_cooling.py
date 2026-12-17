"""Build and render the hot and cold bath scene of Figure 11 from the chip model.

Run from the repository root with Blender's Python module installed:

    python blender/render_bath_cooling.py --out build/bath_cooling.png
    python blender/render_bath_cooling.py --save-scene blender/bath_cooling.blend
"""

import argparse
from pathlib import Path

import bpy  # isort: skip  # must come first: it provides bmesh and mathutils
import bmesh
import cv2
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.kdtree import KDTree

MODEL = Path(__file__).resolve().parent / "SNAIL_Chip_3D.blend"
HOT = np.array([1.0, 0.17, 0.02])
COLD = np.array([0.03, 0.27, 1.0])
CHIP_UM = (10000, 5000)

# Figure 3 is 3040 px wide and shows the CAM_01_Overview view scaled by VIEW_SCALE
# with its corner at VIEW_ORIGIN. The render covers CROP (x, y, width, height).
VIEW_SCALE = 1.0885
VIEW_ORIGIN = (510.2, 217.3)
CROP = (440, 480, 2240, 760)

# Vertex counts that identify the traces inside the joined Nb_traces mesh.
MODE_A, MODE_B, FEEDLINE = 608, 788, 188


def match_figure3(scene, scale):
    """Keep the Figure 3 camera pose and change only the crop window."""
    x, y, width, height = CROP
    camera = scene.camera
    window = width / VIEW_SCALE
    camera.data.lens *= 1920 / window
    camera.data.shift_x = ((x + width / 2 - VIEW_ORIGIN[0]) / VIEW_SCALE - 960) / window
    camera.data.shift_y = -((y + height / 2 - VIEW_ORIGIN[1]) / VIEW_SCALE - 540) / window
    scene.render.resolution_x = int(width * scale)
    scene.render.resolution_y = int(height * scale)
    scene.render.resolution_percentage = 100
    bpy.context.view_layer.update()


def figure3_pixel(scene, point):
    """Position of a chip coordinate, in micrometres, in Figure 3 pixels."""
    view = world_to_camera_view(scene, scene.camera, Vector(point))
    return CROP[0] + view.x * CROP[2], CROP[1] + (1 - view.y) * CROP[3]


def centre_lines(mesh):
    """Centre line of each separate trace, keyed by its number of vertices."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    seen, lines = set(), {}
    for start in bm.verts:
        if start.index in seen:
            continue
        stack, island = [start], []
        seen.add(start.index)
        while stack:
            vertex = stack.pop()
            island.append(vertex.index)
            for edge in vertex.link_edges:
                other = edge.other_vert(vertex)
                if other.index not in seen:
                    seen.add(other.index)
                    stack.append(other)
        if len(island) in (MODE_A, MODE_B, FEEDLINE):
            points = np.array([bm.verts[i].co[:2] for i in sorted(island)])
            lines.setdefault(len(island), points.reshape(-1, 4, 2).mean(1))
    bm.free()
    return lines


def resample(points, step=6):
    """Points at equal spacing, in micrometres, along a line."""
    length = np.r_[0, np.cumsum(np.hypot(*np.diff(points, axis=0).T))]
    at = np.arange(0, length[-1], step)
    return np.c_[np.interp(at, length, points[:, 0]), np.interp(at, length, points[:, 1])]


def glow_material(name):
    """Emission from the vertex colors, darker at the rim and paler at the core."""
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, link = material.node_tree.nodes, material.node_tree.links.new
    nodes.clear()
    color = nodes.new("ShaderNodeVertexColor")
    color.layer_name = "glow"
    rim = nodes.new("ShaderNodeLayerWeight")
    rim.inputs[0].default_value = 0.5
    facing = nodes.new("ShaderNodeMath")
    facing.operation = "SUBTRACT"
    facing.inputs[0].default_value = 1
    link(rim.outputs["Facing"], facing.inputs[1])
    strength = nodes.new("ShaderNodeMapRange")
    strength.inputs["To Min"].default_value = 0.35
    strength.inputs["To Max"].default_value = 1.25
    link(facing.outputs[0], strength.inputs[0])
    power = nodes.new("ShaderNodeMath")
    power.operation = "POWER"
    power.inputs[1].default_value = 7
    link(facing.outputs[0], power.inputs[0])
    core = nodes.new("ShaderNodeMath")
    core.operation = "MULTIPLY"
    core.inputs[1].default_value = 0.38
    link(power.outputs[0], core.inputs[0])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[7].default_value = (1, 0.95, 0.9, 1)
    link(core.outputs[0], mix.inputs[0])
    link(color.outputs[0], mix.inputs[6])
    emission = nodes.new("ShaderNodeEmission")
    link(mix.outputs[2], emission.inputs[0])
    link(strength.outputs[0], emission.inputs[1])
    surface = nodes.new("ShaderNodeBsdfPrincipled")
    surface.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1)
    surface.inputs["Roughness"].default_value = 0.25
    add = nodes.new("ShaderNodeAddShader")
    link(emission.outputs[0], add.inputs[0])
    link(surface.outputs[0], add.inputs[1])
    link(add.outputs[0], nodes.new("ShaderNodeOutputMaterial").inputs[0])
    return material


def tube(scene, name, points, colors, radius, height=14):
    """Glowing tube along a trace, with one color per point."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    ones = np.ones(len(points))
    spline.points.foreach_set("co", np.c_[points, height * ones, ones].ravel().astype("f4"))
    curve.bevel_depth = radius
    curve.bevel_resolution = 6
    curve.use_fill_caps = True
    source = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(source)
    graph = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(source.evaluated_get(graph))
    bpy.data.objects.remove(source)
    scene.collection.objects.link(bpy.data.objects.new(name, mesh))

    tree = KDTree(len(points))
    for i, (x, y) in enumerate(points):
        tree.insert((x, y, 0), i)
    tree.balance()
    nearest = [tree.find((v.co.x, v.co.y, 0))[1] for v in mesh.vertices]
    rgba = np.ones((len(nearest), 4))
    rgba[:, :3] = colors[nearest]
    mesh.color_attributes.new("glow", "FLOAT_COLOR", "POINT").data.foreach_set("color", rgba.ravel())
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    mesh.materials.clear()
    mesh.materials.append(glow_material(name))


def halo_image(mode_a, mode_b, emission, width=1000):
    """Soft light on the chip that falls off with distance from each trace."""
    um = CHIP_UM[0] / width

    def distance(points):
        mask = np.full((width // 2, width), 255, np.uint8)
        pixels = np.c_[(points[:, 0] + CHIP_UM[0] / 2) / um, (points[:, 1] + CHIP_UM[1] / 2) / um]
        cv2.polylines(mask, [np.round(pixels * 16).astype(np.int32)], False, 0, 1, cv2.LINE_8, 4)
        return cv2.distanceTransform(mask, cv2.DIST_L2, 5) * um

    def halo(points):
        d = distance(points)
        return (0.50 * np.exp(-d / 60) + 0.22 * np.exp(-(d / 260) ** 2))[..., None]

    light = 0.75 * halo(mode_a) * HOT + 0.80 * halo(mode_b) * COLD
    light += 0.27 * np.exp(-distance(emission) / 60)[..., None] * COLD
    rgba = np.dstack([light, np.ones(light.shape[:2])]).astype("f4")
    image = bpy.data.images.new("halo", width, width // 2, float_buffer=True, is_data=True)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def add_halo(material, image):
    """Add the halo image, mapped over the chip, to an existing material."""
    nodes, link = material.node_tree.nodes, material.node_tree.links.new
    geometry = nodes.new("ShaderNodeNewGeometry")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1 / CHIP_UM[0], 1 / CHIP_UM[1], 1)
    mapping.inputs["Location"].default_value = (0.5, 0.5, 0)
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    texture.extension = "CLIP"
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs[1].default_value = 0.55
    add = nodes.new("ShaderNodeAddShader")
    output = next(n for n in nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    surface = output.inputs[0].links[0].from_socket
    link(geometry.outputs["Position"], mapping.inputs[0])
    link(mapping.outputs[0], texture.inputs[0])
    link(texture.outputs[0], emission.inputs[0])
    link(surface, add.inputs[0])
    link(emission.outputs[0], add.inputs[1])
    link(add.outputs[0], output.inputs[0])


def light_scene(scene):
    """Dim the studio lights and add a broad reflection so the glow stands out."""
    for name, factor in (("Softbox_top", 0.15), ("Softbox_back", 0.05), ("Kicker_front", 0.35),
                         ("Strip_cool_left", 0.10), ("Strip_warm_right", 0.05)):
        for node in bpy.data.materials[f"{name}_emit"].node_tree.nodes:
            if node.type == "EMISSION":
                node.inputs["Strength"].default_value *= factor
                node.inputs["Color"].default_value = (1, 1, 1, 1)
    for node in bpy.data.materials["Nb_film"].node_tree.nodes:
        if node.type == "BSDF_PRINCIPLED":
            node.inputs["Roughness"].default_value = 0.38
    light = bpy.data.lights.new("sheen", "AREA")
    light.size = 13000
    light.energy = 5e7
    sheen = bpy.data.objects.new("sheen", light)
    sheen.location = (0, 15500, 10500)
    sheen.rotation_euler = (Vector((0, 900, 0)) - sheen.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sheen)


def build(scale, samples):
    """Load the chip model and turn it into the Figure 11 scene."""
    bpy.ops.wm.open_mainfile(filepath=str(MODEL), use_scripts=False)
    scene = bpy.context.scene
    match_figure3(scene, scale)

    lines = centre_lines(bpy.data.objects["Nb_traces"].data)
    mode_a, mode_b, feedline = lines[MODE_A], lines[MODE_B], lines[FEEDLINE]
    if mode_a[0, 0] > mode_a[-1, 0]:
        mode_a = mode_a[::-1]
    if mode_b[0, 0] < mode_b[-1, 0]:
        mode_b = mode_b[::-1]  # both modes now start at the qubit
    mode_a, mode_b = resample(mode_a), resample(mode_b)
    emission = np.c_[np.full(300, feedline[feedline[:, 1] > 1000][:, 0].mean()),
                     np.linspace(-330, 1760, 300)]
    bridge = np.linspace(mode_a[0], mode_b[0], 60)
    u = np.linspace(0, 1, 60)[:, None]
    blend = u * u * (3 - 2 * u)
    transfer = HOT * (1 - blend) + COLD * blend + np.array([1, 0.8, 0.9]) * blend * (1 - blend)

    tube(scene, "mode_a", mode_a, np.tile(HOT, (len(mode_a), 1)), 13)
    tube(scene, "mode_b", mode_b, np.tile(COLD, (len(mode_b), 1)), 13)
    tube(scene, "conversion", bridge, 1.05 * transfer, 9, height=26)
    tube(scene, "emission", emission, np.linspace(0.85, 0.6, 300)[:, None] * COLD, 10)
    halo = halo_image(mode_a, mode_b, emission)
    for name in ("Nb_film", "Si_wafer"):
        add_halo(bpy.data.materials[name], halo)
    light_scene(scene)

    scene.render.film_transparent = True
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.adaptive_threshold = 0.01
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    return scene


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, help="render to this PNG file")
    parser.add_argument("--save-scene", type=Path, help="save the finished scene as a .blend file")
    parser.add_argument("--scale", type=float, default=2, help="pixels per Figure 3 pixel (default: 2)")
    parser.add_argument("--samples", type=int, default=80, help="Cycles samples (default: 80)")
    args = parser.parse_args()
    if not (args.out or args.save_scene):
        parser.error("give --out, --save-scene or both")
    scene = build(args.scale, args.samples)
    if args.save_scene:
        bpy.ops.wm.save_as_mainfile(filepath=str(args.save_scene.resolve()), copy=True, compress=True)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(args.out.resolve())
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
