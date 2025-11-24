bl_info = {
    "name": "ACT Parser",
    "author": "Macaroon",
    "version": (1, 0, 1),
    "blender": (4, 2, 1),
    "location": "View3D",
    "description": "Parses BRender actor files and generates their text output",
    "category": "Utilities",
}

import bpy
import struct
import os
import re
import mathutils
import os




class OBJECT_OT_parse_actor_file(bpy.types.Operator):
    bl_idname = "object.parse_actor_file"
    bl_label = "Parse Actor File"
    bl_description = "Parse selected actor file and generate output"
    bl_options = {"REGISTER", "UNDO"}
    
    folder_path: bpy.props.StringProperty(
        name="Folder Path",
        description="Folder containing the actor files",
        subtype="DIR_PATH"
    )
    filename: bpy.props.StringProperty(
        name="Actor Filename",
        description="Name of the actor file to parse",
        default=""
    )
    filepath: bpy.props.StringProperty(
    name="File Path",
    description="Full path to the selected actor file",
    subtype="FILE_PATH"
    )
    filter_glob: bpy.props.StringProperty(
        default="*.ACT;*.act",
        options={"HIDDEN"},
        maxlen=255,
    )
    
    def execute(self, context):
        self.report({"INFO"}, f"Selected filepath: {self.filepath}")

        # Use filepath directly
        filepath = self.filepath

        # Verify if file exists
        if not os.path.isfile(filepath):
            self.report({"ERROR"}, f"File not found: {filepath}")
            return {"CANCELLED"}
        
        # Parse and process the file
        actors_list, actor_str = parse_act_file(filepath)

        # Save output
        my_text = os.path.basename(filepath).upper().replace(".ACT", ".TXT")
        text_filepath = os.path.join(os.path.dirname(filepath), my_text)
        file_write(actor_str, text_filepath)

        self.report({"INFO"}, f"Parsed {filepath} and saved {my_text}")
        return {"FINISHED"}
    
    def invoke(self, context, event):
        wm = context.window_manager
        wm.fileselect_add(self)
        return {"RUNNING_MODAL"}

class OBJECT_PT_actor_parser_panel(bpy.types.Panel):
    bl_label = "ACT File Parser"
    bl_idname = "OBJECT_PT_actor_parser_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Carma"
    
    def draw(self, context):
        layout = self.layout
        layout.operator("object.parse_actor_file")


# Chunk IDs
CHUNK_ACTOR_NAME     = 0x0000000023 # 23h 35d
CHUNK_TRANSFORM      = 0x2B # 2Bh 43d
CHUNK_TRANSFORM_SIZE = 0x30 # 30h 48h
CHUNK_THING          = 0x24 # 24h 36d
CHUNK_UNKNOWN        = 0x25 # 25h 37d # INSTANCE???
CHUNK_ACTOR_MODEL    = 0x26 # 26h 36d
CHUNK_HIERARCHY      = 0x29 # 29h 41d
CHUNK_ACTOR          = 0x35 # 35h 53d


# --------------------------------------------------------------
def remove_BOM(text):
  # Replace that Byte Order Marker (BOM)
  return re.sub(u"\ufeff", "", text, flags=re.UNICODE)

# --------------------------------------------------------------
def file_write (s, pathname):
  
  s = remove_BOM(s)

  mode = "w"
  # "w" is over write
  # "a" is append
  with open(pathname, mode, encoding="utf-8") as f:
    f.write(s)

# --------------------------------------------------------------
def short_round(value, n):
    # Mr Short Round
    # aka smart rounding 
    # Round to 3 decimal places
    rounded_3 = round(value, 3)
    
    # Check if it is effectively an integer
    # 1e-9 = 1×10 −9 or  0.000000001
    if abs(rounded_3 - round(rounded_3)) < 1e-9:
        
        # Return as int if it"s an integer
        return int(round(rounded_3))
    else:
        # Otherwise, round to n decimal places
        return round(value, n)
    
# --------------------------------------------------------------
def create_actor_object(actor_name, parent, type_1, render_style, attributes, chunk_trfm, chunk_trfm_size, trfm_matrix, chunk_unknown, empty, size, name_len, model_name):

    actor = {
    "name": actor_name, # Actor name .ACT
    "parent": parent,
    "type 1": type_1,
    "render style": render_style,
    "attributes": attributes,
    "chunk transform": chunk_trfm,
    "chunk transform size": chunk_trfm_size, 
    "transform": trfm_matrix,
    "chunk unknown": chunk_unknown, # chunk actor name
    "empty": empty, # Empty bytes: 00 00 00 00
    "size": size, #DAT: 36
    "model name_length": name_len,
    "model name": model_name,
}
    return actor

# --------------------------------------------------------------
def find_chunk_positions(data, chunk_ID):
    positions = []
    for i in range(len(data)):
        if data[i] == chunk_ID:
            positions.append(i-3)
    return positions

# --------------------------------------------------------------
def remove_unprintables(astr):
    #return re.sub(r"[\x00-\x1F\x7F]+", "", astr).strip()
    return astr.replace("\x00", "").replace("\x03", "").strip()

# --------------------------------------------------------------
def transform_to_string(lst, start, finish,  num_places=0):
    text = ""
    for i in range(start, finish):
        num = short_round(lst[i], num_places)
        text += str(num) + ", "
    return text

# --------------------------------------------------------------
def parse_act_file(filename):

    actors_list = []
    actor_str = ""

    with open(filename, "rb") as f:
        data = f.read()

    offset = 0
    total_len = len(data)
    record_num = 0
    num_places = 8
    
    # ACT - 23h, 35d = actor name and attributes
     
    header = struct.unpack(">4I", data[0:16])
    #print(f"Header: {header}")
    
    if header == (18, 8, 1, 2):
        # print("Valid header")
        positions = find_chunk_positions(data, CHUNK_ACTOR_NAME)
        # print(f"Actors at: {positions}")
        pass
        
    else:
        print("!!! Invalid header")
        return -1
        
    actor_str = ""
    mother = None
    offset = 16  # skip header
   

    for i, actors in enumerate(positions):
        
        # top o" the loop to ya!
        print()
        
        # numberate with i
        print(f"i: {i}") 
        actor_str += f"i: {i}\n"
        
        offset = positions[i]
        #while offset + 10 <= total_len:
        # Read chunk ID
        chunk_id = struct.unpack(">I", data[offset:offset+4])[0]
        offset += 4
        
        # Read attributes length
        attributes = struct.unpack(">I", data[offset:offset+4])[0]
        offset += 4
        
        # Read type 1 indicator bytes
        type_1 = struct.unpack(">B", data[offset:offset+1])[0]
        print(f"Type 1: {type_1}") # 1 normally, 0 for pivots
        actor_str += f"Type 1: {type_1}\n"
        offset += 1
        
        # Read render style indicator bytes
        render_style = struct.unpack(">B", data[offset:offset+1])[0]
        print(f"Render style: {render_style}") # 4 Normally, wheel 36h
        actor_str += f"Render style: {render_style}\n"
        offset += 1
        
        # Calculate actor name length
        name_len = attributes - 3
        
        # Read actor name
        actor_name_bytes = data[offset:offset+name_len]
        actor_name = actor_name_bytes.decode("ascii", errors="ignore")
        actor_name = remove_unprintables(actor_name)

        if chunk_id == CHUNK_ACTOR_NAME: # 35
            # print(f"   Chunk ID: {chunk_id}")
            
            print(f"Actor name: {actor_name}")
            actor_str += f"Actor name: {actor_name}\n"
            
            print(f"Attribute size: {attributes -2}")
            actor_str += f"Attribute size: {attributes -2}\n"

        offset += name_len
        
        # Parental hell
        # parent as first object
        parent_str = ""
        
        if i ==0:
            #print(f"{i} - Parent: {actor_name}")  
            parent_str = f"{i} - Parent: {actor_name}"
            parent = actor_name
            mother = actor_name
            
        else:
            #print(f"{i} - Actor")
            parent_str = f"{i} - Actor"
            parent = None
            
        if actor_name.upper() == "FLPIVOT.ACT":
            #print(f"{i} - Pivot as parent: {actor_name}")
            parent_str = f"{i} - Pivot as parent: {actor_name}"
            if mother != None:
                parent = mother
            
        if actor_name.upper() == "FRPIVOT.ACT":
            #print(f"{i} - Pivot as parent: {actor_name}")
            parent_str = f"{i} - Pivot as parent: {actor_name}"
            if mother != None:
                parent = mother
            
        # Update parent accordingly 
        print(parent_str)  
        actor_str += parent_str + "\n"
    

        # Read null terminator
        if offset >= total_len:
            print("Unexpected end of data when reading null terminator")
            break
        null_byte = data[offset]
        offset += 1
        

        chunk_trfm = struct.unpack(">I", data[offset:offset+4])[0]
        # print(f"{chunk_trfm}")
        if chunk_trfm == CHUNK_TRANSFORM:
            print(f"Chunk transform: {chunk_trfm}")
            actor_str += f"Chunk transform: {chunk_trfm}\n"
            pass
        offset += 4
        
        chunk_trfm_size = struct.unpack(">I", data[offset:offset+4])[0]
        # print(f"{chunk_trfm_size}")
        if chunk_trfm_size == CHUNK_TRANSFORM_SIZE:
            print(f"Size: {chunk_trfm_size}") # Chunk transform size
            actor_str += f"Size: {chunk_trfm_size}\n" # Chunk transform size
            pass
        offset += 4
        
        trnf_list = []
        transform = struct.unpack(">12f", data[offset:offset+chunk_trfm_size])
        for i, val in enumerate(transform):
            # trnf_list.append(round(val, num_places))
            # used biased round
            trnf_list.append(val)
        
        trnf_str_1 = transform_to_string(trnf_list, 0, 3,  num_places)
        trnf_str_2 = transform_to_string(trnf_list, 3, 6,  num_places)
        trnf_str_3 = transform_to_string(trnf_list, 6, 9,  num_places)
        trnf_str_4 = transform_to_string(trnf_list, 9, 12, num_places)
        print(f"{trnf_str_1}")
        print(f"{trnf_str_2}")
        print(f"{trnf_str_3}")
        print(f"{trnf_str_4}")
        
        actor_str += "Transform:\n"
        actor_str += f"{trnf_str_1}\n"
        actor_str += f"{trnf_str_2}\n"
        actor_str += f"{trnf_str_3}\n"   
        actor_str += f"{trnf_str_4}\n"     
     
        offset += chunk_trfm_size
        
        # unknown chunk 
        chunk_unknown = struct.unpack(">I", data[offset:offset+4])[0]

        if chunk_unknown == CHUNK_UNKNOWN:
            # print(chunk_unknown) # 00 00 00 37
            print(f"Chunk actor name: {chunk_unknown}")
            actor_str += f"Chunk actor name: {chunk_unknown}\n"
        offset += 4
        
        # magic
        byte_3 = struct.unpack(">I", data[offset:offset+4])[0]
        print(f"Empty bytes: 00 00 00 00") # 00 00 00 00
        actor_str += f"Empty bytes: 00 00 00 00\n"
        offset += 4
        
        # Model name??
        chunk_marker = struct.unpack(">I", data[offset:offset+4])[0]
        #print(f"Chunk marker: {chunk_marker} ") # 36d or 35d
        if chunk_marker == CHUNK_THING:
            # pretty sure this is DAT
            print(f"DAT: {chunk_marker}")
            actor_str += f"DAT: {chunk_marker}\n"
            
            offset += 4

            # Read attributes length
            size  = struct.unpack(">I", data[offset:offset+4])[0]
            offset += 4
            
            # Calculate actor name length
            name_len = size +1
            
            # Read model name
            model_name_bytes = data[offset:offset+name_len]
            model_name = model_name_bytes.decode("ascii", errors="ignore")
            model_name = remove_unprintables(model_name)
            
            print(f"Model name length: {name_len -2}")
            actor_str += f"Model name length: {name_len -2}\n"

            print(f"Model name: {model_name}")
            actor_str += f"Model name: {model_name}\n"
            
            offset += name_len
        
        if chunk_marker == CHUNK_ACTOR: # 35
            # print(f"Chunk ???: {chunk_marker}")
            #print(f"ACT: {chunk_marker}")
            #actor_str += f"ACT: {chunk_marker}\n"
            # pretty sure this is ACT
            offset += 4

            # Read attributes length
            size = struct.unpack(">I", data[offset:offset+4])[0]
            offset += 4
            
            # Calculate actor name length
            name_len = size +1
            
            # Read model name
            model_name_bytes = data[offset:offset+name_len]
            model_name = model_name_bytes.decode("ascii", errors="ignore")
            model_name = remove_unprintables(model_name)
            print(f"Model name: {model_name}")
            actor_str += f"Model name: {model_name}\n"
            
            offset += name_len
            
        actor_str += "\n"
        
        
        # create actor
        trfm_matrix = trnf_list
        empty = byte_3
        # print(f"{actor_name} {parent} {type_1} {render_style} {attributes} {chunk_trfm} {chunk_trfm_size} {trfm_matrix} {chunk_unknown} {empty} {size} {name_len} {model_name}")

        actors_list.append(create_actor_object(actor_name, parent, type_1, render_style, attributes, chunk_trfm, chunk_trfm_size, trfm_matrix, chunk_unknown, empty, size, name_len, model_name))
    

    return actors_list, actor_str


def register():
    bpy.utils.register_class(OBJECT_OT_parse_actor_file)
    bpy.utils.register_class(OBJECT_PT_actor_parser_panel)

def unregister():
    bpy.utils.unregister_class(OBJECT_OT_parse_actor_file)
    bpy.utils.unregister_class(OBJECT_PT_actor_parser_panel)

if __name__ == "__main__":
    register()

# --------------------------------------------------------------

# END OF PARSE ACT.PY
