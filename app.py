import gradio as gr
from src.cutter import ImageCutter
import zipfile
import io
import os
import tempfile
from PIL import Image

# Initialize the image cutter
cutter = ImageCutter()

def process_single_image(image):
    """
    Process a single uploaded image and return cut panels.
    
    Args:
        image: PIL Image from Gradio
        
    Returns:
        List of PIL Images for Gradio Gallery
    """
    if image is None:
        return []
    
    # Use the new PIL-based method
    panels = cutter.cut_image_from_pil(image)
    
    return panels

def process_zip_batch(zip_file):
    """
    Process multiple images from a ZIP file and return a ZIP with all panels.
    
    Args:
        zip_file: Uploaded ZIP file containing images
        
    Returns:
        Tuple of (status_message, output_zip_path)
    """
    if zip_file is None:
        return "❌ Please upload a ZIP file", None
    
    try:
        # Create output ZIP in memory
        output_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_file.name, 'r') as input_zip:
            with zipfile.ZipFile(output_buffer, 'w', zipfile.ZIP_DEFLATED) as output_zip:
                
                image_files = [f for f in input_zip.namelist() 
                              if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff'))
                              and not f.startswith('__MACOSX')]
                
                if not image_files:
                    return "❌ No valid images found in ZIP file", None
                
                total_panels = 0
                processed_count = 0
                
                for img_name in image_files:
                    try:
                        # Read image from ZIP
                        img_data = input_zip.read(img_name)
                        pil_image = Image.open(io.BytesIO(img_data))
                        
                        # Process image
                        panels = cutter.cut_image_from_pil(pil_image)
                        
                        # Get base name without extension
                        base_name = os.path.splitext(os.path.basename(img_name))[0]
                        
                        # Save each panel to output ZIP
                        for i, panel in enumerate(panels):
                            panel_name = f"{base_name}_panel_{i+1:02d}.png"
                            
                            # Convert PIL to bytes
                            panel_buffer = io.BytesIO()
                            panel.save(panel_buffer, format='PNG')
                            panel_bytes = panel_buffer.getvalue()
                            
                            # Write to output ZIP
                            output_zip.writestr(panel_name, panel_bytes)
                            total_panels += 1
                        
                        processed_count += 1
                        
                    except Exception as e:
                        print(f"Error processing {img_name}: {e}")
                        continue
        
        # Save output ZIP to temporary file (cross-platform)
        temp_dir = tempfile.gettempdir()
        output_path = os.path.join(temp_dir, "cut_panels.zip")
        with open(output_path, 'wb') as f:
            f.write(output_buffer.getvalue())
        
        status = f"✅ Success! Processed {processed_count} images → {total_panels} panels"
        return status, output_path
        
    except Exception as e:
        return f"❌ Error: {str(e)}", None

# Create Gradio interface with tabs
with gr.Blocks(title="Automatic Image Cutter") as demo:
    gr.Markdown("# 🖼️ Automatic Image Cutter")
    gr.Markdown(
        """
        Automatically detect and split images containing multiple panels (manhwa, manga, comics).
        Choose between **Single Image** mode or **Batch ZIP** mode.
        """
    )
    
    with gr.Tabs():
        # Tab 1: Single Image Processing
        with gr.Tab("📄 Single Image"):
            gr.Markdown("Upload one image and view the cut panels in the gallery.")
            
            with gr.Row():
                with gr.Column():
                    single_input = gr.Image(
                        type="pil",
                        label="Upload Image",
                        sources=["upload", "clipboard"]
                    )
                    single_btn = gr.Button("Cut Image into Panels", variant="primary")
                
                with gr.Column():
                    single_output = gr.Gallery(
                        label="Cut Panels",
                        show_label=True,
                        columns=2,
                        rows=2,
                        object_fit="contain",
                        height="auto"
                    )
            
            single_btn.click(
                fn=process_single_image,
                inputs=single_input,
                outputs=single_output
            )
        
        # Tab 2: Batch ZIP Processing
        with gr.Tab("📦 Batch ZIP"):
            gr.Markdown(
                """
                ### Batch Processing Instructions:
                1. **Create a ZIP file** containing all your images (PNG, JPG, etc.)
                2. **Upload the ZIP file** below
                3. Click **Process Batch**
                4. **Download the output ZIP** with all cut panels
                """
            )
            
            with gr.Row():
                with gr.Column():
                    zip_input = gr.File(
                        label="Upload ZIP File",
                        file_types=[".zip"],
                        type="filepath"
                    )
                    batch_btn = gr.Button("Process Batch", variant="primary", size="lg")
                
                with gr.Column():
                    batch_status = gr.Textbox(
                        label="Status",
                        placeholder="Upload a ZIP file and click Process Batch",
                        interactive=False
                    )
                    zip_output = gr.File(
                        label="Download Cut Panels (ZIP)",
                        interactive=False
                    )
            
            batch_btn.click(
                fn=process_zip_batch,
                inputs=zip_input,
                outputs=[batch_status, zip_output]
            )
    
    gr.Markdown("### 📝 How it works:")
    gr.Markdown(
        """
        The algorithm detects panels by finding content boundaries separated by white gaps or lines.
        - **Single Image Mode**: View results instantly in the gallery
        - **Batch ZIP Mode**: Process multiple images at once, download all panels as ZIP
        """
    )

# Launch the app
if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
