import bpy
import os
import re
import struct

# EXPORT ACT

debug = []

# Chunk IDs
CHUNK_ACTOR_NAME     = 0x23 # 23h 35d
CHUNK_TRANSFORM      = 0x2B # 2Bh 43d
CHUNK_TRANSFORM_SIZE = 0x30 # 30h 48h
CHUNK_UNKNOWN        = 0x25 # 25h 37d
CHUNK_HIERARCHY      = 0x29 # 29h 41d
CHUNK_ACTOR_MODEL    = 0x36 # 36h 54d

class Actor:
    def __init__(self, i, type_1, render_style, name, 
                attribute_size, parent, chunk_transform, 
                size, transform, chunk_actor_name, empty_bytes, 
                dat, model_name_len, model_name, bl_name):
        self.i = i
        self.type_1 = type_1
        self.render_style = render_style
        self.name = name
        self.attribute_size = attribute_size
        self.parent = parent
        self.chunk_transform = chunk_transform
        self.size = size
        self.transform = transform
        self.chunk_actor_name = chunk_actor_name
        self.empty_bytes = empty_bytes
        self.dat = dat
        self.model_name_len = model_name_len
        self.model_name = model_name
        self.bl_name = bl_name
        
    def __repr__(self):
        return (
            f"Actor(i={self.i}, type_1={self.type_1}, render_style={self.render_style}, "
            f"name='{self.name}', attribute_size={self.attribute_size}, parent={self.parent}, "
            f"chunk_transform={self.chunk_transform}, size={self.size}, transform={self.transform}, "
            f"chunk_actor_name={self.chunk_actor_name}, empty_bytes={self.empty_bytes}, "
            f"dat={self.dat}, model_name_len={self.model_name_len}, "
            f"model_name='{self.model_name}', bl_name='{self.bl_name}')"
            )


def unstruct(fmt, value, var_name):
    """
    Write binary data to file and log info.
    
    Parameters:
    - var_name: string name of the variable
    - value: the value to pack and write
    - fmt: struct format string (e.g., '>I', '>B')
    """
    packed_bytes = struct.pack(fmt, value)
    
    debug.append({
    'name': var_name,
    'value': value,
    'bytes': packed_bytes
     })

# --------------------------------------------------------------
def remove_BOM(text):
  # Replace that Byte Order Marker (BOM)
  return re.sub(u"\ufeff", "", text, flags=re.UNICODE)

# --------------------------------------------------------------
def file_write(s, pathname):
  
  s = remove_BOM(s)

  mode = "w"
  # "w" is over write
  # "a" is append
  with open(pathname, mode, encoding="utf-8") as f:
    f.write(s)

# --------------------------------------------------------------

# Define a function to determine sort priority
def sort_priority(obj):
    name = obj.name.upper()
    if "WHEEL" in name or "PIVOT" in name:
        return 1  # Lower priority
    else:
        return 0  # Higher priority
    

def custom_sort(obj):
    
    # Create a lookup for the desired order
    desired_order = [
    # car body actor # 0
    "RLWHEEL.ACT",
    "RRWHEEL.ACT",
    "FLPIVOT.ACT",
    "FLWHEEL.ACT",
    "FRPIVOT.ACT",
    "FRWHEEL.ACT"
    ]

    # Create a lookup for the desired order
    order_index = {name: index + 1 for index, name in enumerate(desired_order)}  # start from 1
    
    name = obj.name
    if name not in desired_order:
        # Special case: always first
        return 0
    return order_index.get(name, len(desired_order) + 1)  # others go to the end


def get_transform_array(obj):
    # Function to build the transform array for Actor class
    
    #print(obj.name)
    
    # Get world matrix
    world_mat = obj.matrix_world
    # Extract translation
    Px, Py, Pz = world_mat.to_translation()
    
    # Y needs flipping)
    Py = -Py

    # Extract rotation + scale matrix
    rot_scale_mat = world_mat.to_3x3()
    # Decompose to scale, rotation
    scale = rot_scale_mat.to_scale()
    rotation = rot_scale_mat.to_quaternion()

    # Convert rotation matrix elements
    rot_elements = [
        rot_scale_mat[0][0], rot_scale_mat[0][1], rot_scale_mat[0][2],
        rot_scale_mat[1][0], rot_scale_mat[1][1], rot_scale_mat[1][2],
        rot_scale_mat[2][0], rot_scale_mat[2][1], rot_scale_mat[2][2]
    ]

    # Compose the transform array: rotation/scale + position
    transform = rot_elements + [Px, Py, Pz]
    
    # Round all values 
    # Only round values for printing
    # rounded_transform = [round(value, 3) for value in transform]
    # return rounded_transform
    return transform

def remove_double_quotes(astr):

    # Remove double quotes only at start and end
    return re.sub(r'\"+', "", astr)

# Main function
def generate_actor_data():
    selected_objects = bpy.context.selected_objects
    actors_output = []
    num_objects = len(selected_objects)-1 
    
    if num_objects == -1:
        print(f"No objects selected: {num_objects+1}")
        return
    
    print(f"num_objects: {num_objects+1}")


    # Sort objects: those without "WHEEL" or "PIVOT" come first
    #sorted_objects = sorted(selected_objects, key=sort_priority)
    

    sorted_objects = sorted(selected_objects, key=custom_sort)
    mother_name = ""

    for i, obj in enumerate(sorted_objects):
        
        
        name = obj.name
        parent_name = obj.parent.name if obj.parent else None
        
        chunk_actor_name = 35
        
        attribute_size  = 0
        type_1          = 0
        render_style    = 4    
        size            = 48
        chunk_transform = 43 # 2Bh 43d      CONSTANT
        empty_bytes     = 0  # 00 00 00 00  CONSTANT
        dat             = 37 # 36 or 37
        
    

        transform = get_transform_array(obj)
        
        # Overwrite transform data
        # Loop through each actor data
#        for item in actorsdata:
#            num = item["i:"]
#            if num == i:
#                transform = item["transform"]
#                print(f"transform {transform}")

        
        trfm_str = ""
        for val in transform:
            trfm_str += str(val) + ", " 
        # print(f"{name} {trfm_str}")
        
        
        # Format parent name for output
        parent_str = f'"{parent_name}"' if parent_name else 'None'
        
        # Get name
        model_name      = remove_double_quotes(obj.name)
        model_name_len  = len(name)-2 # model.dat len -2
        
        # Blender name
        bl_name         = model_name
        
        # Get parent
        # First selected object
        if i == 0:
            
            print(f"Parent: {i} {name}")
            mother_name = name
            chunk_actor_name = 17
            attribute_size   = 11
            type_1           = 1
            render_style     = 4    
            size             = 0
            transform[10]   = -transform[10]
            model_name       = model_name.replace(".ACT", ".DAT") # model.dat

            
        
        # Wheel Actor?
        if name[2:].upper() == "WHEEL.ACT":
            if obj.type == "EMPTY":
                print(f"Wheel actor > '{name[2:]}'")
                type_1          = 1
                attribute_size  = 14
                chunk_actor_name = 35
                render_style    = 4    
                size            = 48
                model_name      = mother_name[0:2] + "WHEEL.DAT"
                print(f">>> {model_name}")
                dat             = 37
            
            if name[0].upper() == "F":
                # front wheels only
                # print(f"Zero transform: {name}")
                transform = [1, 0, 0, 
                            0, 1, 0, 
                            0, 0, 1, 
                            0, 0, 0]
            
#        # Wheel Geometry?
#        if name[2:7].upper() == "WHEEL":
#            print(f"Wheel geom? '{name}'")
#            chunk_actor_name = 37
#            attribute_size   = 0
#            type_1           = 36 # ?? Check this
#            dat              = 36
#            render_style     = 10    
#            size             = 48
#            model_name       = model_name.replace(".ACT", ".DAT") # model.dat


        # Pivot Actor?
        if name[2:11].upper() == "PIVOT.ACT":
            if obj.type == "EMPTY":
                # print(f"Pivot actor? '{name}'")
                if name[1].upper() == "L":
                    # FLPIVOT.ACT   LEFT  35
                    chunk_actor_name = 35
                else:
                    # FRPIVOT.ACT   RIGHT 42
                    chunk_actor_name = 35
                      
                attribute_size  = 14
                type_1          = 0
                render_style    = 0    
                size            = 48
            
        #     PARSE
        # Type 1: 1
        # Render style: 4
        # Actor name: 'ZEE.ACT'
        # Attribute size: 8
        # 0 - Parent: ZEE.ACT
        # Chunk transform: 43
        # Size: 48
        # 1, 0, 0, 
        # 0, 1, 0, 
        # 0, 0, 1, 
        # 0, 0.119179, 0, 
        # Chunk actor name: 37
        # Empty bytes: 00 00 00 00
        # DAT: 36
        # Model name length: 5
        # Model name: 'ZEE.DAT'
    
        # Create a class instance

        actor = Actor(
        i = i,
        type_1 = type_1,
        render_style = render_style,
        name = name,
        attribute_size = attribute_size,
        parent = parent_name,
        chunk_transform = chunk_transform,
        size = size,
        transform = transform,
        chunk_actor_name = chunk_actor_name,
        empty_bytes = 0,
        dat = dat,
        model_name_len = model_name_len,
        model_name = remove_double_quotes(model_name),
        bl_name = obj.name
        )
            
        print(f"  model_name {model_name}")
        # Append each actor to the list
        actors_output.append(actor)
        
    return actors_output




def write_act_file(filepath, actors):
    

    with open(filepath, 'wb') as f:
        
        # Write header
        f.write(struct.pack(">I", 18))
        f.write(struct.pack(">I", 8))
        f.write(struct.pack(">I", 1))
        f.write(struct.pack(">I", 2))
        
        unstruct(">I", 18, "header")
        
        actor_name = actors[0].name
        # print(f"0 {actor_name} - PARENT") 
        

        
        # Loop through actors
        # Write ACTOR chunk
        f.write(struct.pack(">I", CHUNK_ACTOR_NAME)) # 37
        attributes = len(actor_name) +3 # guess length of name +3
        f.write(struct.pack(">I", attributes))
        f.write(struct.pack(">B", 1))
        f.write(struct.pack(">B", 4))
        f.write(actor_name.encode("ascii"))
        f.write(b"\0") # add null byte
        
        # Write TRANSFORM chunk
        f.write(struct.pack(">I", CHUNK_TRANSFORM))
        f.write(struct.pack(">I", CHUNK_TRANSFORM_SIZE))
        

#        transform = [1.0, 0.0, 0.0,  # pos
#                      0.0, 1.0, 0.0, # rot
#                      0.0, 0.0, 1.0, # scale
#                      0.0, 0.0, 0.0] # Px, Py and Pz 
# Px, Py and Pz are absolute coordinates for the position of the actor in 3D space.
              

                      
        transform  = actors[0].transform
        for val in transform:
            f.write(struct.pack(">f", val))
        
        # Write UNKNOWN chunk
        f.write(struct.pack(">I", CHUNK_UNKNOWN)) #25h 
        f.write(struct.pack(">I", 0)) # guess
        #f.write(b"\0" * 4) #guess
        
        # Write bounding box (simulate with zeros or actual data)
        # For demonstration, use zeros
#        bounding_box = [0.0]*6
#        for bound in bounding_box:
#            f.write(struct.pack(">f", bound))
#        
        # Write model name length and name
        model_name = actor_name.replace(".ACT", ".DAT")
        name_len = len(model_name) -1 #????
        f.write(struct.pack(">I", 36))
        f.write(struct.pack(">I", name_len))
        f.write(model_name.encode("ascii") + b"\0")
        
        # Write hierarchy start marker
        # For simplicity, skip actual hierarchy details
        # But in your sample, you might write a chunk for hierarchy
        # For now, just proceed
        
        #for i in range (1,len(actors)):
        #for i in range (1,2):
        
        parts_list = ["unknown",       # 0 
                "Mother",      # 1
                "front wheel", # 2
                "rear wheel",  # 3
                "pivot",       # 4 
                "suspension",  # 5
                "other"];      # 6
        parts_idx = 0
        
        actor_str = ""
        
        #for actor in actors: # but with enumeration of i 0,1,2,3...
        for i, actor in enumerate(actors):
            
            # skip over parent
            if (i==0):
                parts_idx = 1
                print(f"{i} {actor_name} {parts_list[parts_idx]}")
                continue
            
            # TOP O' THE LOOP TO YA
            # print at the top of the loop

            
            actor_name = remove_double_quotes(actor.name)
            model_name = remove_double_quotes(actor.model_name)
            child_name = actor.name
            chunk_actor_name = actor.chunk_actor_name
            attribute_size = actor.attribute_size
            type_1         = actor.type_1
            render_style = actor.render_style
            chunk_transform = actor.chunk_transform
            transform = actor.transform

                
            size = actor.size
            name_size = len(actor_name) -1
            dat = actor.dat
            model_name_size = len(model_name) -1
            


            f.write(struct.pack(">I", chunk_actor_name)) 
            
            # for ACTors
            # print(f" ... {model_name[-3:]}")

            
            fStr = actor_name.upper()[0]
            wStr = actor_name.upper()[2:7]
            # print(f"wStr: {wStr}")
            if fStr == "F" and wStr == "WHEEL":
                #print(f"Front wheels: {actor_name}")
                parts_idx = 2
                 
                f.write(struct.pack(">I", attribute_size)) #  Size
                f.write(struct.pack(">B", type_1 )) # type 1
                f.write(struct.pack(">B", render_style)) # Render Style 4
                f.write(actor_name.encode("ascii") + b"\0") # ACT
                
                # Write TRANSFORM chunk
                f.write(struct.pack(">I", chunk_transform))
                f.write(struct.pack(">I", size)) #30
                
                # write transform matrix
                for val in transform:
                    f.write(struct.pack(">f", val))
                    
                # Dat
                f.write(struct.pack(">I", dat))  
                
                #Empty bytes 
                f.write(b"\0" * 4)
                f.write(struct.pack(">I", 36))
                f.write(struct.pack(">I", model_name_size)) #  Size
                f.write(model_name.encode("ascii") + b"\0") # DAT
                f.write(struct.pack(">I", 42)) # chunk transform -1 ?
                
                # Empty bytes
                f.write(b"\0" * 4)
                f.write(struct.pack(">I", 42)) # chunk transform -1 ?
                f.write(b"\0" * 4)

            elif fStr == "R" and wStr == "WHEEL":
                #print(f"Rear wheels: {actor_name}")
                parts_idx = 3
                 
                f.write(struct.pack(">I", attribute_size)) #  Size
                f.write(struct.pack(">B", type_1 )) # type 1
                f.write(struct.pack(">B", render_style)) # Render Style 4
                f.write(actor_name.encode("ascii") + b"\0") # ACT
                
                # Write TRANSFORM chunk
                f.write(struct.pack(">I", chunk_transform))
                f.write(struct.pack(">I", size)) #30
                
                # write transform matrix
                for val in transform:
                    f.write(struct.pack(">f", val))
                    
                # Dat
                f.write(struct.pack(">I", dat)) 
                
                #Empty bytes 
                f.write(b"\0" * 4)
                
                f.write(struct.pack(">I", 36))
                
                f.write(struct.pack(">I", model_name_size)) #  Size
                f.write(model_name.encode("ascii") + b"\0") # DAT
                
                f.write(struct.pack(">I", 42)) # chunk transform -1 ? 42
                
                # Empty bytes 
                f.write(b"\0" * 4)
                
            elif wStr.upper() == "PIVOT":
                # print(f"Pivot: {actor_name}")
                parts_idx = 4
                                
                f.write(struct.pack(">I", attribute_size)) #  Size
                f.write(struct.pack(">B", type_1 )) # type 1
                f.write(struct.pack(">B", render_style)) # Render Style 4
                f.write(actor_name.encode("ascii") + b"\0") # ACT
                
                # Write TRANSFORM chunk
                f.write(struct.pack(">I", chunk_transform))
                f.write(struct.pack(">I", size)) #30
                
                # write transform matrix
                for val in transform:
                    f.write(struct.pack(">f", val))
                    
                # dat
                f.write(struct.pack(">I", dat))  
                
                #Empty bytes 
                f.write(b"\0" * 4)
#                f.write(struct.pack(">I", 36))
#                f.write(struct.pack(">I", model_name_size)) #  Size
#                f.write(model_name.encode("ascii") + b"\0") # DAT
#                f.write(struct.pack(">I", 42)) # chunk transform -1 ?
#                
#                #Empty bytes 
#                f.write(b"\0" * 4)

            else:
                print(f"Unknown: {model_name}")
                pass
            
            
            # Format the output as a text block
            actor_str += f"i: {actor.i}\n"
            actor_str += f"type_1: {actor.type_1}\n"
            actor_str += f"render_style: {actor.render_style}\n"
            actor_str += f"actor (model) name: {actor.model_name}\n"
            actor_str += f"attribute_size: {actor.attribute_size}\n"
            actor_str += f"parent name: {actor.parent}\n"
            actor_str += f"chunk_transform: {actor.chunk_transform}\n"
            actor_str += f"size: {actor.size}\n"
            actor_str += f"transform: {actor.transform}\n"
            actor_str += f"chunk_actor_name: {actor.chunk_actor_name}\n"
            actor_str += f"empty_bytes: {actor.empty_bytes}\n"
            actor_str += f"dat: {actor.dat}\n"
            actor_str += f"model_name_len: {actor.model_name_len}\n"
            actor_str += f"model_name: {actor.model_name}\n"
            actor_str += f"bl_name: {actor.name}\n"


            actor_str += "\n"

            #print(actor_str)
            print(f"{i} {actor_name} {parts_list[parts_idx]}")
            # End of loop
            
        # Final null bytes at the end
        f.write(b"\0" * 8)
        
        
        # write debug text file
        txt_filepath = filepath.replace(".ACT", "_text.TXT")
        file_write(actor_str, txt_filepath)
        # END OF EXPORT ACT


# Export
my_folder = "MY PATH TO ACTORS FOLDER"
my_act = "MYCARMA1CAR.ACT" 

export_path = os.path.join(my_folder, my_act)


actor_data = generate_actor_data()

print()
    
# Write to file
write_act_file(export_path, actor_data) # actorsdata is hardcoded

print(f"{my_act} done!")


# END OF ACT EXPORTER