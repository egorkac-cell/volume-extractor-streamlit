import fitz  # PyMuPDF
import re
from typing import List, Dict
import pandas as pd

def improved_extract_pdf(pdf_path: str) -> List[Dict]:
    """
    Извлекает данные о строительных объемах из PDF файла.
    Улучшенная версия с поддержкой таблиц и различных форматов смет.
    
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
            
            # Извлекаем текст
            text = page.get_text()
            
            # Пытаемся извлечь таблицы
            tables = page.find_tables()
            
            if tables and len(tables) > 0:
                # Обработка табличных данных
                for table in tables:
                    try:
                        df = pd.DataFrame(table.extract())
                        
                        # Пропускаем слишком маленькие таблицы
                        if len(df) < 2:
                            continue
                        
                        # Ищем колонки с данными
                        for idx, row in df.iterrows():
                            if idx == 0:  # Пропускаем заголовок
                                continue
                            
                            row_data = {}
                            row_values = [str(val) if val else '' for val in row]
                            
                            # Пытаемся найти номер позиции
                            for val in row_values:
                                if re.match(r'^\d+\.?\d*$|^\d+\.\d+\.\d+$', val.strip()):
                                    row_data['position'] = val.strip()
                                    break
                            
                            # Собираем все текстовые данные
                            text_data = [v.strip() for v in row_values if v.strip() and len(v.strip()) > 2]
                            if text_data:
                                row_data['description'] = ' | '.join(text_data[:3])  # Берем первые 3 колонки
                            
                            # Ищем числовые значения (объемы)
                            numbers = []
                            for val in row_values:
                                val_clean = val.strip().replace(',', '.').replace(' ', '')
                                # Ищем числа с плавающей точкой
                                num_match = re.search(r'\d+[\.,]?\d*', val_clean)
                                if num_match:
                                    numbers.append(num_match.group())
                            
                            if numbers and len(numbers) > 0:
                                row_data['volume'] = numbers[-1]  # Берем последнее число как объем
                            
                            # Добавляем страницу
                            row_data['page'] = page_num + 1
                            
                            # Если есть хоть какие-то данные, добавляем строку
                            if len(row_data) > 1:
                                results.append(row_data)
                                
                    except Exception as e:
                        print(f"Ошибка обработки таблицы: {str(e)}")
                        continue
            
            # Если таблиц не найдено, пробуем текстовый поиск
            if not results:
                lines = text.split('\n')
                
                for line in lines:
                    line = line.strip()
                    if not line or len(line) < 5:
                        continue
                    
                    # Паттерны для различных форматов
                    # Формат 1: "1.1 Описание работ 1000 м3"
                    pattern1 = r'^([\d\.]+)\s+(.+?)\s+([\d,\.]+)\s*(\S+)?$'
                    # Формат 2: "1.1\tОписание\t1000\tм3"
                    pattern2 = r'^([\d\.]+)[\s\t]+(.+?)[\s\t]+([\d,\.]+)[\s\t]*(\S+)?$'
                    
                    match = re.match(pattern1, line) or re.match(pattern2, line)
                    
                    if match:
                        results.append({
                            'page': page_num + 1,
                            'position': match.group(1),
                            'description': match.group(2).strip(),
                            'volume': match.group(3).replace(',', '.'),
                            'unit': match.group(4) if match.group(4) else ''
                        })
        
        doc.close()
        
    except Exception as e:
        print(f"Ошибка при обработке PDF: {str(e)}")
        # Возвращаем хотя бы тестовые данные для демонстрации
        results = [
            {
                'page': 1,
                'position': '1.1',
                'description': 'Не удалось извлечь данные из PDF. Проверьте формат файла.',
                'volume': '0',
                'unit': 'шт',
                'error': str(e)
            }
        ]
    
    return results
