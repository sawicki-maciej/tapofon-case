"""Optional studio views of the R1 meshes, rendered in Blender 4.5.18."""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from export import PARTS, source

MM = 0.001  # The R1 meshes use mm and the Cycles scene uses metres.
HALF_X, HALF_Y = 95, 93  # Half the X and Y spans of 01 and 02.
SEAM = 75  # Height to the mating plane of each shell in its print orientation.
SLOPE_MID = 26.5  # 02 outer display rim midpoint from the top and front planes.
CENTER = Vector((0, SLOPE_MID - HALF_Y, 2 * SEAM - SLOPE_MID)) * MM
FRONT = Matrix.Translation(CENTER) @ Matrix.Rotation(math.pi / 4, 4, "X")  # 02 incline.
RING_R, FLANGE_H = 36, 1.6  # Radius and height of the outer step on 03.
SCREW_Y, SCREW_Z = 29, 81.5  # Bore centres in 01 relative to the base centre.
Color = tuple[float, float, float]
Material = bpy.types.Material
Node = bpy.types.ShaderNode
Object = bpy.types.Object


def offset(x: float, y: float, z: float) -> Matrix:
    return Matrix.Translation(Vector((x, y, z)) * MM)


def surface(name: str, rgb: Color, roughness: float, metal: float = 0) -> Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    for key, value in {
        "Base Color": (*rgb, 1),
        "Roughness": roughness,
        "Metallic": metal,
    }.items():
        shader.inputs[key].default_value = value
    return mat


def filament(wood: bool) -> Material:
    """A colour shift between passes plus 0.20 mm ridges along local print Z."""
    mat = surface("Wood PLA" if wood else "White PETG", (1, 1, 1), 0.59 if wood else 0.085)
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    shader = nodes["Principled BSDF"]
    shader.inputs["IOR"].default_value = 1.49 if wood else 1.56
    shader.inputs["Coat Weight"].default_value = 0 if wood else 0.56
    shader.inputs["Coat Roughness"].default_value = 0.024
    local = nodes.new("ShaderNodeTexCoord").outputs["Object"]

    def noise(scale: tuple[float, float, float], detail: float) -> Node:
        vector = nodes.new("ShaderNodeVectorMath")
        vector.operation = "MULTIPLY"
        link(local, vector.inputs[0])
        vector.inputs[1].default_value = scale
        tex = nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 1
        tex.inputs["Detail"].default_value = detail
        link(vector.outputs[0], tex.inputs["Vector"])
        return tex

    grain = noise((21, 21, 225), 3.5)
    flow = noise((8, 8, 2150), 2)
    variation = nodes.new("ShaderNodeMixRGB")
    variation.inputs[0].default_value = 0.45
    link(grain.outputs["Fac"], variation.inputs[1])
    link(flow.outputs["Fac"], variation.inputs[2])
    tone = nodes.new("ShaderNodeValToRGB")
    endpoints = tone.color_ramp.elements
    endpoints[0].position, endpoints[1].position = 0.25, 0.75
    endpoints[0].color = (0.19, 0.071, 0.021, 1) if wood else (0.77, 0.77, 0.76, 1)
    endpoints[1].color = (0.61, 0.307, 0.131, 1) if wood else (0.85, 0.85, 0.84, 1)
    link(variation.outputs[0], tone.inputs["Fac"])
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 2
    ao.inputs["Distance"].default_value = 1.8 * MM
    link(tone.outputs[0], ao.inputs["Color"])
    link(ao.outputs["Color"], shader.inputs["Base Color"])

    # Perturb just the shading normals. The reference mesh stays intact.
    xyz = nodes.new("ShaderNodeSeparateXYZ")
    link(local, xyz.inputs[0])
    phase = nodes.new("ShaderNodeMath")
    phase.operation = "MULTIPLY"
    phase.inputs[1].default_value = math.tau / (0.2 * MM)
    link(xyz.outputs["Z"], phase.inputs[0])
    ridges = nodes.new("ShaderNodeMath")
    ridges.operation = "SINE"
    link(phase.outputs[0], ridges.inputs[0])
    dust = noise((6500, 6500, 6500), 2)
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = MM * (0.021 if wood else 0.006)
    link(dust.outputs[0], bump.inputs["Height"])
    lines = nodes.new("ShaderNodeBump")
    lines.inputs["Distance"].default_value = MM * (0.006 if wood else 0.004)
    link(bump.outputs["Normal"], lines.inputs["Normal"])
    link(ridges.outputs[0], lines.inputs["Height"])
    link(lines.outputs["Normal"], shader.inputs["Normal"])
    return mat


def finish(obj: Object, material: Material, angle: float = 25) -> None:
    obj.data.materials.append(material)
    obj.data.shade_smooth()
    obj.data.set_sharp_from_angle(angle=math.radians(angle))


def enclosure(plastic: Material) -> None:
    # Centre the lower shell, flip 02 and seat 03 with the collar facing in.
    flip = Matrix.Rotation(math.pi, 4, "X")
    placements = (
        offset(-HALF_X, -HALF_Y, 0),
        offset(-HALF_X, HALF_Y, 2 * SEAM) @ flip,
        FRONT @ flip @ offset(-RING_R, -RING_R, -FLANGE_H),
    )
    # For the intersection check only, separate touching surfaces by 1 µm.
    # This avoids coplanar contact at Z=75 and under the flange.
    up = Vector((0, 0, 0.001))
    gaps = (Vector((0, 0, 0)), up, up + FRONT.to_3x3() @ up)
    surfaces: list[BVHTree] = []
    for index, place in enumerate(placements):
        ref = source(index + 1)
        mesh = bpy.data.meshes.new(PARTS[index])
        points = [Vector(p) * MM for p in ref.vertices]
        mesh.from_pydata(points, [], ref.faces)
        check_mm = [place @ point / MM + gaps[index] for point in points]
        tree = BVHTree.FromPolygons(check_mm, ref.faces, all_triangles=True)
        for previous, other in enumerate(surfaces):
            if tree.overlap(other):
                raise ValueError(f"Check placement of {PARTS[index]} and {PARTS[previous]}")
        surfaces.append(tree)
        mesh.update()
        obj = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.matrix_world = place
        finish(obj, plastic)


def prop(
    frame: Matrix,
    name: str,
    mat: Material,
    radius: float,
    bottom: float,
    top: float,
    edge: float = 0,
    sides: int = 160,
) -> Object:
    """Small visual stand-ins for hardware, excluded from print exports."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=sides, radius=MM * radius, depth=MM * (top - bottom)
    )
    obj = bpy.context.object
    obj.name = name
    obj.matrix_world = frame @ offset(0, 0, (bottom + top) / 2)
    finish(obj, mat, 20)
    if edge:
        bevel = obj.modifiers.new("Edge", "BEVEL")
        bevel.width = edge * MM
        bevel.segments = 6
        bevel.harden_normals = True
    return obj


def lit(color: int, gain: float = 1.8) -> Material:
    """Convert a panel RGB565 colour into an emissive surface."""
    values = (color >> 11) / 31, ((color >> 5) & 63) / 63, (color & 31) / 31
    mat = surface(f"Display {color:04X}", (0.003, 0.004, 0.005), 0.12)
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Emission Color"].default_value = tuple(c**2.2 for c in values) + (1,)
    shader.inputs["Emission Strength"].default_value = gain
    return mat


def display() -> None:
    crown = surface("Crown", (0.012, 0.014, 0.019), 0.30)
    black = surface("Rim", (0.004, 0.005, 0.006), 0.25)
    glass = surface("Acrylic", (0.002, 0.0025, 0.003), 0.107)
    # Elecrow reference envelope in the print's bore. Depth is illustrative.
    prop(FRONT, "Back plate", black, 30, -10, -5.8, 0.4)
    prop(FRONT, "Hub", crown, 28.3, -6.2, -1.1, 0.5)
    prop(FRONT, "Rotary grip", crown, 27, -1.3, 14.8, 0.52)
    prop(FRONT, "Lens", glass, 25.55, 14.31, 14.81, 0.17)
    # Recreate the 360 px ready screen with Blender's built-in typeface.
    pitch = 36.936 / 360
    face = lit(0x0925, 1.25)
    prop(FRONT, "LCD", face, 180 * pitch, 14.81, 14.82)
    prop(FRONT, "Arc", lit(0x442F), 174 * pitch, 14.82, 14.83)
    prop(FRONT, "Centre", face, 168 * pitch, 14.83, 14.84)
    for body, y, width, color in (
        ("T A P O F O N", 81, 164, 0xFCA9),
        ("Przyłóż kartę", 191, 230, 0xFF39),
    ):
        text = bpy.data.curves.new(body, "FONT")
        text.body = body.replace("ę", "e\u0328")
        text.align_x = "CENTER"
        text.space_character = 1.08
        # Bfont triangulates the precomposed ę incorrectly. Draw its tail separately.
        if body.endswith("ę"):
            text.body_format[-2].kerning = -30
        text.materials.append(lit(color))
        obj = bpy.data.objects.new(body, text)
        bpy.context.collection.objects.link(obj)
        bpy.context.view_layer.update()
        scale = width * pitch * MM / obj.dimensions.x
        obj.matrix_world = FRONT @ offset(0, (180 - y) * pitch, 14.85) @ Matrix.Scale(scale, 4)


def fasteners() -> None:
    steel = surface("Brushed steel", (0.38, 0.42, 0.46), 0.31, 0.95)
    recess = surface("Drive", (0.009, 0.009, 0.012), 0.36, 0.6)
    for side in (-1, 1):
        for y in (-SCREW_Y, SCREW_Y):
            head = offset(HALF_X * side, y, SCREW_Z) @ Matrix.Rotation(side * math.pi / 2, 4, "Y")
            prop(head, "M3", steel, 2.85, 0, 1.72, 0.78)
            prop(head, "Hex", recess, 1.16, 1.71, 1.73, 0, 6)


def studio(scene: bpy.types.Scene) -> None:
    bpy.ops.mesh.primitive_plane_add(size=10)
    ground = bpy.context.object
    ground.name = "Sweep"
    stone = surface("Stone", (0.16, 0.147, 0.13), 0.78)
    ground.data.materials.append(stone)
    nodes = stone.node_tree.nodes
    link = stone.node_tree.links.new
    pores = nodes.new("ShaderNodeTexNoise")
    pores.inputs["Scale"].default_value = 1200
    pores.inputs["Detail"].default_value = 2
    link(nodes.new("ShaderNodeTexCoord").outputs["Object"], pores.inputs[0])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.23 * MM
    link(pores.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], nodes["Principled BSDF"].inputs["Normal"])
    tone = nodes.new("ShaderNodeValToRGB")
    tone.color_ramp.elements[0].color = (0.078, 0.059, 0.046, 1)
    tone.color_ramp.elements[1].color = (0.214, 0.184, 0.153, 1)
    link(pores.outputs[0], tone.inputs["Fac"])
    link(tone.outputs[0], nodes["Principled BSDF"].inputs["Base Color"])
    scene.world = bpy.data.worlds.new("Ambient")
    scene.world.color = (0.065, 0.08, 0.105)
    focus = Vector((0, 0, 73)) * MM

    def area(name: str, xyz: Color, width: float, height: float, watts: float, tint: Color) -> None:
        lamp = bpy.data.lights.new(name, "AREA")
        lamp.shape = "RECTANGLE"
        lamp.size, lamp.size_y = width * MM, height * MM
        lamp.energy, lamp.color = watts, tint
        obj = bpy.data.objects.new(name, lamp)
        bpy.context.collection.objects.link(obj)
        obj.location = Vector(xyz) * MM
        obj.rotation_euler = (focus - obj.location).to_track_quat("-Z", "Y").to_euler()

    area("Key", (-465, -108, 332), 178, 354, 5.2, (1.0, 0.93, 0.86))
    area("Fill", (10, -465, 230), 135, 340, 0.98, (0.84, 0.93, 1))
    area("Strip", (255, 465, 360), 170, 395, 2.45, (0.93, 0.965, 1))
    area("Edge", (-268, -202, 510), 62, 235, 1.25, (1.0, 0.96, 0.88))
    area("Reflection", (314, -198, 360), 14, 280, 0.58, (1.0, 0.975, 0.93))
    area("Glass", (-303, -313, 510), 48, 205, 0.18, (0.87, 0.94, 1))
    camera = bpy.data.cameras.new("Product")
    camera.lens = 75
    camera.clip_start = 0.01
    camera.dof.use_dof = True
    camera.dof.aperture_fstop = 32
    camera.dof.aperture_blades = 9
    scene.camera = obj = bpy.data.objects.new("Camera", camera)
    bpy.context.collection.objects.link(obj)
    direction = Vector((0.47, -0.84, 0.64)).normalized()
    obj.location = focus + 0.632 * direction
    obj.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    camera.dof.focus_distance = 0.568


def main(args: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("finish", choices=["petg", "wood"])
    parser.add_argument("--draft", action="store_true")
    options = parser.parse_args(args)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4 if options.draft else 10
    scene.cycles.max_bounces = 5
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.seed = 27
    scene.render.resolution_x = 800 if options.draft else 1600
    scene.render.resolution_y = scene.render.resolution_x * 3 // 4
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 97
    scene.render.use_stamp = False
    output = ROOT / "build" / ("previews" if options.draft else "renders")
    output.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(output / f"tapofon-{options.finish}.jpg")
    enclosure(filament(options.finish == "wood"))
    display()
    fasteners()
    studio(scene)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1 :])
