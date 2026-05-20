import pymupdf

def extract(file):
    text = ""
    doc = pymupdf.open(file)
    pages = []
    for page_num, page in enumerate(doc):
        text = page.get_text()
        pages.append({
            'text' : text,
            'page': page_num + 1, 
            'source': file
        })
    return pages