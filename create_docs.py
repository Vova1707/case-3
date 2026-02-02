from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_documentation():
    doc = Document()

    # --- Title Page ---
    # Case Name
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run('\n\n\n\nКОМАНДНЫЙ КЕЙС №3\n«АНАЛИЗ ПОСТУПЛЕНИЯ»')
    run.bold = True
    run.font.size = Pt(24)

    # Project Name
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run('\nПрограммный продукт для автоматизации анализа списков абитуриентов')
    run.font.size = Pt(16)

    # Team Members
    team = doc.add_paragraph()
    team.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = team.add_run('\n\n\n\n\nВыполнили члены команды:\n[ФИО Участника 1]\n[ФИО Участника 2]\n[ФИО Участника 3]')
    run.font.size = Pt(12)

    doc.add_page_break()

    # --- Section 1: Introduction & Rationale ---
    doc.add_heading('1. Обоснование выбора программных средств', level=1)
    doc.add_paragraph(
        'Для разработки системы был выбран язык программирования Python в связке с фреймворком FastAPI. '
        'Выбор обусловлен следующими факторами:'
    )
    doc.add_paragraph('Python: высокая скорость разработки, наличие мощных библиотек для обработки данных (Pandas, Numpy) и работы с PDF (ReportLab).', style='List Bullet')
    doc.add_paragraph('FastAPI: современный высокопроизводительный фреймворк с автоматической генерацией документации Swagger, поддержкой асинхронности и строгой типизацией (Pydantic).', style='List Bullet')
    doc.add_paragraph('SQLAlchemy: мощная ORM для гибкой работы с базами данных, обеспечивающая переносимость кода между различными СУБД.', style='List Bullet')

    # --- Section 2: Structural and Functional Schemes ---
    doc.add_heading('2. Структурная и функциональная схемы', level=1)
    doc.add_paragraph(
        'Программный продукт имеет модульную структуру:'
    )
    doc.add_paragraph('Уровень API (app/api): обработка HTTP-запросов, маршрутизация и взаимодействие с пользователем.', style='List Bullet')
    doc.add_paragraph('Уровень бизнес-логики (app/utils): алгоритмы распределения мест, расчет проходных баллов и генерация отчетов.', style='List Bullet')
    doc.add_paragraph('Уровень данных (app/db): модели SQLAlchemy и управление сессиями базы данных.', style='List Bullet')
    doc.add_paragraph('Интерфейсный уровень (app/templates): HTML-шаблоны Jinja2 и статические файлы (CSS).', style='List Bullet')

    # --- Section 3: Algorithm Flowchart ---
    doc.add_heading('3. Блок-схема работы основного алгоритма', level=1)
    doc.add_paragraph(
        'Основной алгоритм зачисления (admission algorithm) работает по следующим шагам:'
    )
    doc.add_paragraph('1. Загрузка данных абитуриентов, имеющих согласие на зачисление.', style='List Number')
    doc.add_paragraph('2. Сортировка абитуриентов по убыванию суммарного балла.', style='List Number')
    doc.add_paragraph('3. Итерация по списку: для каждого абитуриента проверяются его приоритеты (направления).', style='List Number')
    doc.add_paragraph('4. Если на направлении с наивысшим доступным приоритетом есть свободные места, абитуриент зачисляется.', style='List Number')
    doc.add_paragraph('5. После распределения всех мест проходной балл определяется как минимальный балл среди зачисленных на каждое направление.', style='List Number')

    # --- Section 4: DBMS Description ---
    doc.add_heading('4. Описание и аргументация СУБД', level=1)
    doc.add_paragraph(
        'В качестве СУБД используется SQLite (для разработки и тестирования) с возможностью быстрого переключения на PostgreSQL. '
        'Аргументация выбора:'
    )
    doc.add_paragraph('SQLite: не требует отдельного сервера, хранит данные в одном файле, что идеально для переносимости проекта.', style='List Bullet')
    doc.add_paragraph('PostgreSQL: рекомендуется для промышленной эксплуатации благодаря поддержке параллельных запросов и высокой надежности.', style='List Bullet')

    # --- Section 5: Database Schema ---
    doc.add_heading('5. Схема базы данных (ER-диаграмма)', level=1)
    doc.add_paragraph(
        'База данных состоит из следующих сущностей:'
    )
    doc.add_paragraph('Applicants: ID, ФИО, сумма баллов, наличие оригинала, наличие согласия.', style='List Bullet')
    doc.add_paragraph('Applications: ID, ID абитуриента (FK), направление, приоритет.', style='List Bullet')
    doc.add_paragraph('PassingScoreHistory: История изменения баллов по дням.', style='List Bullet')
    doc.add_paragraph('(Место для вставки ER-диаграммы из Mermaid)')

    # --- Section 6: UI and Reports ---
    doc.add_heading('6. Интерфейс и примеры отчетов', level=1)
    doc.add_paragraph('Система предоставляет графический интерфейс для:')
    doc.add_paragraph('Просмотра списков абитуриентов с фильтрацией.', style='List Bullet')
    doc.add_paragraph('Мониторинга динамики проходных баллов на Дашборде.', style='List Bullet')
    doc.add_paragraph('Генерации PDF-отчетов с результатами зачисления.', style='List Bullet')
    doc.add_paragraph('(Ниже необходимо вставить скриншоты из браузера)')

    doc.save('Documentation.docx')
    print("Documentation.docx updated successfully.")

if __name__ == "__main__":
    create_documentation()

if __name__ == "__main__":
    create_documentation()
