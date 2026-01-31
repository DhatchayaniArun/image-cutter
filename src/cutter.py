import cv2
import numpy as np
import os
from PIL import Image

class ImageCutter:
    def __init__(self):
        pass
    
    def pil_to_cv2(self, pil_image):
        """Convert PIL Image to OpenCV format."""
        # Convert PIL image to RGB if it's not already
        if pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')
        # Convert to numpy array
        numpy_image = np.array(pil_image)
        # Convert RGB to BGR (OpenCV format)
        opencv_image = cv2.cvtColor(numpy_image, cv2.COLOR_RGB2BGR)
        return opencv_image
    
    def cv2_to_pil(self, cv2_image):
        """Convert OpenCV image to PIL Image."""
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(cv2_image, cv2.COLOR_BGR2RGB)
        # Convert to PIL Image
        pil_image = Image.fromarray(rgb_image)
        return pil_image

    def load_image(self, path):
        """Loads an image from the specified path."""
        try:
            # Use cv2.imdecode to handle unicode paths correctly if needed,
            # but standard cv2.imread works for most simple paths.
            # Using imdecode with numpy is safer for windows paths with special chars.
            stream = open(path, "rb")
            bytes = bytearray(stream.read())
            numpyarray = np.asarray(bytes, dtype=np.uint8)
            image = cv2.imdecode(numpyarray, cv2.IMREAD_UNCHANGED)
            if image is None:
                raise ValueError(f"Could not load image: {path}")
            return image
        except Exception as e:
            print(f"Error loading image {path}: {e}")
            return None

    def detect_boundaries(self, image):
        """
        Detects panel boundaries in the image.
        Returns a list of bounding boxes (x, y, w, h).
        """
        if image is None:
            return []

        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        # 1. Edge Detection & Contour Finding approach
        # Invert to make white gaps black (low value) and content white (high value) if background is white
        # Assumption: Panels are separated by white gaps or distinctive lines.
        
        # Binary threshold (assuming white background)
        # Invert so content is white, background is black
        _, thresh = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)

        # Dilate to merge text and close small gaps within a panel
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (10, 10))
        dilated = cv2.dilate(thresh, kernel, iterations=2)

        # Find contours on the dilated image
        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        boxes = []
        h_img, w_img = gray.shape

        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            
            # Filter out very small noise
            if w < w_img * 0.1 or h < h_img * 0.05:
                continue
            
            boxes.append((x, y, w, h))

        # Sort boxes. Assuming reading order Top->Bottom, Left->Right
        # Sort by Y first (with a tolerance), then X
        boxes.sort(key=lambda b: (b[1] // 50, b[0])) 

        return boxes

    def split_image(self, image, boxes):
        """Splits the image based on bounding boxes."""
        panels = []
        for (x, y, w, h) in boxes:
            panel = image[y:y+h, x:x+w]
            panels.append(panel)
        return panels

    def save_panels(self, panels, output_dir, base_name):
        """Saves the split panels to the output directory."""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        saved_paths = []
        for i, panel in enumerate(panels):
            # Create filename: image1_panel_01.png
            filename = f"{base_name}_panel_{i+1:02d}.png"
            path = os.path.join(output_dir, filename)
            
            # Encode just in case of special chars in path
            is_success, im_buf_arr = cv2.imencode(".png", panel)
            if is_success:
                im_buf_arr.tofile(path)
                saved_paths.append(path)
        
        return saved_paths
    
    def cut_image_from_pil(self, pil_image):
        """
        Main method for Gradio: accepts a PIL image and returns a list of PIL images.
        This is the entry point for the Gradio interface.
        
        Args:
            pil_image: PIL Image object
            
        Returns:
            List of PIL Image objects (the cut panels)
        """
        if pil_image is None:
            return []
        
        # Convert PIL to OpenCV format
        cv2_image = self.pil_to_cv2(pil_image)
        
        # Use existing detection logic
        boxes = self.detect_boundaries(cv2_image)
        
        if not boxes:
            # If no panels detected, return the original image
            return [pil_image]
        
        # Use existing split logic
        cv2_panels = self.split_image(cv2_image, boxes)
        
        # Convert all panels back to PIL
        pil_panels = [self.cv2_to_pil(panel) for panel in cv2_panels]
        
        return pil_panels

if __name__ == "__main__":
    # Little test
    print("Core logic module loaded.")
