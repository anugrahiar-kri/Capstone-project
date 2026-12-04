import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import sys
import io
import os

# Fix console encoding
os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

docx_folder = Path(r'C:\Users\vamaurya\Downloads\Capstone-project\untitled folder')
output_folder = Path(r'C:\Users\vamaurya\Downloads\Capstone\Capstone1\docs-extracted')
output_folder.mkdir(exist_ok=True)

for doc_num in [5, 6, 7, 8, 9]:
    files = list(docx_folder.glob(f'*0{doc_num}*.docx'))
    if files:
        docx_path = files[0]
        print(f'Extracting Document {doc_num}: {docx_path.name}')
        
        try:
            with zipfile.ZipFile(docx_path, 'r') as zip_ref:
                xml_content = zip_ref.read('word/document.xml')
                
            # Parse XML and extract text
            root = ET.fromstring(xml_content)
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            
            # Get all text elements
            paragraphs = []
            for para in root.findall('.//w:p', ns):
                para_text = ''.join([t.text or '' for t in para.findall('.//w:t', ns)])
                if para_text.strip():
                    paragraphs.append(para_text)
            
            full_text = '\n'.join(paragraphs)
            
            output_file = output_folder / f'doc0{doc_num}.txt'
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(full_text)
            
            print(f'  → Saved {len(full_text)} characters\n')
        except Exception as e:
            print(f'  Error: {e}\n')

print('Extraction complete!')
