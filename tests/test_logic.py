import sys
import os
import shutil

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from cutter import ImageCutter

def test_cutter():
    cutter = ImageCutter()
    input_path = "tests/data/test_page.png"
    output_dir = "tests/output"
    
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)

    print(f"Loading {input_path}...")
    img = cutter.load_image(input_path)
    if img is None:
        print("Failed to load image. Run generate_test_image.py first.")
        return

    print("Detecting boundaries...")
    boxes = cutter.detect_boundaries(img)
    print(f"Detected {len(boxes)} panels.")
    for i, b in enumerate(boxes):
        print(f"  Panel {i+1}: {b}")

    if len(boxes) != 3:
        print("ERROR: Expected 3 panels.")
    else:
        print("SUCCESS: Correct number of panels detected.")

    print("Splitting and saving...")
    panels = cutter.split_image(img, boxes)
    saved_paths = cutter.save_panels(panels, output_dir, "test_page")
    
    print(f"Saved {len(saved_paths)} images to {output_dir}")
    for p in saved_paths:
        print(f"  - {p}")

if __name__ == "__main__":
    test_cutter()
