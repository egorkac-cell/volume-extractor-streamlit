import streamlit as st
import pandas as pd
import tempfile
import os
from extract_improved import improved_extract_pdf

st.set_page_config(
    page_title="Извлечение объемов строительных работ",
    page_icon="🏗️",
    layout="wide"
)

st.title("🏗️ Извлечение объемов строительных работ")
st.markdown("""
Приложение для извлечения данных о объемах строительных работ из PDF файлов.
""")

st.markdown("---")

uploaded_file = st.file_uploader(
    "📁 Выберите PDF файл",
    type=["pdf"],
    help="Загрузите PDF файл со сметой для анализа"
)

if uploaded_file is not None:
    st.info(f"Файл загружен: {uploaded_file.name}")
    
    if st.button("⚙️ Анализировать", type="primary"):
        with st.spinner("🔍 Анализируем PDF..."):
            try:
                # Создаем временный файл
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                    tmp_file.write(uploaded_file.read())
                    tmp_file_path = tmp_file.name
                
                # Обрабатываем файл
                result = improved_extract_pdf(tmp_file_path)
                
                # Удаляем временный файл
                os.unlink(tmp_file_path)
                
                if result and len(result) > 0:
                    st.success(f"✅ Анализ завершен! Найдено записей: {len(result)}")
                    
                    # Преобразуем в DataFrame
                    df = pd.DataFrame(result)
                    
                    # Отображаем таблицу
                    st.markdown("### 📊 Результаты экстракции")
                    st.dataframe(df, use_container_width=True, height=400)
                    
                    # Кнопка скачивания
                    csv = df.to_csv(index=False, encoding='utf-8-sig')
                    st.download_button(
                        label="💾 Скачать результаты (CSV)",
                        data=csv,
                        file_name="construction_volumes.csv",
                        mime="text/csv"
                    )
                    
                    # Статистика
                    st.markdown("### 📊 Статистика")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Всего записей", len(df))
                    with col2:
                        st.metric("Колонок", len(df.columns))
                    with col3:
                        st.metric("Страниц", df['page'].nunique() if 'page' in df.columns else "N/A")
                else:
                    st.warning("⚠️ Данные не найдены в файле")
            
            except Exception as e:
                st.error(f"❌ Ошибка при обработке: {str(e)}")
else:
    st.info("👆 Загрузите PDF файл для начала анализа")
