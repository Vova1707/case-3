from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import os
from datetime import datetime
from typing import Dict, List


def register_fonts():
    font_paths = [
        ('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 'ArialUnicode'),
        ('/System/Library/Fonts/Supplemental/Arial.ttf', 'Arial'),
        ('/System/Library/Fonts/Supplemental/Verdana.ttf', 'Verdana'),
    ]
    
    linux_paths = [
        ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'DejaVuSans'),
        ('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', 'LiberationSans'),
    ]
    
    all_paths = font_paths + linux_paths
    selected_name = None
    
    for path, name in all_paths:
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont(name, path))
                
                bold_name = f"{name}-Bold"
                bold_paths = [
                    path.replace('.ttf', ' Bold.ttf'),
                    path.replace('.ttf', 'Bold.ttf'),
                    path.replace('Regular.ttf', 'Bold.ttf'),
                    path.replace('Unicode.ttf', ' Bold.ttf'),
                ]
                
                bold_path_found = None
                for bp in bold_paths:
                    if os.path.exists(bp):
                        bold_path_found = bp
                        break
                
                if bold_path_found:
                    pdfmetrics.registerFont(TTFont(bold_name, bold_path_found))
                else:
                    pdfmetrics.registerFont(TTFont(bold_name, path))
                
                from reportlab.pdfbase.pdfmetrics import registerFontFamily
                registerFontFamily(name, normal=name, bold=bold_name, italic=name, boldItalic=bold_name)
                
                selected_name = name
                
                try:
                    from matplotlib import font_manager
                    import matplotlib.pyplot as plt
                    font_manager.fontManager.addfont(path)
                    if bold_path_found:
                        font_manager.fontManager.addfont(bold_path_found)
                    
                    prop = font_manager.FontProperties(fname=path)
                    real_family_name = prop.get_name()
                    
                    plt.rcParams['font.family'] = real_family_name
                    plt.rcParams['font.sans-serif'] = [real_family_name, 'Arial', 'DejaVu Sans', 'sans-serif']
                    plt.rcParams['axes.unicode_minus'] = False
                except Exception:
                    pass
                
                break
            except Exception:
                continue
    
    if not selected_name:
        return 'Helvetica'
    
    return selected_name


def setup_matplotlib_fonts(font_name='sans-serif'):
    try:
        if plt.rcParams['font.sans-serif'] and plt.rcParams['font.sans-serif'][0] == font_name:
            return
            
        plt.rcParams['font.family'] = 'sans-serif'
        if font_name and font_name != 'Helvetica' and font_name != 'sans-serif':
            plt.rcParams['font.sans-serif'] = [font_name, 'Arial', 'Verdana', 'DejaVu Sans', 'sans-serif']
        else:
            plt.rcParams['font.sans-serif'] = ['Arial', 'Verdana', 'DejaVu Sans', 'sans-serif']
        plt.rcParams['axes.unicode_minus'] = False
    except Exception:
        pass


def create_chart(history_by_day: Dict[str, List[Dict]], font_name: str = 'sans-serif') -> io.BytesIO:
    try:
        setup_matplotlib_fonts(font_name)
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

        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=150)
        img_buffer.seek(0)
        plt.close()

        return img_buffer
    except Exception as e:
        print(f"Error creating chart: {e}")
        return None


def create_bar_chart(stats: Dict[str, Dict], font_name: str = 'sans-serif') -> io.BytesIO:
    try:
        setup_matplotlib_fonts(font_name)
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
    except Exception as e:
        print(f"Error creating bar chart: {e}")
        return None


def generate_pdf_report(
    results: Dict[str, Dict],
    stats: Dict[str, Dict],
    history_by_day: Dict[str, List[Dict]],
    admitted_details: Dict[str, List[Dict]],
    filename: str = "report.pdf"
) -> str:
    font_name = register_fonts()
    bold_font = f"{font_name}-Bold" if font_name != 'Helvetica' else 'Helvetica-Bold'
    
    doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
    story = []

    styles = getSampleStyleSheet()
    
    for style_name in styles.byName:
        styles.byName[style_name].fontName = font_name
        if hasattr(styles.byName[style_name], 'wordWrap'):
            styles.byName[style_name].wordWrap = 'CJK'

    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontName=bold_font,
        fontSize=24,
        textColor=colors.HexColor('#007bff'),
        alignment=TA_CENTER,
        spaceAfter=30
    )

    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontName=bold_font,
        fontSize=16,
        textColor=colors.HexColor('#333333'),
        spaceAfter=12
    )

    title = Paragraph(f"Отчет о проходных баллах<br/>Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}", title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))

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
        ('FONTNAME', (0, 0), (-1, 0), bold_font),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (0, 1), (-1, -1), font_name),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.5*inch))

    if history_by_day:
        heading = Paragraph("История проходных баллов", heading_style)
        story.append(heading)

        chart_buffer = create_chart(history_by_day, font_name)
        chart_img = Image(chart_buffer, width=8*inch, height=4.8*inch)
        story.append(chart_img)
        story.append(PageBreak())

    heading = Paragraph("Статистика по образовательным программам", heading_style)
    story.append(heading)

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
        ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#28a745')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('TEXTCOLOR', (0, 2), (-1, 2), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), bold_font),
        ('FONTNAME', (0, 2), (-1, 2), bold_font),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 1), (-1, 1), colors.beige),
        ('BACKGROUND', (0, 3), (-1, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (0, 1), (-1, -1), font_name),
    ]))
    story.append(stats_table)
    story.append(Spacer(1, 0.3*inch))

    bar_chart_buffer = create_bar_chart(stats, font_name)
    bar_chart_img = Image(bar_chart_buffer, width=8*inch, height=4.8*inch)
    story.append(bar_chart_img)
    story.append(PageBreak())

    for program, details in admitted_details.items():
        if not details:
            continue

        heading = Paragraph(f"Зачисленные на программу {program}", heading_style)
        story.append(heading)

        admitted_data = [['№', 'ID', 'Сумма', 'Физика/ИКТ', 'Русский', 'Математика', 'ИД']]
        for idx, applicant in enumerate(details[:20], 1):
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
            ('FONTNAME', (0, 0), (-1, 0), bold_font),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), font_name),
        ]))
        story.append(admitted_table)
        story.append(Spacer(1, 0.3*inch))

    doc.build(story)

    return filename
