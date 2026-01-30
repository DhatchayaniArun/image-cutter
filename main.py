import os
import sys

# Add src to path just in case, though it should be relative
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import tkinter as tk
from src.gui import ImageCutterGUI

def main():
    root = tk.Tk()
    # Set icon if available/desired, omit for now
    app = ImageCutterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
