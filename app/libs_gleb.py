from pptx import Presentation
import copy
import os
from datetime import datetime
from pptx.enum.shapes import MSO_SHAPE_TYPE
from libs_dima import load_config, show_error



def merge_all_classes(dictionary):
    result = list()
    for students in dictionary.values():
        for i in students:
            result.append(i)
    return result


def replace_placeholder(text, fio_data, caps_mode='upper'):
    # Apply caps mode
    if caps_mode == 'upper':
        f_name = fio_data[0].upper()
        i_name = fio_data[1].upper()
        o_name = fio_data[2].upper()
    elif caps_mode == 'title':
        f_name = fio_data[0].title()
        i_name = fio_data[1].title()
        o_name = fio_data[2].title()
    else:  # normal
        f_name = fio_data[0]
        i_name = fio_data[1]
        o_name = fio_data[2]
    
    text = text\
        .replace("{F}", f_name)\
        .replace("{I}", i_name)\
        .replace("{O}", o_name)\
        .replace("{YE}", str(get_year()))
    if "{POL}" in text:
        if get_sex(fio_data) == 'f':
            took = 'а'
        else:
            took = ''
        text = text.replace("{POL}", took)
    if len(fio_data) >= 4:
        text = text.replace("{WISHES}", fio_data[3])
    else:
        text = text.replace("{WISHES}", '')
    return text


def get_year():
    return datetime.now().year


def copy_paste_slide(origin, prs, slide_number):

    src_slide = origin.slides[slide_number]
    
    # Use the same layout as source slide to preserve formatting
    slide_layout = src_slide.slide_layout
    curr_slide = prs.slides.add_slide(slide_layout)

    # Copy background with proper image relationships
    try:
        src_slide_elem = src_slide.element
        curr_slide_elem = curr_slide.element
        
        # Find background element in source
        bg_elem = src_slide_elem.find('.//{http://schemas.openxmlformats.org/presentationml/2006/main}cSld/{http://schemas.openxmlformats.org/presentationml/2006/main}bg')
        if bg_elem is None:
            bg_elem = src_slide_elem.find('{http://schemas.openxmlformats.org/presentationml/2006/main}cSld/{http://schemas.openxmlformats.org/presentationml/2006/main}bg')
        
        if bg_elem is not None:
            curr_cSld = curr_slide_elem.find('{http://schemas.openxmlformats.org/presentationml/2006/main}cSld')
            if curr_cSld is not None:
                # Remove old background
                old_bg = curr_cSld.find('{http://schemas.openxmlformats.org/presentationml/2006/main}bg')
                if old_bg is not None:
                    curr_cSld.remove(old_bg)
                
                # Deep copy background element
                new_bg = copy.deepcopy(bg_elem)
                
                # Copy image relationships if background contains images
                blip_elems = new_bg.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip')
                for blip in blip_elems:
                    r_embed = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                    if r_embed:
                        try:
                            # Get the image from source slide
                            src_image_part = src_slide.part.related_part(r_embed)
                            # Add it to destination slide and get new relationship ID
                            new_rId = curr_slide.part.relate_to(src_image_part, src_slide.part.rels[r_embed].reltype)
                            # Update the reference in the copied element
                            blip.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed', new_rId)
                        except:
                            pass
                
                curr_cSld.insert(0, new_bg)
    except:
        pass

    # Remove default placeholder shapes from new slide
    for shp in list(curr_slide.shapes):
        try:
            shp.element.getparent().remove(shp.element)
        except:
            pass

    valid_shapes = list()
    for shp in src_slide.shapes:
        if shp.shape_type == MSO_SHAPE_TYPE.GROUP:
            for child in shp.shapes:
                valid_shapes.append(child)
        else:
            valid_shapes.append(shp)

    for shp in valid_shapes:
        try:
            blob = shp.image.blob
            img_name = shp.name+'.jpg'
            with open(img_name, 'wb') as f:
                f.write(blob)

            curr_slide.shapes.add_picture(img_name, shp.left, shp.top, shp.width, shp.height)
            os.remove(img_name)
        except:
            el = shp.element
            newel = copy.deepcopy(el)
            curr_slide.shapes._spTree.insert_element_before(newel, 'p:extLst')

    return prs


def delete_slide(prs, index):
    xml_slides = prs.slides._sldIdLst
    slides = list(xml_slides)
    xml_slides.remove(slides[index])
    return prs


def clear_presintation(prs):
    for i in range(len(prs.slides) - 1, -1, -1):
        rId = prs.slides._sldIdLst[i].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[i]
    return prs


def save_presentation(prs, name):
    try:
        prs.save(name)
    except:
        show_error("Ошибка", "Невозможно изменить файл\nВозможно вы его не закрыли")


def slides_amount():
    config = load_config()
    try:
        return len(Presentation(config['filepath_pptx']).slides)
    except:
        return 0


def get_sex(fio_data):
    if fio_data[2][-1].lower() == 'а':
        return 'f'
    else:
        return 'm'
