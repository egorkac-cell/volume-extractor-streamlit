import fitz  # PyMuPDF
import re
from typing import List, Dict

def improved_extract_pdf(pdf_path: str) -> List[Dict]:
    """
    Извлекает данные о строительных объемах из PDF файла.
    
    Args:
        pdf_path: Путь к PDF файлу
        
    Returns:
        Список словарей с извлеченными данными
    """
    results = []
    
    try:
        doc = fitz.open(pdf_path)
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            
            # Паттерны для поиска данных
            # Ищем номера позиций, наименования работ и объемы
            lines = text.split('\n')
            
            for i, line in enumerate(lines):
                # Пропускаем пустые строки
                if not line.strip():
                    continue
                    
                # Простой паттерн: номер, название, объем
                # Например: "1.1 Земляные работы 1000 м3"
                match = re.search(r'^([\d\.]+)\s+(.+?)\s+([\d,\.]+)\s*(\S+)?$', line.strip())
                
                if match:
                    position = match.group(1)
                    description = match.group(2).strip()
                    volume = match.group(3).replace(',', '.')
                    unit = match.group(4) if match.group(4) else ''
                    
                    results.append({
                        'page': page_num + 1,
                        'position': position,
                        'description': description,
                        'volume': volume,
                        'unit': unit
                    })
        
        doc.close()
        
    except Exception as e:
        print(f"Ошибка при обработке PDF: {str(e)}")
    
    return results
