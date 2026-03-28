import os
import yaml
from PIL import Image

def resize_and_crop(image, target_width, target_height, center_of_interest=None):
    img_w, img_h = image.width, image.height
    img_ratio = img_w / img_h
    target_ratio = target_width / target_height

    cx = center_of_interest[0] if center_of_interest else img_w / 2
    cy = center_of_interest[1] if center_of_interest else img_h / 2

    if img_ratio > target_ratio:
        # Image is wider than target — crop width
        new_width = int(img_h * target_ratio)
        left = int(cx - new_width / 2)
        left = max(0, min(left, img_w - new_width))
        image = image.crop((left, 0, left + new_width, img_h))
    elif img_ratio < target_ratio:
        # Image is taller than target — crop height
        new_height = int(img_w / target_ratio)
        top = int(cy - new_height / 2)
        top = max(0, min(top, img_h - new_height))
        image = image.crop((0, top, img_w, top + new_height))

    image = image.resize((target_width, target_height), Image.Resampling.LANCZOS)
    return image

def load_instructions(input_dir):
    instructions_path = os.path.join(input_dir, 'instructions.yml')
    if not os.path.exists(instructions_path):
        return {}
    with open(instructions_path) as f:
        data = yaml.safe_load(f) or {}
    return data

def process_images(input_dir, output_dir):
    targets = [
        (1440, 900, "Desktop_1440x900"),
        (1920, 1080, "Desktop_1920x1080"),
        (360, 640, "Mobile_360x640"),
        (360, 720, "Mobile_360x720"),
        (375, 667, "Mobile_375x667"),
        (768, 1024, "Tablet_768x1024"),
        (800, 1280, "Tablet_800x1280")
    ]

    image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff', '.gif')

    instructions = load_instructions(input_dir)

    os.makedirs(output_dir, exist_ok=True)

    for filename in os.listdir(input_dir):
        if filename.lower().endswith(image_extensions):
            input_path = os.path.join(input_dir, filename)
            base_name = os.path.splitext(filename)[0]

            image_instructions = instructions.get(filename) or {}
            center_of_interest = image_instructions.get('center_of_interest')

            sub_dir = os.path.join(output_dir, base_name)
            os.makedirs(sub_dir, exist_ok=True)

            with Image.open(input_path) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')

                for width, height, label in targets:
                    resized_img = resize_and_crop(img.copy(), width, height, center_of_interest)
                    output_filename = f"{base_name}_{label}.jpg"
                    output_path = os.path.join(sub_dir, output_filename)
                    resized_img.save(output_path, 'JPEG')

def main():
    input_directory = './input'
    output_directory = './output'
    process_images(input_directory, output_directory)

if __name__ == "__main__":
    main()
