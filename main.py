from PIL import Image
import img2pdf
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.utils import ImageReader
import os
import math

def png_to_multipage_pdf(input_png, output_pdf, pages_per_row=2, pages_per_column=2, page_size=A4):
    """
    Convert a PNG image to a PDF with the image split across multiple pages
    
    Args:
        input_png (str): Path to input PNG file
        output_pdf (str): Path to output PDF file
        pages_per_row (int): Number of horizontal splits
        pages_per_column (int): Number of vertical splits
        page_size (tuple): PDF page size (default: A4)
    """
    
    # Open the image
    with Image.open(input_png) as img:
        img = img.convert('RGB')
        width, height = img.size
        
        # Calculate the size of each segment
        segment_width = width // pages_per_row
        segment_height = height // pages_per_column
        
        # Create PDF
        c = canvas.Canvas(output_pdf, pagesize=page_size)
        pdf_width, pdf_height = page_size
        
        # Calculate scaling to fit segment on PDF page
        scale_x = pdf_width / segment_width
        scale_y = pdf_height / segment_height
        scale = min(scale_x, scale_y) * 0.9  # 90% to add some margin
        
        scaled_segment_width = segment_width * scale
        scaled_segment_height = segment_height * scale
        
        # Calculate position to center the image on page
        x_pos = (pdf_width - scaled_segment_width) / 2
        y_pos = (pdf_height - scaled_segment_height) / 2
        
        # Create each page
        for row in range(pages_per_column):
            for col in range(pages_per_row):
                # Calculate crop coordinates
                left = col * segment_width
                upper = row * segment_height
                right = left + segment_width
                lower = upper + segment_height
                
                # Crop the segment
                segment = img.crop((left, upper, right, lower))
                
                # Convert to ImageReader for reportlab
                segment_reader = ImageReader(segment)
                
                # Add to PDF
                c.drawImage(segment_reader, x_pos, y_pos, 
                           scaled_segment_width, scaled_segment_height)
                c.showPage()
        
        c.save()
    
    print(f"PDF created successfully: {output_pdf}")
    print(f"Image split into {pages_per_row * pages_per_column} pages")

# Example usage
if __name__ == "__main__":
    # Convert PNG to PDF with 2x2 grid (4 pages total)
    png_to_multipage_pdf("input/BluePrinceCUp.png", "output/output.pdf", pages_per_row=3, pages_per_column=3)
    
    # For a different grid size, e.g., 3x2 (6 pages total)
    # png_to_multipage_pdf("input.png", "output.pdf", pages_per_row=3, pages_per_column=2)