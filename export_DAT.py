import bpy
import struct
import os
import io
import re


# EXPORT .DAT

class ChunkID:
#     HEADER      = 0x16 # DAT - 10h, 16d
    MODEL_NAME  = 0x36 # DAT - 36h, 54d
    ATTRIBUTE   = 0x0D # DAT - 0Dh, 12d PT2 uses 0Ch 12d ? Varies
    MODEL_COUNT = 0x03 # DAT - 15h, 21d # 3 for cars? (meaning unknown)
    VERTS       = 0x17 # DAT - 17h, 23d 
    UV          = 0x18 # DAT - 18h, 24d
    FACES       = 0x35 # DAT - 35h, 53d
    MATS        = 0x16 # DAT - 16h, 22d
    FACE_MAT    = 0x1A # DAT - 1Ah, 26d
    # add other chunk IDs as needed
    
class Chunk:
    def __init__(self, chunk_id, size, data, position):
        self.id = chunk_id
        self.size = size
        self.data = data
        self.position = position
        
        # optional attributes
        self.header = None
        self.model_name = None
        # add others if needed


# Data class
class Frankenthing:
    def __init__(self):
        self.modelName = ""
        self.vertices = []
        self.faces = []
        self.uvs = []  # Will hold flattened UVs in face corner order
        self.materialNames = []
        self.faceIds = []

    def print_structure(self):
        print(f"Model: {self.modelName}")
        print(f"Vertices ({len(self.vertices)}): {self.vertices[:3]} ...")
        print(f"Faces ({len(self.faces)}): {self.faces[:3]} ...")
        print(f"UVs ({len(self.mapVertices)}): {self.mapVertices[:3]} ...")
        print(f"Material Names ({len(self.materialNames)}): {self.materialNames}")
        print(f"Face IDs ({len(self.faceIds)}): {self.faceIds[:3]} ...")


def write_header(f):

        # Write header
        # Beginning of the file:
        # 00.00.00.12  00.00.00.08  00.00.FA.CE  00.00.00.02
        
        
        # Pack the integer
        f.write(struct.pack(">i", 18))    # 12h 18d
        f.write(struct.pack(">i", 8))     # 8d
        f.write(struct.pack(">i", 64206)) # FACE
        f.write(struct.pack(">i", 2))     # 2d

        # END of HEADER
        
def write_terminator(filepath):
    # Write null marker (8 null bytes)
    f.write(b"\x00" * 8)
    
            
# Export data back to binary format
def write_dat(models, f):
    
    print("Writing .DAT")
    
    # delete unused materials first
    delete_unused_materials()
    
    if not bpy.context.selected_objects:
        print("No models selected for export")
        return -1


    for model in models:
        print(f"Exporting: {model.modelName}")
        

        # --- model def chunk ---
        f.write(struct.pack(">i", ChunkID.MODEL_NAME)) # long 54d 36h
        
        # Write attribute/flags
        # attribute was 0b  13d
        f.write(struct.pack(">i", ChunkID.ATTRIBUTE))

        # Write count
        f.write(struct.pack(">H", ChunkID.MODEL_COUNT)) # 15

        # Write model name bytes
        # Calculate the size of the model name + null terminator
        # short_name = model.modelName[:10]
        short_name = clean_name(model.modelName)
        
        name_bytes = short_name.encode("utf-8")
        name_length = len(name_bytes) + 1  # +1 for null terminator
        print(f"- Model name: '{short_name}'")

        f.write(name_bytes)

        # Write null terminator
        f.write(b'\x00')
        
        # Calculate the size of this chunk 1 - FILENAME
        # DAT - 36h, 54d = model name and attributes

        # --- vertices -----------------------------------------
        # VERTS
        vert_count = len(model.vertices) # 8
        vertex_data_size = 4 + vert_count * 12  # size of vertex count + vertices
        f.write(struct.pack(">I", ChunkID.VERTS))  # DAT - 17h, 23d 
        f.write(struct.pack(">I", vertex_data_size ))
        f.write(struct.pack(">I", vert_count ))
                

        # Write vertices
        for v in model.vertices:
            # Verify the float values
            #print(f"v[0]: {v[0]}")
            #print(f"v[2]: {v[2]}")
            #print(f"v[1]: {v[1]}")
            
            # Swap axes if needed 0,1,2
            # print(v) # print vertices if needed
            f.write(struct.pack(">f", v[0])) # Big endian style
            f.write(struct.pack(">f", v[1]))
            f.write(struct.pack(">f", v[2]))


        # --- UVs ----------------------------------------------
        
        # Get Number of materials
        num_materials = len(model.materialNames)
        
        # Get chunk start position
        
        chunk_start_pos = f.tell()
        # Calculate the size of this chunk 3 - [texture coordinates] ID 24
        # DAT - 18h, 24d = texture coordinates
        
        #  4 bytes = number of coordinates
        #  X bytes = 2 floating point values for each coordinate

        # -- new
        
        # Check if there are materials
        if num_materials >0:
                
            # Saving the UVs
            if hasattr(model, "uvs"):
                uv_count = len(model.uvs)
                print(f"uv_count: {uv_count}")

                # Calculate size: 4 bytes for count + UV data size
                uv_size = 4 + (uv_count * 8)
                print(f"uv_size: {uv_size}")

                # Write UV chunk header
                f.write(struct.pack(">I", ChunkID.UV))  # Chunk ID for UVs

                # Write UV chunk size
                f.write(struct.pack(">I", uv_size))
                print(f"UV chunkID: {ChunkID.UV} uv_size: {uv_size} UV count: {uv_count}")

                # Write UV count
                f.write(struct.pack(">I", uv_count))
                print("UVs follow...")

                # Write UV data
                for uv in model.uvs:
                    # print(uv)
                    f.write(struct.pack('>f', uv[0]))  # U coordinate
                    f.write(struct.pack('>f', uv[1]))  # V coordinate
            else:
                print("No UVs found in model.")
 
        else:
            print("No materials found in model. Skipping UVs...")

            
            

        # The vertices are numbered from 0 upward.
        # Due to the use of 16-bit values, maximum vertices per model = 65,536.
        # No support for smoothing groups in data; unknown 3 bytes may relate to smoothing.

        # --- faces ---
        # DAT - 35h, 53d = faces
        # --- faces ---
        # Calculate the size of this chunk 4 - [faces] ID 53
        # DAT - 35h, 53d = faces

        # 4 bytes = number of faces
        # 9 bytes per face:
        #   2 bytes = 1st vertex
        #   2 bytes = 2nd vertex
        #   2 bytes = 3rd vertex
        #   3 bytes = unknown (possibly smoothing or other data)

        # The vertices are numbered from 1 upwards.
        # Vertices are stored as 16-bit unsigned integers.
        # No support for smoothing groups within the data structure; the 3 unknown bytes may relate to smoothing.


        
        # --- Begin writing faces chunk ---
        for i, face in enumerate(model.faces):
             #print(f"Face {i} indices: {face}")
             pass


        # Prepare list for valid faces
        valid_faces = []

        # Each face record is exactly 9 bytes
        face_record_size = 9
        # Number of faces is 4 bytes
        num_face_size = 4
        
        # When writing face indices for BRender:
        valid_faces = []

        # Loop to convert indices to 1-based and validate
        for i, face in enumerate(model.faces):
            # Convert to 1-based
            face_1based = [v + 1 for v in face]
            
            if any(v <= 0 for v in face_1based):
                print(f"!!! Face {i} has invalid indices: {face_1based}")
                continue
            v1, v2, v3 = face_1based
            if not (1 <= v1 <= len(model.vertices)):
                print(f"Invalid face index v1 at face {i}: {v1}")
                continue
            if not (1 <= v2 <= len(model.vertices)):
                print(f"Invalid face index v2 at face {i}: {v2}")
                continue
            if not (1 <= v3 <= len(model.vertices)):
                print(f"Invalid face index v3 at face {i}: {v3}")
                continue
            # Valid face with 1-based indices
            valid_faces.append(face_1based)

        # Now, compute size based on valid faces
        num_faces = len(valid_faces)
        
        # face data size = (num of face * 9 bytes ) + 4 bytes for num of faces
        face_data_size = (num_faces * face_record_size) + num_face_size 
        

        # Chunk size includes only face data size
        chunk_size = face_data_size

        # Remember position before writing header
        start_pos = f.tell()

        # Write chunk header
        f.write(struct.pack(">I", ChunkID.FACES)) 
        f.write(struct.pack(">I", chunk_size))
        f.write(struct.pack(">I", num_faces)) # number of faces
        
        print(f"Chunks! ID={ChunkID.FACES} size={chunk_size}")
        
        face_header_end_pos = f.tell()

        print(f"Valid faces: {len(valid_faces)}")
        # Write the face data
        # After filtering, write only valid_faces
        for face in valid_faces:

            v1, v2, v3 = face

            # print(f"Writing face: {face} {v1-1} {v2-1} {v3-1}")
            
            start_face_pos = f.tell()
                            
            # flipped face order 3,2,1
            f.write(struct.pack(">H", v1-1))
            f.write(struct.pack(">H", v2-1))
            f.write(struct.pack(">H", v3-1))
                            
            # Write uknown bytes
            # 3 bytes = unknown (Plaything uses 0.1.0)
            smoothing = 1
            
            #f.write(b'\x00\x01\x00')  # unknown bytes Otis us 0.2.0
            f.write(struct.pack(">BBB", 0, smoothing, 0))
            # f.write(struct.pack(">BBB", 128, 0, 0))
            
            end_face_pos = f.tell()
            #print(f"Wrote {end_face_pos - start_face_pos} bytes for one face")

        face_end_pos = f.tell()

        # total bytes written after header
        bytes_for_faces = face_end_pos - face_header_end_pos
        print(f"Bytes for faces: {bytes_for_faces}")
    
        

        # --- Materials List ---
        # Calculate the size of this chunk 4 - [material names] ID 22
        # DAT - 16h, 22d = material names
        # Export all material names

        # Again, check if there are materials
        if num_materials >0:

            # Now, check if we should write
            if hasattr(model, 'materialNames') and num_materials > 0:
                print("Writing material list chunk...")
                

                material_names = model.materialNames  # your list of material names
                # data_size = 0

                mat_size = 0
                clean_material_names = []
                # For each material name:
                for mat_name in material_names:
                    mat_name = clean_name(mat_name)
                    clean_material_names.append(mat_name)
                    
                    # include null terminator
                    mat_name_bytes = mat_name.encode("utf-8") + b"\0"
                    mat_size += len(mat_name_bytes) # length in bytes
                    
                print(f"Mat size: {mat_size}")
                # MAGIC NUMBER TIME
                if short_name.upper() == "STELLA.DAT":
                    mat_size = 67 # 67 for Stella
                    print(f"* * * MAGIC NUMBER {short_name} {mat_size}")
                    
                if short_name.upper() == "ZEE.DAT":
                    mat_size = 2 # 67 for Zee
                    print(f"* * * MAGIC NUMBER {short_name} {mat_size}")
                    
                if short_name.upper() == "SAWHEEL.DAT":
                    mat_size = 14 # 67 for Sawheel
                    print(f"* * * MAGIC NUMBER {short_name} {mat_size}")
                    
                    
                # Write the header and count
                f.write(struct.pack(">I", ChunkID.MATS)) # 16h, 22d
                f.write(struct.pack(">I", mat_size)) 
                f.write(struct.pack(">I", num_materials))
                print(f"material data_size: {mat_size}")


                # Write all material name bytes
                for mat_name in clean_material_names:
                    
                    # include null terminator
                    mat_name_bytes = mat_name.encode("utf-8") + b"\0"
                    f.write(mat_name_bytes)
                print(f"  {num_materials} materials, total size: {mat_size} bytes")
            else:
                print("!!! No materials to export.")
               

                                       
            if hasattr(model, 'faceIds'):
                print(f"faceIds attribute exists: {model.faceIds[:4]}...")
                if model.faceIds:
                    # process
                    pass
                else:
                    print('faceIds attribute is empty or None')
            else:
                print('model does not have faceIds attribute')
                

            # --- face material IDs ---
            # Calculate the size of this chunk 5 - [face materials] ID 26
            # DAT - 1Ah, 26d = face materials
            # --- Face Material IDs ---
            # Assign each face to a material index
            # --- face material IDs ---
            if hasattr(model, 'faceIds') and model.faceIds:
                
                
                fcount = len(model.faceIds)
                face_size = 4 + 4  + fcount * 2
                f.write(struct.pack(">I", ChunkID.FACE_MAT))  # face material chunk ID
                f.write(struct.pack(">I", face_size))
                f.write(struct.pack(">I", fcount))
                f.write(struct.pack(">I", 2))
                

                print(f"ChunkID.FACE_MAT: {ChunkID.FACE_MAT}")
                print(f"Face size: {face_size}") #36 *32
                print(f"Face count: {fcount}")
                print(f"{len(model.materialNames)}")
                mat_slot_count = len(model.materialNames)
                
                # The index is 1-based
                for face_IDs in model.faceIds:
                    face_IDs += 1
#                    if face_IDs == 0:
#                        face_IDs = mat_slot_count
                    if face_IDs > mat_slot_count:
                        face_IDs = 1

                    f.write(struct.pack(">H", face_IDs))
                print(f"{fcount} Face IDs")
            else:
                print("!!! No face IDs")
                pass


        else:
            print("No materials found in model. Skipping textures...")

        
        # Write null marker (8 null bytes)
        f.write(b"\x00" * 8)
        end_pos = f.tell()
        
        
        # END OF MODEL EXPORT
        # ----------------------------------------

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


        # Ensure the mesh has UV data
        
        # Extract UVs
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
                    # Store UV per vertex, overwrite if multiple UVs per vertex
                    uv_dict[vert_idx] = (uv.x, uv.y)

            # Store UVs in order matching vertices
            # Initialize model.uvs if not already
            if not hasattr(m, "uvs"):
                m.uvs = []

            print(f"Number of vertices: {len(mesh.vertices)}")
            print(f"Number of UVs collected: {len(uv_dict)}")
            print(f"UVs in order matching vertices:")

            # Create a list of UVs aligned with vertex indices
            m.uvs.clear()
            for v_idx in range(len(mesh.vertices)):
                if v_idx in uv_dict:
                    uv = uv_dict[v_idx]
                    print(f"Vertex {v_idx}: U={uv[0]}, V={uv[1]}")
                    m.uvs.append(uv)
                else:
                    # Default UV if missing
                    print(f"Vertex {v_idx}: UV missing, defaulting to (0.0, 0.0)")
                    m.uvs.append((0.0, 0.0))


        # --- add material names ---
        m.materialNames = []
        for slot in obj.material_slots:
            if slot.material:
                m.materialNames.append(slot.material.name)
        print(f"{obj.name} materials: {m.materialNames}")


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
                    
        print(f"{obj.name} face IDs: {m.faceIds}")


        # End of loop, append model
        v_num = len(m.vertices)
        f_num = len(m.faces)
        #uv_num = len(face_corner_uvs)
        #print(f"{obj.name} v:{v_num}, f:{f_num}, UVs:{uv_num}")
        models.append(m)
    return models

def clean_name(name):
    # Remove trailing dot and numbers, e.g., '.001'
    new_name = re.sub(r"\.\d+$", "", name)

    # send it back
    return new_name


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



def export_models(meshes, filepath):
    
    # Export selected meshes into the .DAT format.
    if len(meshes) == 0:
        print("No models")
        return

    # Convert meshes to models
    # Call get_models_from_meshes() once.

    models = get_models_from_meshes(meshes)

    # Write to file
    with open(filepath, "wb") as f:
        # Write header once
        write_header(f)
        # Write all models
        write_dat(models, f)


    
def get_meshes_from_selection():
    meshes = []
    for obj in bpy.context.selected_objects:
        meshes.append(obj)

    wh_str = "WHEEL"
    # sorted_obj = sorted(meshes, key=lambda obj: key=str.casefold(obj.name.find(wh_str)))
    sorted_obj = sorted(meshes, key=lambda obj: 
        str.casefold(obj.name).find('wheel'))

    # Print the sorted list
    for i, obj in enumerate(sorted_obj):
        # print(f"{i}: {obj.name}")
        pass
     
    # Return list with wheels last   
    print("Models sorted. Wheels last.")
    return sorted_obj
# ---


# Export

my_folder = "MY PATH TO MODELS FOLDER" 
myModel = "MYCARMA1CAR.DAT" # my Export car

export_path = os.path.join(myFolder, myModel)



# Usage:
meshes = get_meshes_from_selection()
export_models(meshes, export_path)
num_models = len(bpy.context.selected_objects)
print(f"{num_models} meshes selected for export.")
print(f"{myModel} exported!")


# -End of DAT Expoter

# WORKS, UVS SEEM TO BE BETTER - apart from top & bottom