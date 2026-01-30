import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import os
import time
from cutter import ImageCutter

class ImageCutterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Automatic Image Cutter")
        self.root.geometry("600x450")
        
        self.cutter = ImageCutter()
        
        self.input_dir = tk.StringVar()
        self.output_dir = tk.StringVar()
        
        self._setup_ui()
        
    def _setup_ui(self):
        # Input Folder Selection
        input_frame = tk.LabelFrame(self.root, text="Input Folder", padx=10, pady=10)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        tk.Entry(input_frame, textvariable=self.input_dir, width=50).pack(side=tk.LEFT, padx=(0, 10))
        tk.Button(input_frame, text="Browse...", command=self.select_input_folder).pack(side=tk.LEFT)
        
        # Output Folder Selection
        output_frame = tk.LabelFrame(self.root, text="Output Folder", padx=10, pady=10)
        output_frame.pack(fill="x", padx=10, pady=5)
        
        tk.Entry(output_frame, textvariable=self.output_dir, width=50).pack(side=tk.LEFT, padx=(0, 10))
        tk.Button(output_frame, text="Browse...", command=self.select_output_folder).pack(side=tk.LEFT)
        
        # Control Buttons
        btn_frame = tk.Frame(self.root, pady=20)
        btn_frame.pack()
        
        self.btn_process = tk.Button(btn_frame, text="START CUTTING", command=self.start_processing_thread, 
                                     bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), padx=20, pady=10)
        self.btn_process.pack()
        
        # Progress
        self.progress_frame = tk.Frame(self.root, padx=10, pady=10)
        self.progress_frame.pack(fill="x")
        
        self.lbl_status = tk.Label(self.progress_frame, text="Ready", anchor="w")
        self.lbl_status.pack(fill="x")
        
        self.progress = ttk.Progressbar(self.progress_frame, orient=tk.HORIZONTAL, length=100, mode='determinate')
        self.progress.pack(fill="x", pady=5)

        # Log
        log_frame = tk.LabelFrame(self.root, text="Log", padx=5, pady=5)
        log_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.log_text = tk.Text(log_frame, height=5, state='disabled', font=("Consolas", 9))
        self.log_text.pack(fill="both", expand=True)

    def log(self, message):
        self.root.after(0, self._log_thread_safe, message)

    def _log_thread_safe(self, message):
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
        
    def select_input_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.input_dir.set(folder)
            
    def select_output_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_dir.set(folder)

    def start_processing_thread(self):
        input_path = self.input_dir.get()
        output_path = self.output_dir.get()
        
        if not input_path or not os.path.exists(input_path):
            messagebox.showerror("Error", "Please select a valid input folder.")
            return
            
        if not output_path:
            messagebox.showerror("Error", "Please select an output folder.")
            return
            
        threading.Thread(target=self.process_images, args=(input_path, output_path), daemon=True).start()

    def process_images(self, input_dir, output_dir):
        self.btn_process.config(state='disabled')
        self.progress['value'] = 0
        self.log("Starting process...")
        
        valid_extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.tiff')
        image_files = [f for f in os.listdir(input_dir) if f.lower().endswith(valid_extensions)]
        
        total = len(image_files)
        if total == 0:
            self.log("No images found in input folder.")
            self.root.after(0, messagebox.showinfo, "Info", "No images found.")
            self.root.after(0, lambda: self.btn_process.config(state='normal'))
            return

        for i, filename in enumerate(image_files):
            full_path = os.path.join(input_dir, filename)
            self.log(f"Processing ({i+1}/{total}): {filename}")
            
            # Update status
            self.root.after(0, lambda msg=f"Processing {filename}...": self.lbl_status.config(text=msg))
            
            try:
                img = self.cutter.load_image(full_path)
                if img is not None:
                    boxes = self.cutter.detect_boundaries(img)
                    self.log(f"  > Detected {len(boxes)} panels.")
                    
                    if boxes:
                        panels = self.cutter.split_image(img, boxes)
                        # Save directly to text output_dir, no subfolder
                        base_name = os.path.splitext(filename)[0]
                        
                        saved = self.cutter.save_panels(panels, output_dir, base_name)
                        self.log(f"  > Saved {len(saved)} panels to {output_dir}")
                else:
                    self.log(f"  > FAILED to load {filename}")
            except Exception as e:
                 self.log(f"  > ERROR: {e}")

            # Update progress
            progress_val = ((i + 1) / total) * 100
            self.root.after(0, lambda v=progress_val: self.progress.configure(value=v))
        
        self.log("Done.")
        self.root.after(0, lambda: self.lbl_status.config(text="Completed"))
        self.root.after(0, lambda: self.btn_process.config(state='normal'))
        self.root.after(0, lambda: messagebox.showinfo("Success", f"Processed {total} images."))

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageCutterGUI(root)
    root.mainloop()
