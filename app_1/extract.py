import fitz

def extract(pdf_path):
    doc = fitz.open(pdf_path)
    pages=[]
    for page_num, page in enumerate(doc):
        text = page.get_text()
        pages.append({
            "text": text,
            "page": page_num + 1,
            "source": pdf_path 
        })
    return pages