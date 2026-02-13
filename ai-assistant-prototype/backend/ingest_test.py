import os
from pypdf import PdfReader

def test_pdf_extraction(file_path):
    print(f"Testing extraction for: {file_path}")
    try:
        reader = PdfReader(file_path)
        print(f"Number of pages: {len(reader.pages)}")
        
        # Try extracting text from the first page
        if len(reader.pages) > 0:
            page = reader.pages[0]
            text = page.extract_text()
            print("--- First Page Text Preview ---")
            print(text[:500])
            print("-------------------------------")
            
            if not text.strip():
                print("WARNING: No text extracted. The PDF might be a scanned image.")
            else:
                print("SUCCESS: Text extracted successfully.")
        else:
            print("PDF has no pages.")
            
    except Exception as e:
        print(f"ERROR: Failed to read PDF. Reason: {e}")

if __name__ == "__main__":
    # Test with a file from the parent directory
    # Adjust the filename as needed based on what's available
    target_pdf = "../../F5 Protection Surtension ATMOS.pdf"
    
    if os.path.exists(target_pdf):
        test_pdf_extraction(target_pdf)
    else:
        print(f"File not found: {target_pdf}")
        # List files to verify path
        print(f"Current Dir: {os.getcwd()}")
        print("Files in grandparent dir:")
        try:
             print(os.listdir("../../")[:10])
        except:
             print("Cannot list grandparent dir")
