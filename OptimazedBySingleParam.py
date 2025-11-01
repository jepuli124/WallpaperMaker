from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
import math

def calculate_optimal_grid(image_width, image_height, fixed_dimension, is_fixed_rows=True):
    """
    Calculate the optimal grid dimensions when one dimension is fixed
    
    Args:
        image_width, image_height: Original image dimensions
        fixed_dimension: Fixed number of rows or columns
        is_fixed_rows: True if fixed_dimension is rows, False if columns
    """
    aspect_ratio = image_width / image_height
    
    if is_fixed_rows:
        # Fixed number of rows, calculate optimal columns
        fixed_rows = fixed_dimension
        # Calculate columns based on aspect ratio and page orientation
        optimal_cols = max(1, round(fixed_rows * aspect_ratio * (A4[1]/A4[0])))  # Account for page aspect ratio
        return optimal_cols, fixed_rows
    else:
        # Fixed number of columns, calculate optimal rows
        fixed_cols = fixed_dimension
        # Calculate rows based on aspect ratio and page orientation
        optimal_rows = max(1, round(fixed_cols / aspect_ratio * (A4[0]/A4[1])))  # Account for page aspect ratio
        return fixed_cols, optimal_rows

def png_to_multipage_pdf_single_param(input_png, output_pdf, fixed_value, is_rows=True, 
                                     overlap_percent=3, margin_percent=2):
    """
    Convert PNG to multi-page PDF using a single parameter (rows or columns)
    
    Args:
        input_png (str): Path to input PNG file
        output_pdf (str): Path to output PDF file
        fixed_value (int): Fixed number of rows or columns
        is_rows (bool): True if fixed_value is number of rows, False if columns
        overlap_percent (float): Percentage of overlap between pages
        margin_percent (float): Minimum margin as percentage of page size
    """
    
    # Open the image
    with Image.open(input_png) as img:
        img = img.convert('RGB')
        width, height = img.size
        
        # Calculate optimal grid dimensions
        pages_per_row, pages_per_column = calculate_optimal_grid(width, height, fixed_value, is_rows)
        
        print(f"Original image: {width}x{height} pixels")
        print(f"Grid: {pages_per_row} columns x {pages_per_column} rows")
        print(f"Total pages: {pages_per_row * pages_per_column}")
        
        # Calculate overlap in pixels
        overlap_x = int(width * (overlap_percent / 100))
        overlap_y = int(height * (overlap_percent / 100))
        
        # Calculate the size of each segment including overlap
        segment_width = (width + overlap_x * (pages_per_row - 1)) // pages_per_row
        segment_height = (height + overlap_y * (pages_per_column - 1)) // pages_per_column
        
        # Choose page orientation based on segment aspect ratio
        segment_aspect_ratio = segment_width / segment_height
        page_aspect_ratio = A4[0] / A4[1]  # Portrait A4
        
        if segment_aspect_ratio > page_aspect_ratio:
            # Segment is wider than page - use landscape
            page_size = (A4[1], A4[0])  # Landscape
            print("Using landscape orientation")
        else:
            # Segment is taller than page - use portrait
            page_size = A4  # Portrait
            print("Using portrait orientation")
        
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
                
                # Get actual segment dimensions
                actual_segment_width = right - left
                actual_segment_height = lower - upper
                
                # Calculate optimal scale to maximize image on page
                available_width = pdf_width * (1 - 2 * margin_percent/100)
                available_height = pdf_height * (1 - 2 * margin_percent/100)
                
                scale_x = available_width / actual_segment_width
                scale_y = available_height / actual_segment_height
                optimal_scale = min(scale_x, scale_y)
                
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
                
                # Add page info, Usually not wanted
                # c.setFont("Helvetica", 10)
                # c.drawString(20, 20, f"Page {row+1}-{col+1}")
                
                c.showPage()
        
        c.save()
    
    print(f"PDF created successfully: {output_pdf}")
    print(f"Overlap: {overlap_percent}% | Margin: {margin_percent}%")

# Alternative version that tries to make segments as square as possible
def png_to_multipage_pdf_square_optimized(input_png, output_pdf, fixed_value, is_rows=True,
                                         overlap_percent=3, margin_percent=2):
    """
    Version that tries to make segments as square as possible for better page utilization
    """
    
    with Image.open(input_png) as img:
        img = img.convert('RGB')
        width, height = img.size
        
        # Calculate the other dimension to make segments as square as possible
        if is_rows:
            fixed_rows = fixed_value
            # Calculate columns to make segments square-ish
            target_aspect_ratio = A4[0] / A4[1]  # Page aspect ratio
            optimal_cols = max(1, round(fixed_rows * (width/height) * target_aspect_ratio))
            pages_per_row, pages_per_column = optimal_cols, fixed_rows
        else:
            fixed_cols = fixed_value
            # Calculate rows to make segments square-ish
            target_aspect_ratio = A4[0] / A4[1]  # Page aspect ratio
            optimal_rows = max(1, round(fixed_cols / (width/height) / target_aspect_ratio))
            pages_per_row, pages_per_column = fixed_cols, optimal_rows
        
        print(f"Original image: {width}x{height} pixels")
        print(f"Grid: {pages_per_row} columns x {pages_per_column} rows")
        print(f"Total pages: {pages_per_row * pages_per_column}")
        
        # Calculate overlap in pixels
        overlap_x = int(width * (overlap_percent / 100))
        overlap_y = int(height * (overlap_percent / 100))
        
        # Calculate segment size
        segment_width = (width + overlap_x * (pages_per_row - 1)) // pages_per_row
        segment_height = (height + overlap_y * (pages_per_column - 1)) // pages_per_column
        
        # Choose page orientation
        segment_aspect_ratio = segment_width / segment_height
        if abs(segment_aspect_ratio - 1) < 0.2:  # Close to square
            # For square segments, use whatever gives better fit
            page_usage_portrait = min(A4[0]/segment_width, A4[1]/segment_height)
            page_usage_landscape = min(A4[1]/segment_width, A4[0]/segment_height)
            page_size = A4 if page_usage_portrait >= page_usage_landscape else (A4[1], A4[0])
        else:
            page_size = (A4[1], A4[0]) if segment_aspect_ratio > 1 else A4
        
        print(f"Segment size: {segment_width}x{segment_height} pixels")
        print(f"Using {'landscape' if page_size[0] > page_size[1] else 'portrait'} orientation")
        
        # Create PDF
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
                
                # Maximize scale
                available_width = pdf_width * (1 - 2 * margin_percent/100)
                available_height = pdf_height * (1 - 2 * margin_percent/100)
                
                scale_x = available_width / actual_segment_width
                scale_y = available_height / actual_segment_height
                optimal_scale = min(scale_x, scale_y)
                
                scaled_width = actual_segment_width * optimal_scale
                scaled_height = actual_segment_height * optimal_scale
                
                x_pos = (pdf_width - scaled_width) / 2
                y_pos = (pdf_height - scaled_height) / 2
                
                segment = img.crop((left, upper, right, lower))
                segment_reader = ImageReader(segment)
                
                c.drawImage(segment_reader, x_pos, y_pos, scaled_width, scaled_height)
                c.showPage()
        
        c.save()
    
    print(f"PDF created: {output_pdf}")

# Example usage
if __name__ == "__main__":

    fileName = "d.jpg"
    inputPath = "input/" + fileName
    outputPath = "output/"
    outputDefaultFileName = "output"
    outputDefaultFileExt = ".pdf"

    fixed_value = 3 # pages in one side 
    overlap_percent = 1
    margin_percent = 0
    # Fixed number of rows (3 rows, auto-calculate columns)
    png_to_multipage_pdf_single_param(inputPath, outputPath+ outputDefaultFileName + "rows" + outputDefaultFileExt, 
                                     fixed_value=fixed_value, is_rows=True,
                                     overlap_percent=overlap_percent, margin_percent=margin_percent)
    
    # Fixed number of columns (4 columns, auto-calculate rows)
    png_to_multipage_pdf_single_param(inputPath, outputPath+ outputDefaultFileName + "columns" + outputDefaultFileExt, 
                                     fixed_value=fixed_value, is_rows=False,
                                     overlap_percent=overlap_percent, margin_percent=margin_percent)
    
    # Square-optimized version
    png_to_multipage_pdf_square_optimized(inputPath, outputPath+ outputDefaultFileName + "square" + outputDefaultFileExt, 
                                         fixed_value=fixed_value, is_rows=True,
                                         overlap_percent=overlap_percent, margin_percent=margin_percent)