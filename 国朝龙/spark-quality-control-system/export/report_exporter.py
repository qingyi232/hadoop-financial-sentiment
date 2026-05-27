#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
报告导出模块 - 支持导出PDF和Excel格式
"""

import logging
import os
import io
from datetime import datetime
from typing import Dict, Any, Optional

class ReportExporter:
    """报告导出器，支持PDF和Excel格式"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.export_dir = os.path.join('data', 'exports')
        os.makedirs(self.export_dir, exist_ok=True)
        
    def export_pdf(self, report_data: Dict[str, Any]) -> Optional[bytes]:
        """导出报告为PDF格式"""
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import cm
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            
            # 注册中文字体
            try:
                # Windows系统字体路径
                font_paths = [
                    'C:/Windows/Fonts/simhei.ttf',
                    'C:/Windows/Fonts/simsun.ttc',
                    'C:/Windows/Fonts/msyh.ttc',
                    '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
                    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                ]
                
                font_registered = False
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                        font_registered = True
                        break
                        
                if not font_registered:
                    self.logger.warning("未找到中文字体，PDF可能显示乱码")
                    chinese_font = 'Helvetica'
                else:
                    chinese_font = 'ChineseFont'
            except Exception as e:
                self.logger.warning(f"注册中文字体失败: {str(e)}")
                chinese_font = 'Helvetica'
            
            # 创建PDF缓冲区
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4, 
                                   rightMargin=2*cm, leftMargin=2*cm,
                                   topMargin=2*cm, bottomMargin=2*cm)
            
            # 样式
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'ChineseTitle',
                parent=styles['Title'],
                fontName=chinese_font,
                fontSize=18,
                spaceAfter=30,
                alignment=1
            )
            heading_style = ParagraphStyle(
                'ChineseHeading',
                parent=styles['Heading2'],
                fontName=chinese_font,
                fontSize=14,
                spaceBefore=20,
                spaceAfter=10
            )
            body_style = ParagraphStyle(
                'ChineseBody',
                parent=styles['Normal'],
                fontName=chinese_font,
                fontSize=10,
                leading=16,
                spaceAfter=10
            )
            
            # 构建文档内容
            story = []
            
            # 标题
            title = report_data.get('title', '金融市场分析报告')
            story.append(Paragraph(title, title_style))
            
            # 日期
            report_date = report_data.get('date', datetime.now().strftime('%Y-%m-%d'))
            story.append(Paragraph(f"报告日期: {report_date}", body_style))
            story.append(Spacer(1, 20))
            
            # 执行摘要
            content = report_data.get('content', {})
            if 'executive_summary' in content or 'executive_summary' in report_data:
                story.append(Paragraph("一、执行摘要", heading_style))
                summary = content.get('executive_summary', report_data.get('executive_summary', ''))
                story.append(Paragraph(summary, body_style))
            
            # 市场概况
            market_overview = content.get('market_overview', {})
            if market_overview:
                story.append(Paragraph("二、市场概况", heading_style))
                
                sentiment = market_overview.get('sentiment', {})
                if sentiment:
                    sentiment_text = f"舆情分析: 总数据量 {sentiment.get('total_count', 0)} 条，" \
                                   f"平均情感得分 {sentiment.get('avg_sentiment_score', 0):.2f}，" \
                                   f"正面 {sentiment.get('positive_count', 0)} 条，" \
                                   f"负面 {sentiment.get('negative_count', 0)} 条"
                    story.append(Paragraph(sentiment_text, body_style))
                    
                risk = market_overview.get('risk', {})
                if risk:
                    risk_text = f"风险分析: 平均风险得分 {risk.get('avg_risk_score', 0):.2f}，" \
                               f"高风险 {risk.get('high_count', 0)} 只，" \
                               f"中风险 {risk.get('medium_count', 0)} 只，" \
                               f"低风险 {risk.get('low_count', 0)} 只"
                    story.append(Paragraph(risk_text, body_style))
            
            # 高风险股票
            high_risk_stocks = content.get('high_risk_stocks', report_data.get('high_risk_stocks', []))
            if high_risk_stocks:
                story.append(Paragraph("三、高风险股票预警", heading_style))
                
                table_data = [['股票代码', '预警类型', '预警级别', '触发条件']]
                for stock in high_risk_stocks[:10]:
                    table_data.append([
                        stock.get('stock_code', '-'),
                        stock.get('alert_type', '-'),
                        stock.get('alert_level', '-'),
                        stock.get('trigger_condition', '-')[:30]
                    ])
                    
                table = Table(table_data, colWidths=[3*cm, 3*cm, 2.5*cm, 6*cm])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, -1), chinese_font),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(table)
            
            # 热点事件
            hot_events = content.get('hot_events', report_data.get('hot_events', []))
            if hot_events:
                story.append(Paragraph("四、热点事件", heading_style))
                for event in hot_events[:5]:
                    event_text = f"• {event.get('event_title', '-')} (热度: {event.get('heat_score', 0):.1f})"
                    story.append(Paragraph(event_text, body_style))
            
            # 生成时间
            story.append(Spacer(1, 30))
            generated_at = report_data.get('generated_at', datetime.now().isoformat())
            story.append(Paragraph(f"报告生成时间: {generated_at}", body_style))
            
            # 构建PDF
            doc.build(story)
            
            pdf_content = buffer.getvalue()
            buffer.close()
            
            self.logger.info(f"PDF报告生成成功，大小: {len(pdf_content)} bytes")
            return pdf_content
            
        except ImportError:
            self.logger.error("reportlab库未安装，无法生成PDF")
            return None
        except Exception as e:
            self.logger.error(f"生成PDF失败: {str(e)}")
            return None

    def export_excel(self, report_data: Dict[str, Any]) -> Optional[bytes]:
        """导出报告为Excel格式"""
        try:
            import pandas as pd
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
            from openpyxl.utils.dataframe import dataframe_to_rows
            
            # 创建工作簿
            wb = Workbook()
            
            # 概览页
            ws_overview = wb.active
            ws_overview.title = "报告概览"
            
            # 样式定义
            title_font = Font(name='微软雅黑', size=16, bold=True)
            header_font = Font(name='微软雅黑', size=12, bold=True, color='FFFFFF')
            header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
            cell_font = Font(name='微软雅黑', size=10)
            center_align = Alignment(horizontal='center', vertical='center')
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            # 写入标题
            title = report_data.get('title', '金融市场分析报告')
            ws_overview['A1'] = title
            ws_overview['A1'].font = title_font
            ws_overview.merge_cells('A1:F1')
            
            # 写入日期
            report_date = report_data.get('date', datetime.now().strftime('%Y-%m-%d'))
            ws_overview['A2'] = f"报告日期: {report_date}"
            ws_overview['A2'].font = cell_font
            
            # 写入摘要
            content = report_data.get('content', {})
            summary = content.get('executive_summary', report_data.get('executive_summary', ''))
            ws_overview['A4'] = "执行摘要"
            ws_overview['A4'].font = Font(name='微软雅黑', size=12, bold=True)
            ws_overview['A5'] = summary
            ws_overview['A5'].font = cell_font
            ws_overview.merge_cells('A5:F5')
            
            # 市场概况
            market_overview = content.get('market_overview', {})
            row = 7
            
            if market_overview:
                ws_overview[f'A{row}'] = "市场概况"
                ws_overview[f'A{row}'].font = Font(name='微软雅黑', size=12, bold=True)
                row += 1
                
                # 舆情数据
                sentiment = market_overview.get('sentiment', {})
                if sentiment:
                    headers = ['指标', '数值']
                    data = [
                        ['总数据量', sentiment.get('total_count', 0)],
                        ['平均情感得分', f"{sentiment.get('avg_sentiment_score', 0):.2f}"],
                        ['正面舆情数', sentiment.get('positive_count', 0)],
                        ['负面舆情数', sentiment.get('negative_count', 0)],
                        ['中性舆情数', sentiment.get('neutral_count', 0)],
                    ]
                    
                    ws_overview[f'A{row}'] = "舆情分析"
                    ws_overview[f'A{row}'].font = header_font
                    ws_overview[f'A{row}'].fill = header_fill
                    ws_overview[f'B{row}'] = ""
                    ws_overview[f'B{row}'].fill = header_fill
                    row += 1
                    
                    for item in data:
                        ws_overview[f'A{row}'] = item[0]
                        ws_overview[f'B{row}'] = item[1]
                        ws_overview[f'A{row}'].font = cell_font
                        ws_overview[f'B{row}'].font = cell_font
                        ws_overview[f'A{row}'].border = thin_border
                        ws_overview[f'B{row}'].border = thin_border
                        row += 1
                    
                    row += 1
                
                # 风险数据
                risk = market_overview.get('risk', {})
                if risk:
                    ws_overview[f'A{row}'] = "风险分析"
                    ws_overview[f'A{row}'].font = header_font
                    ws_overview[f'A{row}'].fill = header_fill
                    ws_overview[f'B{row}'] = ""
                    ws_overview[f'B{row}'].fill = header_fill
                    row += 1
                    
                    risk_data = [
                        ['平均风险得分', f"{risk.get('avg_risk_score', 0):.2f}"],
                        ['高风险股票数', risk.get('high_count', 0)],
                        ['中风险股票数', risk.get('medium_count', 0)],
                        ['低风险股票数', risk.get('low_count', 0)],
                    ]
                    
                    for item in risk_data:
                        ws_overview[f'A{row}'] = item[0]
                        ws_overview[f'B{row}'] = item[1]
                        ws_overview[f'A{row}'].font = cell_font
                        ws_overview[f'B{row}'].font = cell_font
                        ws_overview[f'A{row}'].border = thin_border
                        ws_overview[f'B{row}'].border = thin_border
                        row += 1
            
            # 调整列宽
            ws_overview.column_dimensions['A'].width = 20
            ws_overview.column_dimensions['B'].width = 15
            
            # 高风险股票页
            high_risk_stocks = content.get('high_risk_stocks', report_data.get('high_risk_stocks', []))
            if high_risk_stocks:
                ws_risk = wb.create_sheet("高风险股票")
                
                headers = ['股票代码', '预警类型', '预警级别', '触发条件', '触发值', '阈值', '状态', '创建时间']
                for col, header in enumerate(headers, 1):
                    cell = ws_risk.cell(row=1, column=col, value=header)
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = center_align
                    cell.border = thin_border
                
                for row_idx, stock in enumerate(high_risk_stocks, 2):
                    ws_risk.cell(row=row_idx, column=1, value=stock.get('stock_code', '-'))
                    ws_risk.cell(row=row_idx, column=2, value=stock.get('alert_type', '-'))
                    ws_risk.cell(row=row_idx, column=3, value=stock.get('alert_level', '-'))
                    ws_risk.cell(row=row_idx, column=4, value=stock.get('trigger_condition', '-'))
                    ws_risk.cell(row=row_idx, column=5, value=stock.get('trigger_value', 0))
                    ws_risk.cell(row=row_idx, column=6, value=stock.get('threshold_value', 0))
                    ws_risk.cell(row=row_idx, column=7, value=stock.get('status', '-'))
                    ws_risk.cell(row=row_idx, column=8, value=stock.get('created_at', '-'))
                    
                    for col in range(1, 9):
                        ws_risk.cell(row=row_idx, column=col).font = cell_font
                        ws_risk.cell(row=row_idx, column=col).border = thin_border
                
                # 调整列宽
                for col in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']:
                    ws_risk.column_dimensions[col].width = 15
            
            # 热点事件页
            hot_events = content.get('hot_events', report_data.get('hot_events', []))
            if hot_events:
                ws_events = wb.create_sheet("热点事件")
                
                headers = ['事件标题', '关键词', '热度', '事件类型', '影响范围', '开始时间']
                for col, header in enumerate(headers, 1):
                    cell = ws_events.cell(row=1, column=col, value=header)
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = center_align
                    cell.border = thin_border
                
                for row_idx, event in enumerate(hot_events, 2):
                    keywords = event.get('keywords', [])
                    if isinstance(keywords, list):
                        keywords = ', '.join(keywords)
                    
                    ws_events.cell(row=row_idx, column=1, value=event.get('event_title', '-'))
                    ws_events.cell(row=row_idx, column=2, value=keywords)
                    ws_events.cell(row=row_idx, column=3, value=event.get('heat_score', 0))
                    ws_events.cell(row=row_idx, column=4, value=event.get('event_type', '-'))
                    ws_events.cell(row=row_idx, column=5, value=event.get('impact_scope', '-'))
                    ws_events.cell(row=row_idx, column=6, value=event.get('start_time', '-'))
                    
                    for col in range(1, 7):
                        ws_events.cell(row=row_idx, column=col).font = cell_font
                        ws_events.cell(row=row_idx, column=col).border = thin_border
                
                ws_events.column_dimensions['A'].width = 30
                ws_events.column_dimensions['B'].width = 25
                ws_events.column_dimensions['C'].width = 10
                ws_events.column_dimensions['D'].width = 15
                ws_events.column_dimensions['E'].width = 15
                ws_events.column_dimensions['F'].width = 20
            
            # 保存到缓冲区
            buffer = io.BytesIO()
            wb.save(buffer)
            excel_content = buffer.getvalue()
            buffer.close()
            
            self.logger.info(f"Excel报告生成成功，大小: {len(excel_content)} bytes")
            return excel_content
            
        except ImportError as e:
            self.logger.error(f"openpyxl或pandas库未安装，无法生成Excel: {str(e)}")
            return None
        except Exception as e:
            self.logger.error(f"生成Excel失败: {str(e)}")
            return None
            
    def save_to_file(self, content: bytes, filename: str) -> str:
        """保存导出内容到文件"""
        filepath = os.path.join(self.export_dir, filename)
        with open(filepath, 'wb') as f:
            f.write(content)
        return filepath
