from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.utils import ImageReader
import os

def png_to_multipage_pdf_with_overlap(input_png, output_pdf, pages_per_row=2, pages_per_column=2, page_size=A4, overlap_percent=3):
    """
    Convert a PNG image to a PDF with the image split across multiple pages with overlapping
    
    Args:
        input_png (str): Path to input PNG file
        output_pdf (str): Path to output PDF file
        pages_per_row (int): Number of horizontal splits
        pages_per_column (int): Number of vertical splits
        page_size (tuple): PDF page size (default: A4)
        overlap_percent (float): Percentage of overlap between pages (default: 3%)
    """
    
    # Open the image
    with Image.open(input_png) as img:
        img = img.convert('RGB')
        width, height = img.size
        
        # Calculate overlap in pixels
        overlap_x = int(width * (overlap_percent / 100))
        overlap_y = int(height * (overlap_percent / 100))
        
        # Calculate the size of each segment including overlap
        segment_width = (width + overlap_x * (pages_per_row - 1)) // pages_per_row
        segment_height = (height + overlap_y * (pages_per_column - 1)) // pages_per_column
        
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
        
        # Create each page with overlapping regions
        for row in range(pages_per_column):
            for col in range(pages_per_row):
                # Calculate crop coordinates with overlap
                left = max(0, col * segment_width - col * overlap_x)
                upper = max(0, row * segment_height - row * overlap_y)
                right = min(width, left + segment_width)
                lower = min(height, upper + segment_height)
                
                print(f"Page {row}_{col}: Crop box ({left}, {upper}, {right}, {lower})")
                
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
    print(f"Image split into {pages_per_row * pages_per_column} pages with {overlap_percent}% overlap")

# Alternative version that shows overlap boundaries (useful for debugging)
def png_to_multipage_pdf_with_overlap_visual(input_png, output_pdf, pages_per_row=2, pages_per_column=2, page_size=A4, overlap_percent=3):
    """
    Version with visual indicators of overlap regions
    """
    
    with Image.open(input_png) as img:
        img = img.convert('RGB')
        width, height = img.size
        
        # Calculate overlap in pixels
        overlap_x = int(width * (overlap_percent / 100))
        overlap_y = int(height * (overlap_percent / 100))
        
        # Calculate the size of each segment including overlap
        segment_width = (width + overlap_x * (pages_per_row - 1)) // pages_per_row
        segment_height = (height + overlap_y * (pages_per_column - 1)) // pages_per_column
        
        # Create PDF
        c = canvas.Canvas(output_pdf, pagesize=page_size)
        pdf_width, pdf_height = page_size
        
        # Calculate scaling
        scale_x = pdf_width / segment_width
        scale_y = pdf_height / segment_height
        scale = min(scale_x, scale_y) * 0.9
        
        scaled_segment_width = segment_width * scale
        scaled_segment_height = segment_height * scale
        
        x_pos = (pdf_width - scaled_segment_width) / 2
        y_pos = (pdf_height - scaled_segment_height) / 2
        
        for row in range(pages_per_column):
            for col in range(pages_per_row):
                # Calculate crop coordinates with overlap
                left = max(0, col * segment_width - col * overlap_x)
                upper = max(0, row * segment_height - row * overlap_y)
                right = min(width, left + segment_width)
                lower = min(height, upper + segment_height)
                
                # Crop the segment
                segment = img.crop((left, upper, right, lower))
                segment_reader = ImageReader(segment)
                
                # Add to PDF
                c.drawImage(segment_reader, x_pos, y_pos, 
                           scaled_segment_width, scaled_segment_height)
                
                # Add overlap indicator text
                c.setFont("Helvetica", 8)
                c.drawString(10, 10, f"Page {row+1}-{col+1} | Overlap: {overlap_percent}%")
                
                # Draw overlap boundary lines (optional)
                c.setStrokeColorRGB(1, 0, 0)  # Red color
                c.setLineWidth(1)
                
                # Left overlap boundary (for columns > 0)
                if col > 0:
                    overlap_line_x = x_pos + (overlap_x * scale)
                    c.line(overlap_line_x, y_pos, overlap_line_x, y_pos + scaled_segment_height)
                
                # Right overlap boundary (for columns < pages_per_row-1)
                if col < pages_per_row - 1:
                    overlap_line_x = x_pos + scaled_segment_width - (overlap_x * scale)
                    c.line(overlap_line_x, y_pos, overlap_line_x, y_pos + scaled_segment_height)
                
                # Top overlap boundary (for rows > 0)
                if row > 0:
                    overlap_line_y = y_pos + (overlap_y * scale)
                    c.line(x_pos, overlap_line_y, x_pos + scaled_segment_width, overlap_line_y)
                
                # Bottom overlap boundary (for rows < pages_per_column-1)
                if row < pages_per_column - 1:
                    overlap_line_y = y_pos + scaled_segment_height - (overlap_y * scale)
                    c.line(x_pos, overlap_line_y, x_pos + scaled_segment_width, overlap_line_y)
                
                c.showPage()
        
        c.save()
    
    print(f"PDF created successfully: {output_pdf}")
    print(f"Image split into {pages_per_row * pages_per_column} pages with {overlap_percent}% overlap")

# Example usage
if __name__ == "__main__":
    # Convert PNG to PDF with 2x2 grid and 3% overlap
    inputPath = "input/BluePrinceCUp.png" 
    outputPath = "output/output.pdf"
    png_to_multipage_pdf_with_overlap(inputPath, outputPath, 
                                     pages_per_row=4, pages_per_column=4, 
                                     overlap_percent=1)
    
    # For a different overlap percentage
    # png_to_multipage_pdf_with_overlap("input.png", "output.pdf", 
    #                                  pages_per_row=3, pages_per_column=2, 
    #                                  overlap_percent=5)
    
    # For visual version with overlap indicators
    # png_to_multipage_pdf_with_overlap_visual("input.png", "visual_output.pdf", 
    #                                         pages_per_row=2, pages_per_column=2, 
    #                                         overlap_percent=3)