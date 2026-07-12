import os
import sys
from PIL import Image
from pillow_heif import register_heif_opener

# Register the HEIF opener with PIL
register_heif_opener()

def convert_heic(source_path, target_path):
    """
    Converts a HEIC image to a web-optimized JPEG image, resizing it if necessary
    to ensure fast load times.
    """
    try:
        if not os.path.exists(source_path):
            print(f"Error: Source file does not exist at {source_path}", file=sys.stderr)
            return False
            
        print(f"Opening HEIC image at: {source_path}")
        image = Image.open(source_path)
        
        # Convert image mode to RGB (HEIC is often in RGBA or other formats)
        rgb_im = image.convert('RGB')
        
        # Resize image for the portfolio (e.g. max 800px width/height) to improve page load speed
        max_size = (800, 800)
        rgb_im.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Ensure target directory exists
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        
        print(f"Saving converted and resized JPEG image to: {target_path}")
        rgb_im.save(target_path, "JPEG", quality=90, optimize=True)
        print("Image conversion and optimization completed successfully!")
        return True
    except Exception as e:
        print(f"Error during HEIC image conversion: {e}", file=sys.stderr)
        return False

if __name__ == "__main__":
    # Resolve source path
    downloads_dir = os.path.expanduser("~/Downloads")
    src = os.path.join(downloads_dir, "dp.heic")
    
    # Resolve target path (relative to this script's location)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    dest = os.path.join(project_root, "app", "static", "img", "profile.jpg")
    
    success = convert_heic(src, dest)
    sys.exit(0 if success else 1)
