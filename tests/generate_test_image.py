import cv2
import numpy as np
import os

def create_test_image(path):
    # Create a white background image
    h, w = 1000, 800
    img = np.ones((h, w, 3), dtype=np.uint8) * 255

    # Draw 3 black panels
    # Panel 1: Top
    cv2.rectangle(img, (50, 50), (750, 300), (0, 0, 0), -1)
    cv2.putText(img, "Panel 1", (100, 200), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)

    # Panel 2: Middle
    cv2.rectangle(img, (50, 350), (750, 600), (50, 50, 50), -1) # Dark gray
    cv2.putText(img, "Panel 2", (100, 500), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)

    # Panel 3: Bottom
    cv2.rectangle(img, (50, 650), (750, 900), (100, 100, 100), -1) # Lighter gray
    cv2.putText(img, "Panel 3", (100, 800), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)

    cv2.imwrite(path, img)
    print(f"Created test image at {path}")

if __name__ == "__main__":
    if not os.path.exists("tests/data"):
        os.makedirs("tests/data")
    create_test_image("tests/data/test_page.png")
