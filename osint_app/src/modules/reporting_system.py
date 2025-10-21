# src/modules/reporting_system.py
import customtkinter as ctk
import pandas as pd
import json
import os
import tempfile
from datetime import datetime
from tkinter import filedialog, messagebox
from reportlab.lib.pagesizes import A4, letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from PIL import Image as PILImage
import io

class ReportingSystemModule:
    """
    Gelişmiş Raporlama Sistemi
    PDF, Excel, JSON ve görsel raporlar oluşturma
    """
    
    def __init__(self, parent, database):
        self.parent = parent
        self.db = database
        self.report_data = {}
        self.current_report = None
        
        # Renk teması
        self.colors = {
            'primary': '#3b82f6',
            'success': '#10b981',
            'warning': '#f59e0b',
            'error': '#ef4444',
            'dark_bg': '#0f172a',
            'card_bg': '#1e293b',
            'text_primary': '#f8fafc',
            'text_secondary': '#cbd5e1',
        }
        
        # Örnek veri (gerçek uygulamada veritabanından gelecek)
        self.sample_data = {
            'facial_analysis': {
                'total_faces_detected': 15,
                'analysis_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'images_processed': 8,
                'detection_accuracy': 92.5,
                'gender_distribution': {'Male': 9, 'Female': 6},
                'age_groups': {'0-18': 2, '19-35': 8, '36-60': 4, '60+': 1},
                'emotion_analysis': {'Happy': 7, 'Neutral': 5, 'Sad': 2, 'Angry': 1}
            },
            'social_media_analysis': {
                'platforms_analyzed': 4,
                'profiles_found': 12,
                'analysis_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'platform_stats': {
                    'Instagram': {'profiles': 5, 'active': 4},
                    'Twitter': {'profiles': 3, 'active': 2},
                    'Facebook': {'profiles': 2, 'active': 1},
                    'LinkedIn': {'profiles': 2, 'active': 2}
                },
                'engagement_metrics': {
                    'total_followers': 15420,
                    'avg_engagement_rate': 3.2,
                    'total_posts': 287
                }
            },
            'person_search': {
                'searches_performed': 23,
                'matches_found': 15,
                'success_rate': 65.2,
                'last_search_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'search_categories': {
                    'Name': 8,
                    'Email': 5,
                    'Phone': 6,
                    'Location': 4
                }
            }
        }
        
        print("✅ ReportingSystemModule başlatıldı")
    
    def show(self):
        """Modül arayüzünü göster"""
        try:
            self._clear_parent()
            self._create_interface()
            print("✅ Raporlama sistemi arayüzü oluşturuldu")
        except Exception as e:
            print(f"❌ Arayüz oluşturma hatası: {e}")
            self._show_error(str(e))
    
    def _clear_parent(self):
        """Ana içeriği temizle"""
        for widget in self.parent.winfo_children():
            widget.destroy()
    
    def _create_interface(self):
        """Arayüz oluştur"""
        # Ana container - Scrollable yap
        main_scrollable = ctk.CTkScrollableFrame(
            self.parent, 
            fg_color=self.colors['dark_bg'],
            scrollbar_button_color=self.colors['primary'],
            scrollbar_button_hover_color=self.colors['primary']
        )
        main_scrollable.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Başlık
        header = ctk.CTkFrame(main_scrollable, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            header,
            text="📊 RAPORLAMA SİSTEMİ",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=self.colors['text_primary']
        ).pack()
        
        ctk.CTkLabel(
            header,
            text="Profesyonel Analiz Raporları ve İstatistikler",
            font=ctk.CTkFont(size=16),
            text_color="lightblue"
        ).pack(pady=(5, 0))
        
        # İçerik alanı
        content_frame = ctk.CTkFrame(main_scrollable, fg_color="transparent")
        content_frame.pack(fill="both", expand=True)
        
        # Sol panel - Rapor Kontrolleri
        left_panel = ctk.CTkFrame(content_frame, fg_color=self.colors['card_bg'], width=350)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Sağ panel - Önizleme ve İstatistikler
        right_panel = ctk.CTkFrame(content_frame, fg_color=self.colors['card_bg'])
        right_panel.pack(side="right", fill="both", expand=True)
        
        self._create_controls(left_panel)
        self._create_preview(right_panel)
    
    def _create_controls(self, parent):
        """Kontrol paneli oluştur"""
        # Scrollable kontrol paneli
        controls_scrollable = ctk.CTkScrollableFrame(
            parent, 
            fg_color="transparent",
            scrollbar_button_color=self.colors['primary'],
            scrollbar_button_hover_color=self.colors['primary']
        )
        controls_scrollable.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Rapor Türü Seçimi
        ctk.CTkLabel(
            controls_scrollable,
            text="📋 Rapor Türü:",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", pady=(0, 10))
        
        self.report_type_var = ctk.StringVar(value="summary")
        report_types = [
            ("📊 Özet Rapor", "summary"),
            ("🎭 Yüz Analizi", "facial"),
            ("📱 Sosyal Medya", "social"),
            ("🔍 Kişi Arama", "search"),
            ("📈 Tam Analiz", "full")
        ]
        
        for text, value in report_types:
            ctk.CTkRadioButton(
                controls_scrollable,
                text=text,
                variable=self.report_type_var,
                value=value,
                font=ctk.CTkFont(size=14)
            ).pack(anchor="w", pady=5)
        
        # Çıktı Formatı
        ctk.CTkLabel(
            controls_scrollable,
            text="💾 Çıktı Formatı:",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", pady=(20, 10))
        
        self.output_format_var = ctk.StringVar(value="pdf")
        output_formats = [
            ("📄 PDF Belgesi", "pdf"),
            ("📊 Excel Dosyası", "excel"),
            ("🔧 JSON Verisi", "json"),
            ("🖼️ Görsel Rapor", "visual")
        ]
        
        for text, value in output_formats:
            ctk.CTkRadioButton(
                controls_scrollable,
                text=text,
                variable=self.output_format_var,
                value=value,
                font=ctk.CTkFont(size=14)
            ).pack(anchor="w", pady=5)
        
        # Tarih Aralığı
        ctk.CTkLabel(
            controls_scrollable,
            text="📅 Tarih Aralığı:",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", pady=(20, 10))
        
        self.date_range_var = ctk.StringVar(value="all")
        date_ranges = [
            ("Son 7 Gün", "7_days"),
            ("Son 30 Gün", "30_days"),
            ("Son 3 Ay", "3_months"),
            ("Tüm Zamanlar", "all")
        ]
        
        for text, value in date_ranges:
            ctk.CTkRadioButton(
                controls_scrollable,
                text=text,
                variable=self.date_range_var,
                value=value,
                font=ctk.CTkFont(size=14)
            ).pack(anchor="w", pady=5)
        
        # Rapor Butonları
        button_frame = ctk.CTkFrame(controls_scrollable, fg_color="transparent")
        button_frame.pack(fill="x", pady=20)
        
        ctk.CTkButton(
            button_frame,
            text="🚀 Rapor Oluştur",
            command=self._generate_report,
            height=50,
            fg_color=self.colors['success'],
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(fill="x", pady=5)
        
        ctk.CTkButton(
            button_frame,
            text="👁️ Önizleme Göster",
            command=self._show_preview,
            height=40,
            fg_color=self.colors['primary']
        ).pack(fill="x", pady=5)
        
        ctk.CTkButton(
            button_frame,
            text="💾 Raporu Kaydet",
            command=self._save_report,
            height=40
        ).pack(fill="x", pady=5)
        
        # Hızlı İşlemler
        ctk.CTkLabel(
            controls_scrollable,
            text="⚡ Hızlı İşlemler:",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", pady=(20, 10))
        
        quick_actions_frame = ctk.CTkFrame(controls_scrollable, fg_color="transparent")
        quick_actions_frame.pack(fill="x")
        
        ctk.CTkButton(
            quick_actions_frame,
            text="📈 İstatistik Grafiği",
            command=self._create_chart,
            height=35
        ).pack(fill="x", pady=2)
        
        ctk.CTkButton(
            quick_actions_frame,
            text="🔄 Verileri Yenile",
            command=self._refresh_data,
            height=35
        ).pack(fill="x", pady=2)
        
        # Sistem Bilgisi
        ctk.CTkLabel(
            controls_scrollable,
            text="ℹ️ Sistem Bilgisi:",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", pady=(20, 10))
        
        info_frame = ctk.CTkFrame(controls_scrollable, fg_color=self.colors['dark_bg'])
        info_frame.pack(fill="x", pady=5)
        
        info_text = """
• PDF: Profesyonel raporlar
• Excel: Veri analizi için
• JSON: API entegrasyonu
• Görsel: Sunum için grafikler
        
📊 Toplam Rapor: 15
✅ Son Başarı: %92
🕒 Son Güncelleme: Bugün
        """
        
        ctk.CTkLabel(
            info_frame,
            text=info_text,
            font=ctk.CTkFont(size=11),
            justify="left"
        ).pack(padx=10, pady=10)
    
    def _create_preview(self, parent):
        """Önizleme paneli oluştur"""
        preview_frame = ctk.CTkFrame(parent, fg_color="transparent")
        preview_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Önizleme başlığı
        self.preview_header = ctk.CTkLabel(
            preview_frame,
            text="Rapor Önizleme",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.preview_header.pack(anchor="w", pady=(0, 10))
        
        # Önizleme alanı
        self.preview_text = ctk.CTkTextbox(
            preview_frame,
            font=ctk.CTkFont(family="Consolas", size=12),
            wrap="word"
        )
        self.preview_text.pack(fill="both", expand=True)
        
        # Varsayılan mesaj
        self.preview_text.insert("1.0", 
            "📊 Raporlama Sistemine Hoş Geldiniz!\n\n"
            "Buradan çeşitli analiz raporları oluşturabilirsiniz:\n\n"
            "• 🎭 Yüz tanıma analiz raporları\n"
            "• 📱 Sosyal medya istatistikleri\n" 
            "• 🔍 Kişi arama geçmişi\n"
            "• 📈 Performans metrikleri\n\n"
            "Sol panelden rapor türünü seçip 'Rapor Oluştur' butonuna tıklayın.\n\n"
            "────────────────────────────────────\n"
            "📋 Kullanılabilir Rapor Türleri:\n"
            "• Özet Rapor: Tüm modüllerin genel özeti\n"
            "• Yüz Analizi: Yüz tanıma istatistikleri\n"
            "• Sosyal Medya: Platform bazlı analizler\n"
            "• Kişi Arama: Arama geçmişi ve sonuçları\n"
            "• Tam Analiz: Tüm verilerin detaylı raporu\n\n"
            "💾 Çıktı Formatları:\n"
            "• PDF: Profesyonel belge formatı\n"
            "• Excel: Tablo verileri için\n"
            "• JSON: Programatik kullanım için\n"
            "• Görsel: Grafik ve istatistikler için"
        )
        self.preview_text.configure(state="disabled")
    
    def _generate_report(self):
        """Rapor oluştur"""
        try:
            report_type = self.report_type_var.get()
            output_format = self.output_format_var.get()
            date_range = self.date_range_var.get()
            
            # Rapor verilerini hazırla
            report_data = self._prepare_report_data(report_type, date_range)
            
            # Raporu oluştur
            if output_format == "pdf":
                report_content = self._create_pdf_report(report_data, report_type)
            elif output_format == "excel":
                report_content = self._create_excel_report(report_data, report_type)
            elif output_format == "json":
                report_content = self._create_json_report(report_data, report_type)
            elif output_format == "visual":
                report_content = self._create_visual_report(report_data, report_type)
            
            # Önizlemeyi güncelle
            self._update_preview(report_content, report_type, output_format)
            
            self.current_report = {
                'data': report_data,
                'type': report_type,
                'format': output_format,
                'content': report_content
            }
            
            messagebox.showinfo("Başarılı", f"{report_type} raporu oluşturuldu!")
            
        except Exception as e:
            self._show_error(f"Rapor oluşturma hatası: {str(e)}")
    
    def _prepare_report_data(self, report_type, date_range):
        """Rapor verilerini hazırla"""
        # Gerçek uygulamada veritabanından gelecek
        data = {}
        
        if report_type in ["summary", "full"]:
            data.update(self.sample_data)
        
        if report_type in ["facial", "full"]:
            data['facial_analysis'] = self.sample_data['facial_analysis']
        
        if report_type in ["social", "full"]:
            data['social_media_analysis'] = self.sample_data['social_media_analysis']
        
        if report_type in ["search", "full"]:
            data['person_search'] = self.sample_data['person_search']
        
        # Tarih filtresi uygula (simülasyon)
        data['report_meta'] = {
            'generated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'report_type': report_type,
            'date_range': date_range,
            'data_points': len(data)
        }
        
        return data
    
    def _create_pdf_report(self, data, report_type):
        """PDF raporu oluştur"""
        try:
            # Geçici dosya oluştur
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
            pdf_path = temp_file.name
            temp_file.close()
            
            # PDF dokümanı oluştur
            doc = SimpleDocTemplate(pdf_path, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # Başlık
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                textColor=colors.HexColor('#1e40af')
            )
            
            title = Paragraph(f"OSINT Analiz Raporu - {report_type.upper()}", title_style)
            story.append(title)
            
            # Meta bilgileri
            meta_style = ParagraphStyle(
                'Meta',
                parent=styles['Normal'],
                fontSize=10,
                textColor=colors.grey
            )
            
            meta_info = [
                f"Oluşturulma Tarihi: {data['report_meta']['generated_at']}",
                f"Rapor Türü: {data['report_meta']['report_type']}",
                f"Veri Noktası: {data['report_meta']['data_points']}"
            ]
            
            for info in meta_info:
                story.append(Paragraph(info, meta_style))
            
            story.append(Spacer(1, 20))
            
            # İçerik ekle
            if 'facial_analysis' in data:
                story.extend(self._create_facial_section(data['facial_analysis'], styles))
                story.append(Spacer(1, 15))
            
            if 'social_media_analysis' in data:
                story.extend(self._create_social_section(data['social_media_analysis'], styles))
                story.append(Spacer(1, 15))
            
            if 'person_search' in data:
                story.extend(self._create_search_section(data['person_search'], styles))
            
            # PDF'yi oluştur
            doc.build(story)
            
            return pdf_path
            
        except Exception as e:
            raise Exception(f"PDF oluşturma hatası: {str(e)}")
    
    def _create_facial_section(self, data, styles):
        """Yüz analiz bölümü oluştur"""
        elements = []
        
        # Başlık
        title = Paragraph("🎭 Yüz Analizi Sonuçları", styles['Heading2'])
        elements.append(title)
        elements.append(Spacer(1, 10))
        
        # Tablo verileri
        table_data = [
            ['Metrik', 'Değer'],
            ['Tespit Edilen Yüz Sayısı', str(data['total_faces_detected'])],
            ['İşlenen Görüntü Sayısı', str(data['images_processed'])],
            ['Doğruluk Oranı', f"%{data['detection_accuracy']}"],
            ['Analiz Tarihi', data['analysis_date']]
        ]
        
        table = Table(table_data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8fafc')),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        return elements
    
    def _create_social_section(self, data, styles):
        """Sosyal medya bölümü oluştur"""
        elements = []
        
        title = Paragraph("📱 Sosyal Medya Analizi", styles['Heading2'])
        elements.append(title)
        elements.append(Spacer(1, 10))
        
        table_data = [['Platform', 'Profiller', 'Aktif']]
        
        for platform, stats in data['platform_stats'].items():
            table_data.append([platform, str(stats['profiles']), str(stats['active'])])
        
        table = Table(table_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10b981')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        return elements
    
    def _create_search_section(self, data, styles):
        """Arama bölümü oluştur"""
        elements = []
        
        title = Paragraph("🔍 Kişi Arama İstatistikleri", styles['Heading2'])
        elements.append(title)
        elements.append(Spacer(1, 10))
        
        table_data = [
            ['Metrik', 'Değer'],
            ['Toplam Arama', str(data['searches_performed'])],
            ['Eşleşme Bulunan', str(data['matches_found'])],
            ['Başarı Oranı', f"%{data['success_rate']}"],
            ['Son Arama Tarihi', data['last_search_date']]
        ]
        
        table = Table(table_data, colWidths=[2.5*inch, 2.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f59e0b')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        return elements
    
    def _create_excel_report(self, data, report_type):
        """Excel raporu oluştur"""
        try:
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx')
            excel_path = temp_file.name
            temp_file.close()
            
            with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
                # Meta sayfası
                meta_data = []
                for key, value in data['report_meta'].items():
                    meta_data.append([key, str(value)])
                
                meta_df = pd.DataFrame(meta_data, columns=['Özellik', 'Değer'])
                meta_df.to_excel(writer, sheet_name='Meta', index=False)
                
                # Yüz analizi
                if 'facial_analysis' in data:
                    facial_data = []
                    for key, value in data['facial_analysis'].items():
                        if isinstance(value, dict):
                            for sub_key, sub_value in value.items():
                                facial_data.append([f"{key}_{sub_key}", str(sub_value)])
                        else:
                            facial_data.append([key, str(value)])
                    
                    facial_df = pd.DataFrame(facial_data, columns=['Metrik', 'Değer'])
                    facial_df.to_excel(writer, sheet_name='Yüz_Analizi', index=False)
                
                # Sosyal medya
                if 'social_media_analysis' in data:
                    social_data = []
                    for platform, stats in data['social_media_analysis']['platform_stats'].items():
                        social_data.append([platform, stats['profiles'], stats['active']])
                    
                    social_df = pd.DataFrame(social_data, columns=['Platform', 'Profiller', 'Aktif'])
                    social_df.to_excel(writer, sheet_name='Sosyal_Medya', index=False)
            
            return excel_path
            
        except Exception as e:
            raise Exception(f"Excel oluşturma hatası: {str(e)}")
    
    def _create_json_report(self, data, report_type):
        """JSON raporu oluştur"""
        try:
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.json')
            json_path = temp_file.name
            temp_file.close()
            
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            return json_path
            
        except Exception as e:
            raise Exception(f"JSON oluşturma hatası: {str(e)}")
    
    def _create_visual_report(self, data, report_type):
        """Görsel rapor oluştur"""
        try:
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
            chart_path = temp_file.name
            temp_file.close()
            
            # Grafik oluştur
            plt.figure(figsize=(12, 8))
            
            if 'facial_analysis' in data:
                # Yaş dağılımı grafiği
                plt.subplot(2, 2, 1)
                age_data = data['facial_analysis']['age_groups']
                plt.pie(age_data.values(), labels=age_data.keys(), autopct='%1.1f%%')
                plt.title('Yaş Dağılımı')
            
            if 'social_media_analysis' in data:
                # Platform dağılımı
                plt.subplot(2, 2, 2)
                platform_data = data['social_media_analysis']['platform_stats']
                platforms = list(platform_data.keys())
                profiles = [stats['profiles'] for stats in platform_data.values()]
                plt.bar(platforms, profiles, color=['#E1306C', '#1DA1F2', '#1877F2', '#0A66C2'])
                plt.title('Platform Dağılımı')
                plt.xticks(rotation=45)
            
            plt.tight_layout()
            plt.savefig(chart_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return chart_path
            
        except Exception as e:
            raise Exception(f"Görsel rapor oluşturma hatası: {str(e)}")
    
    def _update_preview(self, report_content, report_type, output_format):
        """Önizlemeyi güncelle"""
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", "end")
        
        if output_format == "pdf":
            preview_text = f"📄 PDF Rapor Önizleme\n\n"
            preview_text += f"Rapor Türü: {report_type}\n"
            preview_text += f"Dosya Yolu: {report_content}\n\n"
            preview_text += "PDF raporu başarıyla oluşturuldu. 'Raporu Kaydet' butonu ile kaydedebilirsiniz."
        
        elif output_format == "excel":
            preview_text = f"📊 Excel Rapor Önizleme\n\n"
            preview_text += f"Rapor Türü: {report_type}\n"
            preview_text += f"Dosya Yolu: {report_content}\n\n"
            preview_text += "Excel dosyası birden fazla sayfa içermektedir:\n"
            preview_text += "- Meta: Rapor meta verileri\n"
            preview_text += "- Yüz_Analizi: Yüz tanıma istatistikleri\n"
            preview_text += "- Sosyal_Medya: Sosyal medya analizleri"
        
        elif output_format == "json":
            preview_text = f"🔧 JSON Veri Önizleme\n\n"
            preview_text += f"Rapor Türü: {report_type}\n"
            preview_text += f"Dosya Yolu: {report_content}\n\n"
            
            # JSON içeriğini göster
            try:
                with open(report_content, 'r', encoding='utf-8') as f:
                    json_data = json.load(f)
                preview_text += json.dumps(json_data, indent=2, ensure_ascii=False)
            except:
                preview_text += "JSON içeriği görüntülenemedi"
        
        elif output_format == "visual":
            preview_text = f"🖼️ Görsel Rapor Önizleme\n\n"
            preview_text += f"Rapor Türü: {report_type}\n"
            preview_text += f"Dosya Yolu: {report_content}\n\n"
            preview_text += "Görsel rapor PNG formatında oluşturuldu. İstatistik grafiklerini içerir."
        
        self.preview_text.insert("1.0", preview_text)
        self.preview_text.configure(state="disabled")
    
    def _show_preview(self):
        """Önizleme göster"""
        if not self.current_report:
            messagebox.showwarning("Uyarı", "Önce bir rapor oluşturun!")
            return
        
        # Mevcut raporun önizlemesini göster
        self._update_preview(
            self.current_report['content'],
            self.current_report['type'],
            self.current_report['format']
        )
    
    def _save_report(self):
        """Raporu kaydet"""
        if not self.current_report:
            messagebox.showwarning("Uyarı", "Önce bir rapor oluşturun!")
            return
        
        try:
            # Kaydetme dialogu
            file_types = [
                ("PDF files", "*.pdf"),
                ("Excel files", "*.xlsx"),
                ("JSON files", "*.json"),
                ("Image files", "*.png"),
                ("All files", "*.*")
            ]
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=file_types,
                title="Raporu Kaydet"
            )
            
            if filename:
                # Geçici dosyayı hedefe kopyala
                import shutil
                shutil.copy2(self.current_report['content'], filename)
                messagebox.showinfo("Başarılı", f"Rapor kaydedildi: {filename}")
                
        except Exception as e:
            self._show_error(f"Kaydetme hatası: {str(e)}")
    
    def _create_chart(self):
        """İstatistik grafiği oluştur"""
        try:
            # Basit bir grafik oluştur
            plt.figure(figsize=(10, 6))
            
            # Örnek veriler
            categories = ['Yüz Analizi', 'Sosyal Medya', 'Kişi Arama', 'Raporlama']
            values = [85, 92, 78, 95]
            
            plt.bar(categories, values, color=['#3b82f6', '#10b981', '#f59e0b', '#ef4444'])
            plt.title('OSINT Modül Performans Metrikleri')
            plt.ylabel('Başarı Oranı (%)')
            plt.ylim(0, 100)
            
            # Değerleri çubukların üzerine yaz
            for i, v in enumerate(values):
                plt.text(i, v + 1, str(v) + '%', ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Geçici dosyaya kaydet
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
            chart_path = temp_file.name
            temp_file.close()
            
            plt.savefig(chart_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            # Grafiği göster
            self._show_image_preview(chart_path)
            
        except Exception as e:
            self._show_error(f"Grafik oluşturma hatası: {str(e)}")
    
    def _show_image_preview(self, image_path):
        """Görsel önizleme göster"""
        preview_window = ctk.CTkToplevel(self.parent)
        preview_window.title("📈 İstatistik Grafiği")
        preview_window.geometry("600x500")
        
        try:
            # Görseli yükle ve göster
            img = PILImage.open(image_path)
            img = img.resize((550, 400), PILImage.Resampling.LANCZOS)
            img_tk = ctk.CTkImage(light_image=img, dark_image=img, size=(550, 400))
            
            label = ctk.CTkLabel(preview_window, image=img_tk, text="")
            label.pack(padx=20, pady=20)
            
            # Kaydet butonu
            ctk.CTkButton(
                preview_window,
                text="💾 Görseli Kaydet",
                command=lambda: self._save_image(image_path),
                height=40
            ).pack(pady=10)
            
        except Exception as e:
            ctk.CTkLabel(preview_window, text=f"Görsel yüklenemedi: {str(e)}").pack(pady=20)
    
    def _save_image(self, image_path):
        """Görseli kaydet"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
            title="Görseli Kaydet"
        )
        
        if filename:
            import shutil
            shutil.copy2(image_path, filename)
            messagebox.showinfo("Başarılı", f"Görsel kaydedildi: {filename}")
    
    def _refresh_data(self):
        """Verileri yenile"""
        # Gerçek uygulamada veritabanından yeniden veri çekilecek
        messagebox.showinfo("Bilgi", "Veriler yenilendi!")
        print("✅ Veriler yenilendi")
    
    def _show_error(self, message):
        """Hata mesajı göster"""
        messagebox.showerror("Hata", message)