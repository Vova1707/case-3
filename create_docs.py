from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_documentation():
    doc = Document()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run('\n\n\n\nКОМАНДНЫЙ КЕЙС №3\n«АНАЛИЗ ПОСТУПЛЕНИЯ»')
    run.bold = True
    run.font.size = Pt(24)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run('\nПрограммный продукт для автоматизации анализа списков абитуриентов')
    run.font.size = Pt(16)

    team = doc.add_paragraph()
    team.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = team.add_run('\n\n\n\n\nВыполнили члены команды:\n[ФИО Участника 1]\n[ФИО Участника 2]\n[ФИО Участника 3]')
    run.font.size = Pt(12)

    doc.add_page_break()

    doc.add_heading('1. Обоснование выбора программных средств', level=1)
    doc.add_paragraph(
        'Для разработки системы был выбран язык программирования Python и фреймворк FastAPI. '
        'Основные причины выбора:'
    )
    doc.add_paragraph('Python: высокая скорость разработки и богатая экосистема библиотек для работы с данными.', style='List Bullet')
    doc.add_paragraph('FastAPI: обеспечивает высокую производительность и автоматическую генерацию API-документации.', style='List Bullet')
    doc.add_paragraph('SQLAlchemy: обеспечивает удобное взаимодействие с базой данных через ORM.', style='List Bullet')

    doc.add_heading('2. Структурная и функциональная схемы', level=1)
    doc.add_paragraph('Система разделена на логические слои: API, бизнес-логика (алгоритмы), доступ к данным (БД) и интерфейс (шаблоны).')

    doc.add_heading('3. Блок-схема работы основного алгоритма', level=1)
    doc.add_paragraph('Основной алгоритм распределения мест и расчета проходных баллов включает следующие шаги:')
    
    steps = [
        ('Начало', 'Инициализация процесса расчета.'),
        ('Загрузка данных', 'Получение всех абитуриентов, подавших оригиналы документов, из базы данных.'),
        ('Сортировка', 'Ранжирование абитуриентов по убыванию суммарного балла (ЕГЭ + ИД). При равенстве баллов приоритет отдается профильному предмету (Математика).'),
        ('Инициализация мест', 'Установка доступного количества мест для каждой программы (ПМ: 40, ИВТ: 50, ИТСС: 30, ИБ: 20).'),
        ('Цикл по абитуриентам', 'Проход по отсортированному списку абитуриентов.'),
        ('Проверка приоритетов', 'Для каждого абитуриента проверяются его заявления в порядке приоритета (от 1 до 4).'),
        ('Условие зачисления', 'Если на выбранной программе есть свободное место, абитуриент зачисляется на неё, и поиск по его остальным приоритетам прекращается.'),
        ('Обновление счетчика', 'Количество свободных мест на программе уменьшается на 1.'),
        ('Расчет проходного балла', 'После распределения всех мест проходной балл определяется как минимальный балл среди зачисленных на программу.'),
        ('Сохранение', 'Запись результатов в базу данных и сохранение истории для графиков.'),
        ('Конец', 'Завершение процесса и готовность к формированию отчетов.')
    ]
    
    for i, (title, desc) in enumerate(steps, 1):
        p = doc.add_paragraph(style='List Number')
        run = p.add_run(f'{title}: ')
        run.bold = True
        p.add_run(desc)

    doc.add_paragraph('\nДля построения блок-схемы рекомендуется использовать инструменты: Draw.io, Lucidchart или Miro.')
    doc.add_paragraph('\n(Место для вставки изображения блок-схемы)')

    doc.add_heading('4. Описание и аргументация СУБД', level=1)
    doc.add_paragraph(
        'В качестве системы управления базами данных выбрана реляционная СУБД SQLite (с возможностью легкого перехода на PostgreSQL). '
        'Аргументация выбора:'
    )
    doc.add_paragraph('Целостность данных: поддержка внешних ключей (foreign keys) обеспечивает связь между абитуриентами и их заявлениями.', style='List Bullet')
    doc.add_paragraph('Транзакционность: ACID-соответствие гарантирует надежность сохранения результатов распределения.', style='List Bullet')
    doc.add_paragraph('Производительность: использование индексов по полям total_score и program_name ускоряет расчеты и выборку данных.', style='List Bullet')

    doc.add_heading('5. Схема базы данных', level=1)
    doc.add_paragraph('Схема базы данных спроектирована по принципам нормализации и включает следующие сущности:')
    
    entities = [
        ('Applicants (Абитуриенты)', 'Хранит персональные данные, баллы ЕГЭ (математика, физика/информатика, русский язык), индивидуальные достижения и наличие оригинала документа.'),
        ('Applications (Заявления)', 'Хранит информацию о выбранных программах и их приоритетах для каждого абитуриента (связь Many-to-One к Applicants).'),
        ('PassingScoreHistory (История баллов)', 'Хранит результаты расчетов проходных баллов по датам для визуализации динамики.')
    ]
    
    for title, desc in entities:
        p = doc.add_paragraph(style='List Bullet')
        run = p.add_run(f'{title}: ')
        run.bold = True
        p.add_run(desc)

    doc.add_paragraph('\nДля визуализации схемы (ER-диаграммы) можно использовать Mermaid Live Editor со следующим кодом:')
    
    code_block = doc.add_paragraph()
    code_block.style = 'No Spacing'
    run = code_block.add_run('erDiagram\n'
                             '    Applicant ||--o{ Application : has\n'
                             '    Applicant {\n'
                             '        int id PK\n'
                             '        string full_name\n'
                             '        int total\n'
                             '        boolean has_original\n'
                             '    }\n'
                             '    Application {\n'
                             '        int id PK\n'
                             '        int applicant_id FK\n'
                             '        string program_name\n'
                             '        int priority\n'
                             '    }')
    run.font.name = 'Courier New'
    run.font.size = Pt(9)

    doc.add_page_break()
    doc.add_heading('6. Скриншоты и отчеты', level=1)
    doc.add_paragraph('(Место для скриншотов интерфейса)')

    doc.save('Documentation.docx')
    print("Documentation.docx updated with detailed descriptions.")

if __name__ == "__main__":
    create_documentation()
