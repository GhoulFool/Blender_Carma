import bpy
import struct
import os
import numpy as np
from printy import printy


# Your known palettes: list of 256 (R,G,B) tuples
# carmapal aka drender pal
palette = [
(255,0,240),
(93,3,3),
(147,2,2),
(201,1,1),
(255,0,0),
(255,64,64),
(255,127,127),
(255,191,191),
(61,17,8),
(110,23,6),
(158,30,4),
(207,36,2),
(255,42,0),
(255,96,65),
(254,151,130),
(254,205,195),
(66,28,9),
(113,42,7),
(161,57,5),
(208,71,2),
(255,85,0),
(255,124,58),
(254,162,116),
(254,201,174),
(90,51,13),
(131,70,10),
(173,89,7),
(214,108,3),
(255,127,0),
(255,158,61),
(254,188,123),
(254,219,184),
(74,51,8),
(119,80,6),
(165,110,4),
(210,139,2),
(255,168,0),
(255,190,64),
(255,212,129),
(255,234,193),
(74,63,9),
(119,101,7),
(165,138,5),
(210,176,2),
(255,213,0),
(254,223,67),
(253,234,133),
(252,244,200),
(82,82,10),
(125,125,8),
(169,169,5),
(212,212,3),
(255,255,0),
(254,254,76),
(254,254,151),
(253,253,227),
(70,82,14),
(106,125,11),
(142,169,7),
(177,212,4),
(213,255,0),
(224,254,70),
(234,253,139),
(245,252,209),
(45,68,0),
(76,115,0),
(107,162,0),
(137,208,0),
(168,255,0),
(192,255,71),
(216,254,141),
(240,254,212),
(78,77,71),
(112,108,85),
(145,139,100),
(179,169,114),
(212,200,128),
(223,213,156),
(233,227,184),
(244,240,212),
(24,72,0),
(39,118,0),
(54,163,0),
(69,209,0),
(84,254,0),
(125,254,61),
(166,253,123),
(207,253,184),
(6,38,0),
(40,76,33),
(73,114,65),
(107,152,98),
(140,190,130),
(163,211,154),
(187,232,178),
(210,253,202),
(0,66,21),
(0,113,37),
(0,161,53),
(0,208,68),
(0,255,84),
(64,255,127),
(127,254,169),
(191,254,212),
(0,67,33),
(29,97,63),
(59,127,92),
(88,156,122),
(117,186,151),
(145,202,173),
(173,218,196),
(201,234,218),
(0,59,39),
(0,108,71),
(0,157,104),
(0,206,136),
(0,255,168),
(63,255,190),
(126,255,211),
(189,255,233),
(0,39,32),
(14,66,57),
(27,93,82),
(41,120,106),
(54,147,131),
(88,168,154),
(123,189,178),
(157,210,201),
(0,54,54),
(0,104,104),
(0,155,155),
(0,205,205),
(0,255,255),
(63,254,254),
(127,254,254),
(190,253,253),
(0,39,47),
(0,83,99),
(0,126,151),
(0,170,203),
(0,213,255),
(63,223,254),
(127,233,254),
(190,243,253),
(0,38,58),
(0,71,107),
(0,103,157),
(0,136,206),
(0,168,255),
(60,189,255),
(121,209,255),
(181,230,255),
(0,26,56),
(0,50,106),
(0,73,156),
(0,97,205),
(0,120,255),
(49,146,255),
(99,173,255),
(148,199,255),
(0,0,60),
(0,0,109),
(0,0,158),
(0,0,206),
(0,0,255),
(58,58,255),
(115,115,255),
(173,173,255),
(123,46,0),
(147,73,29),
(171,101,59),
(194,128,88),
(218,155,117),
(230,183,155),
(243,212,192),
(255,240,230),
(34,8,0),
(76,30,16),
(118,53,32),
(159,75,48),
(201,97,64),
(202,124,99),
(203,150,133),
(204,177,168),
(81,51,27),
(99,60,29),
(118,70,31),
(136,79,33),
(154,88,35),
(187,107,42),
(221,125,49),
(254,144,56),
(94,64,33),
(116,72,25),
(138,80,18),
(159,87,10),
(181,95,2),
(205,132,53),
(230,170,104),
(254,207,155),
(57,39,15),
(77,59,35),
(98,80,56),
(118,100,76),
(138,120,96),
(161,144,122),
(184,169,148),
(207,193,174),
(43,38,24),
(60,54,38),
(77,70,52),
(94,86,65),
(111,102,79),
(145,136,113),
(178,169,146),
(212,203,180),
(0,21,47),
(18,38,63),
(37,55,79),
(55,72,94),
(73,89,110),
(105,119,139),
(136,150,167),
(168,180,196),
(20,20,20),
(33,33,33),
(46,46,46),
(60,59,60),
(73,73,73),
(86,86,86),
(99,99,99),
(112,112,112),
(126,125,126),
(139,138,139),
(152,151,152),
(165,164,165),
(178,178,178),
(192,191,192),
(205,204,205),
(218,217,218),
(0,0,0),
(17,20,41),
(34,37,56),
(51,53,72),
(68,70,87),
(85,87,102),
(102,104,117),
(119,121,133),
(136,137,148),
(153,154,163),
(170,171,178),
(187,188,193),
(204,204,209),
(221,221,224),
(238,238,239),
(255,255,255)
] 


def find_nearest_colour(pixel, palette):
    min_dist = float('inf')
    index = 0
    for i, color in enumerate(palette):
        dist = sum((pixel[j] - color[j]) ** 2 for j in range(3))
        if dist < min_dist:
            min_dist = dist
            index = i
    # printy(f"Pixel: {pixel} -> Nearest palette index: {index}, color: {palette[index]}, distance: {min_dist}")
    return index

def get_pixel(pixels, width, height, row, col):
    """
    Retrieve the RGBA pixel at (row, col) assuming (0,0) is top-left.
    
    :param pixels: The flat list/array of pixel data (length = width * height * 4)
    :param width: Image width
    :param height: Image height
    :param row: Row index starting from top (0 is top row)
    :param col: Column index starting from left (0 is leftmost column)
    :return: Tuple of (R, G, B, A) values
    """
    # Convert top-left (row, col) to Blender's bottom-up index
    row_bottom = height - 1 - row
    index = ((row_bottom * width) + col) * 4
#    r = pixels[index]
#    g = pixels[index + 1]
#    b = pixels[index + 2]
#    a = pixels[index + 3]
    
    # Sort out rounding errors:
    r = int(round(pixels[index] * 255))
    g = int(round(pixels[index + 1] * 255))
    b = int(round(pixels[index + 2] * 255))
    
    # don't need alpha
    return r, g, b



def get_pix(img, palette, count, num_textures):

    if image:
        abs_filepath = bpy.path.abspath(img.filepath)
        # printy("Image path:", abs_filepath)
    
    else:
        # Not an image
        printy(f"Not an image {img}")
        return

    width, height = img.size
    pixels = list(img.pixels)  # Flat list: R, G, B, A, R, G, B, A, ...

    
    # Extract filename without extension
    folder, filename = os.path.split(abs_filepath)
    img_name, ext = os.path.splitext(filename)
    pix_name = img_name + ".PIX"
    file_out = os.path.join(folder, img_name + ".PIX")
    base_name = os.path.basename(file_out)
    
    pix_name = pix_name.lower() #temp
    # printy(pix_name)

#    # Prepare header (main header)
#    header_bytes = struct.pack('>4I', 0x12, 0x08, 0x02, 0x02)

    # Chunk ID and size for "attributes" chunk
    CHUNK_ID = 0x00000003
    # Size calculation:
    # 1 byte (image type) + 2*5 (five 16-bit values) + len(name) + 1 (null)
    name_bytes = pix_name.encode("ascii") + b"\x00"
    chunk_data_size = 1 + (2*5) + len(name_bytes)
    
    chunk_header = struct.pack('>2I', CHUNK_ID, chunk_data_size)


    # Attributes data
    half_width = width // 2
    half_height = height // 2
    
    # 03 for an 8-bit image
    image_type = 3

    attr_data = bytearray()
    
    # printy(f"width {width}")
    attr_data += struct.pack(">B", image_type)
    attr_data += struct.pack('>H', width)     # unknown
    attr_data += struct.pack('>H', width)
    attr_data += struct.pack('>H', height)
    attr_data += struct.pack('>H', half_width)
    attr_data += struct.pack('>H', half_height)
    attr_data += name_bytes


    # Pixel data chunk
    PIX_CHUNK_ID = 0x00000021
    pixel_bytes = bytearray()
    pixel_indices = []
    
    # Convert pixels: each pixel is (R,G,B,A) in [0,1], convert to [0,255]
    for i in range(0, len(pixels), 4):
        #  r = int(pixels[i] * 255)
        #  g = int(pixels[i+1] * 255)
        #  b = int(pixels[i+2] * 255)
        
        # Sort out rounding errors:
        r = int(round(pixels[i] * 255))
        g = int(round(pixels[i+1] * 255))
        b = int(round(pixels[i+2] * 255))
        
        
        p = (r, g, b)
        index = find_nearest_colour(p, palette)
        #pixel_bytes.append(index)
        pixel_indices.append(index)
        
    
    # Convert flat pixel indices to 2D for flipping
    rows = [
        pixel_indices[i * width:(i + 1) * width]
        for i in range(height)
    ]


    # Flip horizontally (reverse each row)
    for i in range(len(rows)):
        rows[i] = list(reversed(rows[i]))

    # After flipping rows and columns
    flipped_pixel_indices = [pixel for row in rows for pixel in row]

    # To correct for bottom-to-top storage, reverse the entire array
    flipped_pixel_indices.reverse()
    

    # Convert list to bytes for writing
    pixel_bytes = bytes(flipped_pixel_indices)

    pixel_data_size = 4 + 4 + len(pixel_bytes)
    pixel_header = struct.pack('>II', PIX_CHUNK_ID, pixel_data_size)

    pixel_count = width * height
    pixel_size = 1  # 8-bit

    # Build pixel data chunk
    pixel_chunk_data = struct.pack('>I', pixel_count)
    pixel_chunk_data += struct.pack('>I', pixel_size)
    pixel_chunk_data += pixel_bytes

    # Null marker
    null_marker = struct.pack('>I', 0)
    
    printy(f"{num_textures +1} - {pix_name}")
    
    # Null marker at the end
    null_marker = struct.pack('>8B', 0,0,0,0,0,0,0,0)


    return [chunk_header, attr_data, pixel_header, pixel_chunk_data, null_marker]
  
    
    
    # End of save pix function

# ---

def export_pix(all_chunks, filepath):
    
    # Now write the consolidated file:
    with open(filepath, "wb") as f:
        
        # Write main header
        header_bytes = struct.pack('>4I', 0x12, 0x08, 0x02, 0x02)
        
        # Null marker at the end
        null_marker = struct.pack('>2B', 0,0) # 00
        
        f.write(header_bytes)  # define header_bytes accordingly

        for chunk in all_chunks:
            f.write(chunk)

    printy(f"{filepath} done.")


def make_list_unique(lst):
    # unique list
    return list(set(lst))


def get_material_images(obj):
    images = []
    if obj.type != 'MESH':
        return images
    for slot in obj.material_slots:
        mat = slot.material
        if mat:
            if mat.use_nodes:
                for node in mat.node_tree.nodes:
                    if node.type == "TEX_IMAGE" and node.image:
                        images.append(node.image)
            else:
                # For non-node materials, handle texture slots if any
                # (optional, depending on your use case)
                pass
    #return make_list_unique(images)
    return images

#---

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
        # printy(f"{i}: {obj.name}")
        pass
     
    # Return list with wheels last   
    printy("Models sorted. Wheels last.")
    return sorted_obj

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
            printy(f"Deleting unused material: {mat.name}")
            bpy.data.materials.remove(mat)

#---

# Export
myFolder = "MY PATH TO PIXELMAP FOLDER"
img_name = "MYCARMA1CAR.PIX"  # Replace with your actual image filename
export_path = os.path.join(myFolder, img_name)

# Delete unused materials first
delete_unused_materials()

# Get selected objects
meshes = get_meshes_from_selection()

# Collect unique images from selected objects
# unique_images = set()
image_list = []
for obj in meshes:
    images = get_material_images(obj)
    
    printy(images)
    for img in images:
        # unique_images.add(img)
        image_list.append(img)
        pass

# Convert set to list for further processing
# unique_images = list(unique_images)

# Proceed with your existing logic
all_chunks = []
num_textures = 0
# for image in unique_images:

processed_images = set()

for image in image_list:
    
    # Use a unique identifier for the image, e.g., image.filepath or image.name
    image_id = image.name
    
    if image_id not in processed_images:
        pix = get_pix(image, palette, num_textures, num_textures)
        all_chunks.extend(pix)
        num_textures += 1
        processed_images.add(image_id)


export_pix(all_chunks, export_path)
            

printy(f"{num_textures} pixies squeezed into {img_name} Done!")

# End of export pix

