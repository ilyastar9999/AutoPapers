from tkinter import *
from tkinter.ttk import *
from tkinter import filedialog
from tkinter import messagebox
import get_excel_list
import json 
import os
import sys

def resource_path(rel_path: str) -> str:
    """Path to bundled resource (PyInstaller) or normal file (dev)."""
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, rel_path)

def exe_dir() -> str:
    """Folder where the exe (or script) is located."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.abspath(".")


#Функция для изменения конфига. key - ключ в конфиге по которому нужно изменить value - значение в конфиге
def edit_config(key, value):
    with open("assets/config.json", 'r+') as f:
        config = json.load(f)
        config[key] = value
        f.seek(0)
        json.dump(config, f, indent=4)
        f.truncate()


def create_folder():
    if not os.path.exists("result/"):
        os.makedirs("result/")

def load_config():
    user_cfg = os.path.join(exe_dir(), "assets", "config.json")
    if os.path.exists(user_cfg):
        with open(user_cfg, "r", encoding="utf-8") as f:
            return json.load(f)
    bundled_cfg = resource_path(os.path.join("assets", "config.json"))
    if os.path.exists(bundled_cfg):
        with open(bundled_cfg, "r", encoding="utf-8") as f:
            return json.load(f)
    return create_json()

def create_json():
    assets_dir = os.path.join(exe_dir(), "assets")
    os.makedirs(assets_dir, exist_ok=True)

    cfg_path = os.path.join(assets_dir, "config.json")
    default_cfg = {
        "filename_xls": "",
        "filename_pptx": "",
        "submitted": False,
        "button_slide_enabled": False,
        "button_class_enabled": False,
        "slides": 0,
        "sheet_index": 0,
        "caps_mode": "upper"
    }

    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(default_cfg, f, ensure_ascii=False, indent=2)

    return default_cfg


#Функция, обновляющая строки имён файлов в конфиге (просто обновляет на актуальные)
def update_filenames():
    config = load_config()
    try:
        with open(config['filepath_xls']) as _:
            pass
        filename_xls = str(config['filepath_xls'][((config['filepath_xls'].rfind('/'))+1):-1]+config['filepath_xls'][-1])
        edit_config("filename_xls", filename_xls)
    except:
        edit_config("filename_xls", "Файл отсутствует")

    try:
        with open(config['filepath_pptx']) as _:
            pass
        filename_pptx = str(config['filepath_pptx'][((config['filepath_pptx'].rfind('/'))+1):-1]+config['filepath_pptx'][-1])
        edit_config("filename_pptx", filename_pptx)
    except:
        edit_config("filename_pptx", "Файл отсутствует")    

#Функция, записывающая значение выбранного класса
def enablebutton_class(val):
    if val != "Не выбрано":
        edit_config("button_class_enabled", True)
        edit_config("class", val)

#Функция, записывающая значение выбранного класса
def enablebutton_slide(val):
    if val != "Не выбрано":
        edit_config("button_slide_enabled", True)
        edit_config("slide", val)

#Функция кнопки подтверждения. Закрывает окно при нажатии и сохраняет данные
def submit(window):
    config = load_config()
    if config["button_slide_enabled"] and config["button_class_enabled"]:
        edit_config("submitted", True)
        window.destroy()
    else:
        messagebox.showerror("Ошибка", "Вы не выбрали класс/слайд")

#Функция кнопки отметы. Закрывает окно при нажатии
def cancel(window):
    window.destroy()

#Функция для отключения меню классов
def switch_dropdown(var, option_menu):
    option_menu.configure(state=var)
    if var == "disabled":
        edit_config("all", True)
        edit_config("button_class_enabled", True)
    else:
        edit_config("all", False)
        edit_config("button_class_enabled", False)


def show_error(header, text):
    messagebox.showerror(header, text)


