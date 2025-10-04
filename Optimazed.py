from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.utils import ImageReader
import os

def optimize_scale_for_page(segment_width, segment_height, page_width, page_height, margin=0.02):
    """
    Calculate the optimal scale factor to maximize image size on page while maintaining aspect ratio
    """
    # Calculate available space after margins
    available_width = page_width * (1 - 2 * margin)
    available_height = page_height * (1 - 2 * margin)
    
    # Calculate scale factors for width and height
    scale_x = available_width / segment_width
    scale_y = available_height / segment_height
    
    # Use the smaller scale to maintain aspect ratio and fit within page
    optimal_scale = min(scale_x, scale_y)
    
    return optimal_scale

def png_to_multipage_pdf_optimized(input_png, output_pdf, pages_per_row, pages_per_column, 
                                  overlap_percent, margin_percent=2, page_size=A4):
    """
    Convert a PNG image to a PDF with optimized scaling to fill pages as much as possible
    
    Args:
        input_png (str): Path to input PNG file
        output_pdf (str): Path to output PDF file
        pages_per_row (int): Number of horizontal splits
        pages_per_column (int): Number of vertical splits
        page_size (tuple): PDF page size (default: A4)
        overlap_percent (float): Percentage of overlap between pages
        margin_percent (float): Minimum margin as percentage of page size (default: 2%)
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
        
        # Create each page with overlapping regions
        for row in range(pages_per_column):
            for col in range(pages_per_row):
                # Calculate crop coordinates with overlap
                left = max(0, col * segment_width - col * overlap_x)
                upper = max(0, row * segment_height - row * overlap_y)
                right = min(width, left + segment_width)
                lower = min(height, upper + segment_height)
                
                # Get actual segment dimensions (might be smaller at edges)
                actual_segment_width = right - left
                actual_segment_height = lower - upper
                
                # Calculate optimal scale for this specific segment
                optimal_scale = optimize_scale_for_page(
                    actual_segment_width, actual_segment_height, 
                    pdf_width, pdf_height, margin_percent/100
                )
                
                # Calculate scaled dimensions
                scaled_width = actual_segment_width * optimal_scale
                scaled_height = actual_segment_height * optimal_scale
                
                # Center the image on the page
                x_pos = (pdf_width - scaled_width) / 2
                y_pos = (pdf_height - scaled_height) / 2
                
                # Crop the segment
                segment = img.crop((left, upper, right, lower))
                segment_reader = ImageReader(segment)
                
                # Add to PDF
                c.drawImage(segment_reader, x_pos, y_pos, scaled_width, scaled_height)
                
                # Optional: Add page info
                # c.setFont("Helvetica", 8)
                # c.drawString(10, 10, f"Page {row+1}-{col+1} | Scale: {optimal_scale:.2f}x")
                
                c.showPage()
        
        c.save()
    
    print(f"PDF created successfully: {output_pdf}")
    print(f"Image split into {pages_per_row * pages_per_column} pages with {overlap_percent}% overlap")
    print(f"Each page optimized to use maximum available space")

# Version with automatic orientation detection
def png_to_multipage_pdf_smart_orientation(input_png, output_pdf, pages_per_row, pages_per_column, 
                                          overlap_percent, margin_percent=2):
    """
    Smart version that automatically chooses page orientation based on segment aspect ratio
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
        
        # Calculate segment aspect ratio
        segment_aspect_ratio = segment_width / segment_height
        
        # Choose page orientation based on segment aspect ratio
        if segment_aspect_ratio > 1:
            # Wider than tall - use landscape
            page_size = (A4[1], A4[0])  # Swap width and height
            print("Using landscape orientation for better fit")
        else:
            # Taller than wide - use portrait
            page_size = A4
            print("Using portrait orientation for better fit")
        
        # Create PDF
        c = canvas.Canvas(output_pdf, pagesize=page_size)
        pdf_width, pdf_height = page_size
        
        for row in range(pages_per_column):
            for col in range(pages_per_row):
                # Calculate crop coordinates with overlap
                left = max(0, col * segment_width - col * overlap_x)
                upper = max(0, row * segment_height - row * overlap_y)
                right = min(width, left + segment_width)
                lower = min(height, upper + segment_height)
                
                actual_segment_width = right - left
                actual_segment_height = lower - upper
                
                # Calculate optimal scale
                optimal_scale = optimize_scale_for_page(
                    actual_segment_width, actual_segment_height, 
                    pdf_width, pdf_height, margin_percent/100
                )
                
                scaled_width = actual_segment_width * optimal_scale
                scaled_height = actual_segment_height * optimal_scale
                
                # Center the image
                x_pos = (pdf_width - scaled_width) / 2
                y_pos = (pdf_height - scaled_height) / 2
                
                # Crop and add to PDF
                segment = img.crop((left, upper, right, lower))
                segment_reader = ImageReader(segment)
                
                c.drawImage(segment_reader, x_pos, y_pos, scaled_width, scaled_height)
                c.showPage()
        
        c.save()
    
    print(f"PDF created successfully: {output_pdf}")

# Advanced version with fill-to-bounds option
def png_to_multipage_pdf_fill_bounds(input_png, output_pdf, pages_per_row, pages_per_column, overlap_percent, 
                                   page_size=A4, fill_method="fit", margin=10):
    """
    Advanced version with different fill methods
    
    Args:
        fill_method: "fit" (maintain aspect ratio), "fill" (stretch to fill), "width" (fill width), "height" (fill height)
        margin: Fixed margin in points (alternative to percentage)
    """
    
    with Image.open(input_png) as img:
        img = img.convert('RGB')
        width, height = img.size
        
        # Calculate overlap
        overlap_x = int(width * (overlap_percent / 100))
        overlap_y = int(height * (overlap_percent / 100))
        
        segment_width = (width + overlap_x * (pages_per_row - 1)) // pages_per_row
        segment_height = (height + overlap_y * (pages_per_column - 1)) // pages_per_column
        
        c = canvas.Canvas(output_pdf, pagesize=page_size)
        pdf_width, pdf_height = page_size
        
        for row in range(pages_per_column):
            for col in range(pages_per_row):
                left = max(0, col * segment_width - col * overlap_x)
                upper = max(0, row * segment_height - row * overlap_y)
                right = min(width, left + segment_width)
                lower = min(height, upper + segment_height)
                
                actual_segment_width = right - left
                actual_segment_height = lower - upper
                
                # Calculate available space
                available_width = pdf_width - 2 * margin
                available_height = pdf_height - 2 * margin
                
                # Apply different fill methods
                if fill_method == "fit":
                    # Maintain aspect ratio, fit within bounds
                    scale_x = available_width / actual_segment_width
                    scale_y = available_height / actual_segment_height
                    scale = min(scale_x, scale_y)
                    scaled_width = actual_segment_width * scale
                    scaled_height = actual_segment_height * scale
                    
                elif fill_method == "fill":
                    # Stretch to fill exactly (distorts aspect ratio)
                    scaled_width = available_width
                    scaled_height = available_height
                    
                elif fill_method == "width":
                    # Fill available width, maintain aspect ratio for height
                    scale = available_width / actual_segment_width
                    scaled_width = available_width
                    scaled_height = actual_segment_height * scale
                    
                elif fill_method == "height":
                    # Fill available height, maintain aspect ratio for width
                    scale = available_height / actual_segment_height
                    scaled_width = actual_segment_width * scale
                    scaled_height = available_height
                
                # Center the image
                x_pos = margin + (available_width - scaled_width) / 2
                y_pos = margin + (available_height - scaled_height) / 2
                
                segment = img.crop((left, upper, right, lower))
                segment_reader = ImageReader(segment)
                
                c.drawImage(segment_reader, x_pos, y_pos, scaled_width, scaled_height)
                
                # Add fill method info
                # c.setFont("Helvetica", 8)
                # c.drawString(10, 10, f"Fill: {fill_method} | Scale: {scale:.2f}x" if fill_method != "fill" else f"Fill: {fill_method}")
                
                c.showPage()
        
        c.save()
    
    print(f"PDF created with '{fill_method}' fill method: {output_pdf}")

# Example usage
if __name__ == "__main__":

    inputPath = "input/BluePrinceCUp.png" 
    outputPath = "output/"
    outputDefaultFileName = "output"
    outputDefaultFileExt = ".pdf"
    pages_per_row = 3
    pages_per_column = 4
    overlap_percent = 2
    margin_percent = 2
    margin = 20 
    # Basic optimized version
    png_to_multipage_pdf_optimized(inputPath, outputPath + outputDefaultFileName + "optimized" + outputDefaultFileExt, 
                                  pages_per_row, pages_per_column, 
                                  overlap_percent, margin_percent)
    
    # Smart orientation version
    png_to_multipage_pdf_smart_orientation(inputPath, outputPath + outputDefaultFileName + "smart" + outputDefaultFileExt, 
                                          pages_per_row, pages_per_column, 
                                          overlap_percent)
    
    # Different fill methods
    png_to_multipage_pdf_fill_bounds(inputPath, outputPath + outputDefaultFileName + "fit" + outputDefaultFileExt, pages_per_row, pages_per_column, 
                                          overlap_percent,
                                   fill_method="fit", margin=margin)
    
    png_to_multipage_pdf_fill_bounds(inputPath, outputPath + outputDefaultFileName + "width" + outputDefaultFileExt, pages_per_row, pages_per_column, 
                                          overlap_percent,
                                   fill_method="width", margin=margin)