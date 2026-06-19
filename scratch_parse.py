import os
import json
from bs4 import BeautifulSoup

def extract_section_data():
    file_path = "Ecommax 10 – Ecommax.html"
    with open(file_path, 'r', encoding='utf-8') as f:
        html = f.read()

    soup = BeautifulSoup(html, 'html.parser')
    
    main_content = soup.find('div', {'data-elementor-type': 'wp-page'})
    if not main_content:
        main_content = soup.find('main')
    if not main_content:
        main_content = soup.body
        
    sections = main_content.find_all('section', recursive=False)
    if not sections:
        sections = soup.find_all('div', class_=lambda c: c and 'elementor-top-section' in c)
        
    output = []
    for i, sec in enumerate(sections[:5]):
        sec_data = {
            "section_index": i + 1,
            "text": " ".join(sec.stripped_strings)[:200],
            "images": [img.get('src') for img in sec.find_all('img')[:2]]
        }
        output.append(sec_data)
        
    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    extract_section_data()
