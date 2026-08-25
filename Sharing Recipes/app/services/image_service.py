import os
import shutil
import uuid

from PIL import Image, ImageDraw, ImageOps

from app.config import Config


BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_STATIC_DIR = os.path.join(BASE_DIR, 'static')

# Config.UPLOAD_ROOT (מ-.env) שולט על שם תת-התיקייה בתוך static/ - לא על
# מיקום שרירותי כלשהו - כי Flask מגיש קבצים רק מתוך static/. כך המשתנה
# הופך למשמעותי בפועל, ובלי סיכון "לאבד" את היכולת להציג תמונות אם מישהו
# מגדיר בטעות נתיב שנמצא מחוץ לתיקייה המוגשת.
_upload_subfolder = (Config.UPLOAD_ROOT or 'uploads/recipes').strip('.').strip('/').strip('\\')
UPLOAD_ROOT = os.path.join(_STATIC_DIR, _upload_subfolder)


def ensure_dir(recipe_name):
    path = os.path.join(UPLOAD_ROOT, recipe_name)
    os.makedirs(path, exist_ok=True)
    return path


def get_unique_filename(recipe_name, suffix, ext='jpg'):
    clean_name = ''.join([char for char in recipe_name if char.isalnum()]).rstrip()
    return f'{clean_name}_{uuid.uuid4().hex[:8]}_{suffix}.{ext}'


def make_circle_image(file_path, recipe_name):
    target_dir = ensure_dir(recipe_name)
    try:
        image = Image.open(file_path).convert('RGBA')
        image = ImageOps.fit(image, (500, 500), centering=(0.5, 0.5))

        mask = Image.new('L', (500, 500), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, 500, 500), fill=255)
        image.putalpha(mask)

        filename = get_unique_filename(recipe_name, 'circle', 'png')
        full_save_path = os.path.join(target_dir, filename)
        image.save(full_save_path, 'PNG')

        relative_path = os.path.relpath(full_save_path, BASE_DIR)
        return relative_path.replace('\\', '/')
    except Exception as exc:
        print(f'Pillow Error (Circle): {exc}')
        return None


def rotate_image(file_path, recipe_name, angle=90):
    target_dir = ensure_dir(recipe_name)
    try:
        image = Image.open(file_path).convert('RGB')
        rotated = image.rotate(angle, expand=True)

        filename = get_unique_filename(recipe_name, 'rotated')
        full_save_path = os.path.join(target_dir, filename)
        rotated.save(full_save_path, 'JPEG')

        relative_path = os.path.relpath(full_save_path, BASE_DIR)
        return relative_path.replace('\\', '/')
    except Exception as exc:
        print(f'Pillow Error (Rotate): {exc}')
        return None


def convert_to_grayscale(file_path, recipe_name):
    target_dir = ensure_dir(recipe_name)
    try:
        image = Image.open(file_path).convert('L')

        filename = get_unique_filename(recipe_name, 'bw')
        full_save_path = os.path.join(target_dir, filename)
        image.save(full_save_path, 'JPEG')

        relative_path = os.path.relpath(full_save_path, BASE_DIR)
        return relative_path.replace('\\', '/')
    except Exception as exc:
        print(f'Pillow Error (Grayscale): {exc}')
        return None


def save_original(file_storage, recipe_name):
    target_dir = ensure_dir(recipe_name)
    allowed_extensions = {'.jpg', '.jpeg', '.png', '.webp'}

    if hasattr(file_storage, 'filename'):
        filename = file_storage.filename
        source_path = None
    else:
        source_path = file_storage
        filename = os.path.basename(source_path)

    _, ext = os.path.splitext(filename)
    if ext.lower() not in allowed_extensions:
        print(f'Unsupported file extension: {ext}')
        return None

    try:
        unique_name = get_unique_filename(recipe_name, 'original', ext.lstrip('.'))
        full_save_path = os.path.join(target_dir, unique_name)

        if hasattr(file_storage, 'save'):
            file_storage.save(full_save_path)
        else:
            shutil.copy2(source_path, full_save_path)

        relative_path = os.path.relpath(full_save_path, BASE_DIR)
        return relative_path.replace('\\', '/')
    except Exception as exc:
        print(f'Error saving original image: {exc}')
        return None
