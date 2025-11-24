import bpy
import struct
import os
import re
import numpy as np

# Export mat

# ------------------------------------------

# Data class
class Frankenthing:
    def __init__(self):
        self.modelName = ""
        self.vertices = []
        self.faces = []
        self.uvs = []
        self.materialNames = []
        self.faceIds = []



def get_meshes_from_selection():
    meshes = []
    for obj in bpy.context.selected_objects:
        if obj.type == "MESH":
            meshes.append(obj)
        else:
            print(f"{obj.name} rejected!")

    wh_str = "WHEEL"
    # sorted_obj = sorted(meshes, key=lambda obj: key=str.casefold(obj.name.find(wh_str)))
    sorted_obj = sorted(meshes, key=lambda obj: 
        str.casefold(obj.name).find('wheel'))

    # Print the sorted list
    for i, obj in enumerate(sorted_obj):
        # print(f"{i}: {obj.name}")
        pass
     
    # Return list with wheels last   
    #print("Models sorted. Wheels last.")
    return sorted_obj
# ---


def get_models_from_meshes(mesh_objects):
    
    # Convert Blender mesh objects into your custom model structures.
    models = []
    for obj in mesh_objects:
        m = Frankenthing()
        m.modelName = obj.name
        mesh = obj.data

        # Extract vertices
        m.vertices = [tuple(v.co) for v in mesh.vertices]
        
        # Extract faces
        m.faces = [list(p.vertices) for p in mesh.polygons]

        # Extract UVs
        
        # CORNER TO CORNER UVS
        # Ensure the mesh has UV data
#        if len(mesh.uv_layers) == 0:
#            print("No UV layers found.")
#        else:
#            # Prepare a list to store UVs in face corner order
#            face_corner_uvs = []
#            m.uvs = []

#            # Access the active UV layer
#            uv_layer = mesh.uv_layers.active

#            # Loop over each face
#            for face in mesh.polygons:
#                # Loop over each corner of the face
#                for loop_idx in face.loop_indices:
#                    uv = uv_layer.data[loop_idx].uv
#                    # Store UV as a tuple (u, v)
#                    face_corner_uvs.append((uv[0], uv[1]))
#                    m.uvs.append((uv[0], uv[1]))


        # Ensure the mesh has UV data
        if len(mesh.uv_layers) == 0:
            print("No UV layers found.")
        else:
            uv_layer = mesh.uv_layers.active.data
            uv_dict = {}
            
            # Map vertex index to UVs (considering shared vertices)
            for poly in mesh.polygons:
                for loop_idx in poly.loop_indices:
                    vert_idx = mesh.loops[loop_idx].vertex_index
                    uv = uv_layer[loop_idx].uv
                    # If multiple UVs per vertex are possible, 
                    # you might need to handle that
                    uv_dict[vert_idx] = (uv.x, uv.y)
            
            # Store UVs in order matching vertices
            m.uvs.clear()
            for v_idx in range(len(mesh.vertices)):
                if v_idx in uv_dict:
                    m.uvs.append(uv_dict[v_idx])
                else:
                    # Default UV if missing
                    m.uvs.append((0.0, 0.0))

            # Now, face_corner_uvs is ordered exactly as the face corners
            # print("UVs per face corner:", face_corner_uvs)

        # --- add material names ---
        m.materialNames = []
        for slot in obj.material_slots:
            if slot.material:
                m.materialNames.append(slot.material.name)
                print(slot.material.name)
        # print material names
         #print(f"{obj.name} materials: {m.materialNames}")


        # Ensure object has at least one material slot
        material_count = len(obj.material_slots)
        
        # --- add face IDs ---
        if hasattr(mesh, 'polygons'):
            for polygon in mesh.polygons:
                # Only add if the material index is valid
                if polygon.material_index < material_count:
                    m.faceIds.append(polygon.material_index)
                else:
                    # Handle invalid index, e.g., assign default value or skip
                    m.faceIds.append(0)  # or some default/error value
                    
        #print(f"{obj.name} face IDs: {m.faceIds}")


        # End of loop, append model
        v_num = len(m.vertices)
        f_num = len(m.faces)
        #uv_num = len(face_corner_uvs)
        #print(f"{obj.name} v:{v_num}, f:{f_num}, UVs:{uv_num}")
        models.append(m)
    return models
 
 # ------------------------------------------



def export_mat(mat_chunks, filepath):
    
    # Now write the consolidated file:
    with open(filepath, "wb") as f:
        
        # Beginning of the file:

        # 00.00.00.12  00.00.00.08  00.00.00.05  00.00.00.02
        
        # Write main header
        header_bytes = struct.pack('>4I', 0x12, 0x08, 0x05, 0x02)
        
        # Null marker at the end
        #null_bytes = struct.pack(">8B", 0,0,0,0,0,0,0,0)
        
        f.write(header_bytes)  # define header_bytes accordingly

        for chunk in mat_chunks:
            f.write(chunk)

    print(f"{filepath} done.")

# ---


def make_list_unique(lst):
    # unique list
    return list(set(lst))

def clean_name(name):
    # Remove trailing dot and numbers, e.g., '.001'
    new_name = re.sub(r"\.\d+$", "", name)

    # send it back
    return new_name


def get_materials_with_textures(obj):
    material_texture_map = {}
    # Iterate over all material slots
    for slot in obj.material_slots:
        if slot.material:
            material_name = slot.material.name
            textures = []

            # If using nodes, get textures connected to the material
            if slot.material.use_nodes:
                for node in slot.material.node_tree.nodes:
                    if node.type == "TEX_IMAGE" and node.image:
                        textures.append(node.image.name)
            else:
                # If not using nodes, you might want to handle other cases
                pass

            material_texture_map[material_name] = textures

    # Optionally, print or process the map
    # print(f"Materials and their textures: {material_texture_map}")

    return material_texture_map


   
def get_material(material_name):
    
    texture_name = material_name.replace(".MAT", ".PIX")
    texture_name = clean_name(texture_name)
    
    # Material attributes chunk
    attributes = bytearray()
    attributes += struct.pack(">I", 4)
    attributes += struct.pack(">I", 57)  #was 60 # size? placeholder? no idea
    
    # Additional parameters:
    colours = bytearray()
    
    # 4 bytes: colour RGBf (FF.FF.FF.FF)
    colours += struct.pack(">4B", 255,255,255,255) # Colour f

    # 4 bytes: ambient lighting (0,0,0,0)
    colours += struct.pack(">4B", 0,0,0,0)

    # 4 bytes: directional lighting (3F.64.0.0)
    colours += struct.pack(">4B", 63, 64, 0, 0)

    # 4 bytes: specular lighting (00.00.00.00)
    colours += struct.pack(">4B", 0, 0, 0, 0)

    # 4 bytes: specular power (41.F0.00.00)
    colours += struct.pack(">4B", 65, 240, 0, 0)

    # 4 bytes: flags (00.00.00.21)
    flags_bytes = bytearray()
    flags_bytes += struct.pack(">4B", 0, 5, 63, 128)

    # Counts or other info
    counts = bytearray()
    counts += struct.pack('>I', 0)

    matrix_bytes = bytearray()
    matrix_bytes += struct.pack(">12B", 0, 0, 0, 0,0,0,0,0,0,0,63,128)

    # 4 bytes: unknown (0A.1F.00.00)
    unknown_bytes = bytearray()
    unknown_bytes += struct.pack(">12B", 0, 0, 0, 0,0,0,0,0,0,0,0,63)

    # Material name + null terminator
    name_bytes = material_name.encode("ascii") + b"\0"
    
    name_length = len(name_bytes)
    # print(f"{material_name} {name_length} {hex(name_length)}")

    mat_name_bytes = bytearray()
    mat_name_bytes += struct.pack(">2I", 28, name_length-2)
    

    texture_bytes = texture_name.encode("ascii") + b"\0"
    
    texname_length = len(texture_bytes)
    # print(f"{texture_name} {texname_length} {hex(texname_length)}")
    
    tex_name_bytes = bytearray()
    tex_name_bytes += struct.pack(">2I", 31, texname_length-1)
    
    # Colour name palette table
    col_pal_name = "DRRENDER.TAB"
    
    # Material name + null terminator
    col_pal_bytes = bytearray()
    col_pal_bytes += col_pal_name.encode("ascii") + b"\0"
    
    null_bytes = bytearray()
    null_bytes += struct.pack(">8B", 0,0,0,0,0,0,0,0)

    # Assemble full data
    mat_data = [
        # header +
        attributes +
        colours +
        flags_bytes +
        matrix_bytes +
        unknown_bytes +
        name_bytes +
        mat_name_bytes +
        texture_bytes +
        tex_name_bytes + 
        col_pal_bytes +
        null_bytes # null terminator
    ]

    return mat_data

#---


def delete_unused_materials():
    for mat in bpy.data.materials:
        # Check if the material is used by any object
        used = False
        for obj in bpy.data.objects:
            if obj.type == 'MESH':
                for slot in obj.material_slots:
                    if slot.material == mat:
                        used = True
                        break
            if used:
                break
        if not used:
            print(f"Deleting unused material: {mat.name}")
            bpy.data.materials.remove(mat)

#---

def export_materials(mat_chunks, filepath):
    
    # Write to file
    with open(filepath, "wb") as f:
        
        # Beginning of the file:

        # 00.00.00.12  00.00.00.08  00.00.00.05  00.00.00.02
        
        # Write main header
        header_bytes = struct.pack('>4I', 0x12, 0x08, 0x05, 0x02)
        
        
        f.write(header_bytes)  # define header_bytes accordingly

        for chunk in mat_chunks:
            f.write(chunk)

    print(f"{filepath} done.")


def get_material_chunks(meshes):
    
    # Convert meshes to models
    # Call get_models_from_meshes() once.
    models = get_models_from_meshes(meshes)

    processed_materials = set()
    
    for model in models:
        # Now, check if we should write
        if hasattr(model, "materialNames"):
            print("Writing materials...")
            
            material_names = model.materialNames  # your list of material names

            # For each material name:
            for mat_name in material_names:
                mat_name_upper = mat_name.upper()
                if mat_name_upper not in processed_materials:
                    print(f"Material: {mat_name_upper}")
                    
                    # Process the material
                    mat = get_material(mat_name_upper)
                    mat_chunks.extend(mat)
                    
                    # Mark as processed
                    processed_materials.add(mat_name_upper)
                
    return mat_chunks

# Export
mat_folder = "MY PATH TO MATERIALS FOLDER"
mat_name = "MYCARMA1CAR.MAT" # my Export material(s)

mat_export_path = os.path.join(mat_folder, mat_name)


# Delete unused materials first
delete_unused_materials()



# Collect all chunks into a single list
mat_chunks = []
num_materials = 0

# all_textures = []
all_textures = set()


# Get selected objects
meshes = get_meshes_from_selection()


# Usage:
materials = get_material_chunks(meshes)
print(f"{len(materials)} materials")

export_materials(materials, mat_export_path)


## End of export MAT
