"""
Модуль для генерации PDF-отчетов с графиками и данными о проходных баллах.
"""

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import io
from datetime import datetime
from typing import Dict, List


def register_fonts():
    """
    Регистрирует шрифты для поддержки кириллицы.
    Если системные шрифты не найдены, использует стандартные reportlab шрифты.
    """
    try:
        # Пытаемся зарегистрировать системные шрифты для macOS
        pdfmetrics.registerFont(TTFont('DejaVuSans', '/System/Library/Fonts/Supplemental/DejaVuSans.ttf'))
        pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', '/System/Library/Fonts/Supplemental/DejaVuSans-Bold.ttf'))
        return 'DejaVuSans'
    except:
        try:
            # Пытаемся найти шрифты в стандартных местах для Linux
            pdfmetrics.registerFont(TTFont('DejaVuSans', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
            pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
            return 'DejaVuSans'
        except:
            # Если не удалось найти системные шрифты, используем Helvetica (без полной поддержки кириллицы)
            return 'Helvetica'


def create_chart(history_by_day: Dict[str, List[Dict]]) -> io.BytesIO:
    """
    Создает график истории проходных баллов.

    Args:
        history_by_day: Словарь с историей проходных баллов по дням

    Returns:
        BytesIO объект с изображением графика
    """
    programs = ['PM', 'IVT', 'ITSS', 'IB']
    days = sorted(history_by_day.keys())

    plt.figure(figsize=(10, 6))

    colors_map = {'PM': '#007bff', 'IVT': '#28a745', 'ITSS': '#ffc107', 'IB': '#dc3545'}

    for program in programs:
        scores = []
        for day in days:
            entries = history_by_day[day]
            entry = next((e for e in entries if e['program'] == program), None)
            if entry and entry['passing_score'] is not None:
                scores.append(entry['passing_score'])
            else:
                scores.append(None)

        # Filter out None values for plotting
        valid_days = [days[i] for i in range(len(days)) if scores[i] is not None]
        valid_scores = [s for s in scores if s is not None]

        if valid_scores:
            plt.plot(valid_days, valid_scores, marker='o', label=program, color=colors_map.get(program, '#000000'))

    plt.xlabel('День', fontsize=12)
    plt.ylabel('Проходной балл', fontsize=12)
    plt.title('Динамика проходных баллов', fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    # Save to BytesIO
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', dpi=150)
    img_buffer.seek(0)
    plt.close()

    return img_buffer


def create_bar_chart(stats: Dict[str, Dict]) -> io.BytesIO:
    """
    Создает столбчатую диаграмму со статистикой по приоритетам.

    Args:
        stats: Словарь со статистикой

    Returns:
        BytesIO объект с изображением графика
    """
    programs = list(stats.keys())
    priority_1 = [stats[p]['priority_1'] for p in programs]
    priority_2 = [stats[p]['priority_2'] for p in programs]
    priority_3 = [stats[p]['priority_3'] for p in programs]
    priority_4 = [stats[p]['priority_4'] for p in programs]

    x = range(len(programs))
    width = 0.2

    plt.figure(figsize=(10, 6))
    plt.bar([i - 1.5*width for i in x], priority_1, width, label='Приоритет 1', color='#007bff')
    plt.bar([i - 0.5*width for i in x], priority_2, width, label='Приоритет 2', color='#28a745')
    plt.bar([i + 0.5*width for i in x], priority_3, width, label='Приоритет 3', color='#ffc107')
    plt.bar([i + 1.5*width for i in x], priority_4, width, label='Приоритет 4', color='#dc3545')

    plt.xlabel('Программа', fontsize=12)
    plt.ylabel('Количество заявлений', fontsize=12)
    plt.title('Статистика по приоритетам', fontsize=14, fontweight='bold')
    plt.xticks(x, programs)
    plt.legend()
    plt.tight_layout()

    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', dpi=150)
    img_buffer.seek(0)
    plt.close()

    return img_buffer


def generate_pdf_report(
    results: Dict[str, Dict],
    stats: Dict[str, Dict],
    history_by_day: Dict[str, List[Dict]],
    admitted_details: Dict[str, List[Dict]],
    filename: str = "report.pdf"
) -> str:
    """
    Генерирует PDF-отчет с данными о проходных баллах.

    Args:
        results: Результаты расчета проходных баллов
        stats: Статистика по приоритетам
        history_by_day: История проходных баллов
        admitted_details: Детали зачисленных абитуриентов
        filename: Имя выходного файла

    Returns:
        Путь к созданному PDF файлу
    """
    # Регистрируем шрифты
    font_name = register_fonts()

    # Создаем документ
    doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
    story = []

    # Настройка стилей
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontName=font_name if font_name == 'DejaVuSans' else 'Helvetica-Bold',
        fontSize=24,
        textColor=colors.HexColor('#007bff'),
        alignment=TA_CENTER,
        spaceAfter=30
    )

    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontName=font_name if font_name == 'DejaVuSans' else 'Helvetica-Bold',
        fontSize=16,
        textColor=colors.HexColor('#333333'),
        spaceAfter=12
    )

    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontName=font_name if font_name == 'DejaVuSans' else 'Helvetica',
        fontSize=10
    )

    # Заголовок
    title = Paragraph(f"Отчет о проходных баллах<br/>Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}", title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))

    # Таблица с проходными баллами
    heading = Paragraph("Текущие проходные баллы", heading_style)
    story.append(heading)

    table_data = [['Программа', 'Проходной балл', 'Зачислено', 'Мест']]
    for program, data in results.items():
        score = str(data['passing_score'])
        table_data.append([
            program,
            score,
            str(data['admitted_count']),
            str(data['seats'])
        ])

    table = Table(table_data, colWidths=[1.5*inch, 2*inch, 1.5*inch, 1.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#007bff')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), font_name if font_name == 'DejaVuSans' else 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (0, 1), (-1, -1), font_name if font_name == 'DejaVuSans' else 'Helvetica'),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.5*inch))

    # График истории проходных баллов
    if history_by_day:
        heading = Paragraph("История проходных баллов", heading_style)
        story.append(heading)

        chart_buffer = create_chart(history_by_day)
        chart_img = Image(chart_buffer, width=8*inch, height=4.8*inch)
        story.append(chart_img)
        story.append(PageBreak())

    # Статистика по приоритетам (соответствует п. 14.e ТЗ)
    heading = Paragraph("Статистика по образовательным программам", heading_style)
    story.append(heading)

    # Формируем таблицу согласно требованиям п. 14.e
    stats_data = [
        ['Показатель', 'ПМ', 'ИВТ', 'ИТСС', 'ИБ'],
        ['Общее кол-во заявлений',
         str(stats['PM']['total_applications']),
         str(stats['IVT']['total_applications']),
         str(stats['ITSS']['total_applications']),
         str(stats['IB']['total_applications'])],
        ['Количество мест на ОП', '40', '50', '30', '20'],
        ['Кол-во заявлений 1-го приоритета',
         str(stats['PM']['priority_1']),
         str(stats['IVT']['priority_1']),
         str(stats['ITSS']['priority_1']),
         str(stats['IB']['priority_1'])],
        ['Кол-во заявлений 2-го приоритета',
         str(stats['PM']['priority_2']),
         str(stats['IVT']['priority_2']),
         str(stats['ITSS']['priority_2']),
         str(stats['IB']['priority_2'])],
        ['Кол-во заявлений 3-го приоритета',
         str(stats['PM']['priority_3']),
         str(stats['IVT']['priority_3']),
         str(stats['ITSS']['priority_3']),
         str(stats['IB']['priority_3'])],
        ['Кол-во заявлений 4-го приоритета',
         str(stats['PM']['priority_4']),
         str(stats['IVT']['priority_4']),
         str(stats['ITSS']['priority_4']),
         str(stats['IB']['priority_4'])],
        ['Кол-во зачисленных 1-го приоритета',
         str(stats['PM']['admitted_priority_1']),
         str(stats['IVT']['admitted_priority_1']),
         str(stats['ITSS']['admitted_priority_1']),
         str(stats['IB']['admitted_priority_1'])],
        ['Кол-во зачисленных 2-го приоритета',
         str(stats['PM']['admitted_priority_2']),
         str(stats['IVT']['admitted_priority_2']),
         str(stats['ITSS']['admitted_priority_2']),
         str(stats['IB']['admitted_priority_2'])],
        ['Кол-во зачисленных 3-го приоритета',
         str(stats['PM']['admitted_priority_3']),
         str(stats['IVT']['admitted_priority_3']),
         str(stats['ITSS']['admitted_priority_3']),
         str(stats['IB']['admitted_priority_3'])],
        ['Кол-во зачисленных 4-го приоритета',
         str(stats['PM']['admitted_priority_4']),
         str(stats['IVT']['admitted_priority_4']),
         str(stats['ITSS']['admitted_priority_4']),
         str(stats['IB']['admitted_priority_4'])]
    ]

    stats_table = Table(stats_data, colWidths=[2.5*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#007bff')),
        ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#28a745')),  # Выделяем строку с количеством мест
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('TEXTCOLOR', (0, 2), (-1, 2), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),  # Первая колонка выравнивание влево
        ('FONTNAME', (0, 0), (-1, 0), font_name if font_name == 'DejaVuSans' else 'Helvetica-Bold'),
        ('FONTNAME', (0, 2), (-1, 2), font_name if font_name == 'DejaVuSans' else 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 1), (-1, 1), colors.beige),
        ('BACKGROUND', (0, 3), (-1, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (0, 1), (-1, -1), font_name if font_name == 'DejaVuSans' else 'Helvetica'),
    ]))
    story.append(stats_table)
    story.append(Spacer(1, 0.3*inch))

    # График статистики
    bar_chart_buffer = create_bar_chart(stats)
    bar_chart_img = Image(bar_chart_buffer, width=8*inch, height=4.8*inch)
    story.append(bar_chart_img)
    story.append(PageBreak())

    # Списки зачисленных по программам
    for program, details in admitted_details.items():
        if not details:
            continue

        heading = Paragraph(f"Зачисленные на программу {program}", heading_style)
        story.append(heading)

        admitted_data = [['№', 'ID', 'Сумма', 'Физика/ИКТ', 'Русский', 'Математика', 'ИД']]
        for idx, applicant in enumerate(details[:20], 1):  # Ограничение 20 записей на программу
            admitted_data.append([
                str(idx),
                str(applicant['id']),
                str(applicant['total']),
                str(applicant['physics']),
                str(applicant['russian']),
                str(applicant['math']),
                str(applicant['achievement'])
            ])

        admitted_table = Table(admitted_data, colWidths=[0.5*inch, 1*inch, 1*inch, 1.2*inch, 1*inch, 1.2*inch, 0.8*inch])
        admitted_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#28a745')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), font_name if font_name == 'DejaVuSans' else 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), font_name if font_name == 'DejaVuSans' else 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
        ]))
        story.append(admitted_table)
        story.append(Spacer(1, 0.3*inch))

    # Генерируем PDF
    doc.build(story)

    return filename
