from app import interface_badges
from libs_dima import load_config, create_folder
from libs_gleb import save_presentation, merge_all_classes
from generator import generate
from get_excel_list import fetch_dict_classes
import os

RESULT_FOLDER = "result"

#Функция для получения списка участников по классу
def list_for_classname():
    config = load_config()
    sheet_index = config.get('sheet_index', 0)
    excel_dict = fetch_dict_classes(config["filepath_xls"], sheet_index)
    if config['all']:
        return merge_all_classes(excel_dict)
    return excel_dict[config['class']]


interface_badges()
config = load_config()

if config['submitted']:
    # Ensure result folder exists
    create_folder()
    
    if config['all']:
        result_path = os.path.join(RESULT_FOLDER, "result_all.pptx")
    else:
        result_path = os.path.join(RESULT_FOLDER, f"result_{config['class']}.pptx")
    root_slide = (config["slide"])-1
    badge_class_list = list_for_classname()
    filepath_pptx = config['filepath_pptx']
    caps_mode = config.get('caps_mode', 'upper')

    result = generate(filepath_pptx, badge_class_list, root_slide, caps_mode)
    save_presentation(result, result_path)

    os.startfile(result_path)