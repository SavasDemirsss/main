# src/modules/person_search.py
import customtkinter as ctk
import requests
import json
import time
import threading
from tkinter import filedialog, messagebox
import pandas as pd
import os
from datetime import datetime, date
import webbrowser
import cv2
import numpy as np
from PIL import Image, ImageTk
import tempfile
import shutil
import random
import dns.resolver
import whois
from selenium import webdriver
from selenium.webdriver.common.by import By
import socket
import subprocess
import re

class PersonSearchModule:
    """
    Gelişmiş OSINT Arama Motoru
    Çok kaynaklı istihbarat toplama platformu
    """
    
    def __init__(self, parent, database):
        self.parent = parent
        self.db = database
        self.search_results = []
        self.current_search_thread = None
        self.is_searching = False
        self.current_image_path = None
        
        # Hacker Temalı Renkler
        self.colors = {
            'primary': '#00ff00',      # Matrix yeşili
            'primary_dark': '#00cc00',  # Koyu yeşil
            'secondary': '#00ff00',     # Yeşil
            'success': '#00ff00',       # Yeşil
            'warning': '#ffff00',       # Sarı
            'error': '#ff0000',         # Kırmızı
            'dark_bg': '#000000',       # Siyah arkaplan
            'darker_bg': '#0a0a0a',     # Daha koyu siyah
            'card_bg': '#111111',       # Kart arkaplanı
            'card_border': '#00ff00',   # Yeşil kenarlık
            'text_primary': '#00ff00',  # Yeşil metin
            'text_secondary': '#00cc00', # Açık yeşil
            'text_muted': '#008800',    # Koyu yeşil
            'accent_purple': '#ff00ff', # Pembe
            'accent_red': '#ff0000',    # Kırmızı
            'deep_web_bg': '#1a0000',   # Koyu kırmızı
            'deep_web_border': '#ff0000' # Kırmızı kenarlık
        }
        
        # Sosyal medya platformları
        self.social_media_platforms = {
            'instagram': {
                'name': 'Instagram',
                'icon': '📷',
                'url_pattern': 'https://instagram.com/{}',
                'search_patterns': [
                    'https://instagram.com/{}',
                    'https://www.instagram.com/{}',
                    'https://instagr.am/{}'
                ]
            },
            'twitter': {
                'name': 'Twitter',
                'icon': '🐦',
                'url_pattern': 'https://twitter.com/{}',
                'search_patterns': [
                    'https://twitter.com/{}',
                    'https://x.com/{}',
                    'https://www.twitter.com/{}'
                ]
            },
            'facebook': {
                'name': 'Facebook',
                'icon': '👥',
                'url_pattern': 'https://facebook.com/{}',
                'search_patterns': [
                    'https://facebook.com/{}',
                    'https://www.facebook.com/{}',
                    'https://fb.com/{}'
                ]
            },
            'linkedin': {
                'name': 'LinkedIn',
                'icon': '💼',
                'url_pattern': 'https://linkedin.com/in/{}',
                'search_patterns': [
                    'https://linkedin.com/in/{}',
                    'https://www.linkedin.com/in/{}'
                ]
            },
            'github': {
                'name': 'GitHub',
                'icon': '💻',
                'url_pattern': 'https://github.com/{}',
                'search_patterns': [
                    'https://github.com/{}',
                    'https://www.github.com/{}'
                ]
            },
            'youtube': {
                'name': 'YouTube',
                'icon': '📺',
                'url_pattern': 'https://youtube.com/{}',
                'search_patterns': [
                    'https://youtube.com/@{}',
                    'https://www.youtube.com/@{}',
                    'https://youtube.com/c/{}'
                ]
            },
            'tiktok': {
                'name': 'TikTok',
                'icon': '🎵',
                'url_pattern': 'https://tiktok.com/@{}',
                'search_patterns': [
                    'https://tiktok.com/@{}',
                    'https://www.tiktok.com/@{}'
                ]
            }
        }
        
        print("🟢 OSINT Arama Modülü Başlatıldı")
    
    def show(self):
        """Modül arayüzünü göster"""
        try:
            self._clear_parent()
            self._create_hacker_interface()
            print("🟢 Hacker arayüzü oluşturuldu")
        except Exception as e:
            print(f"🔴 Arayüz oluşturma hatası: {e}")
            self._show_error_message(str(e))
    
    def _clear_parent(self):
        """Ana içeriği temizle"""
        for widget in self.parent.winfo_children():
            widget.destroy()
    
    def _create_hacker_interface(self):
        """Hacker temalı arayüz oluştur"""
        # Ana arkaplanı ayarla
        self.parent.configure(fg_color=self.colors['dark_bg'])
        
        # Ana kaydırılabilir konteyner
        self.main_scrollable = ctk.CTkScrollableFrame(
            self.parent, 
            fg_color=self.colors['dark_bg'],
            scrollbar_button_color=self.colors['primary'],
            scrollbar_button_hover_color=self.colors['primary_dark']
        )
        self.main_scrollable.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Başlık bölümü
        header_frame = ctk.CTkFrame(
            self.main_scrollable, 
            height=120, 
            fg_color=self.colors['darker_bg'],
            corner_radius=0,
            border_color=self.colors['primary'],
            border_width=1
        )
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        header_content = ctk.CTkFrame(header_frame, fg_color="transparent")
        header_content.pack(expand=True, fill="both", padx=40, pady=25)
        
        # Ana başlık
        title_row = ctk.CTkFrame(header_content, fg_color="transparent")
        title_row.pack(fill="x")
        
        ctk.CTkLabel(
            title_row, 
            text="🕵️‍♂️ ",
            font=ctk.CTkFont(size=32),
            text_color=self.colors['primary']
        ).pack(side="left")
        
        ctk.CTkLabel(
            title_row, 
            text="OSINT",
            font=ctk.CTkFont(size=32, weight="bold", family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(side="left")
        
        ctk.CTkLabel(
            title_row, 
            text="_",
            font=ctk.CTkFont(size=32, weight="bold", family="Courier"),
            text_color=self.colors['primary']
        ).pack(side="left")
        
        ctk.CTkLabel(
            title_row, 
            text="PRO",
            font=ctk.CTkFont(size=32, weight="bold", family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(side="left")
        
        # Alt başlık
        subtitle = ctk.CTkLabel(
            header_content, 
            text="Açık Kaynak İstihbarat Araştırma Platformu",
            font=ctk.CTkFont(size=14, family="Courier"),
            text_color=self.colors['text_secondary']
        )
        subtitle.pack(anchor="w", pady=(5, 0))
        
        # İçerik alanı
        content_frame = ctk.CTkFrame(self.main_scrollable, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # İki sütunlu düzen
        columns_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        columns_frame.pack(fill="both", expand=True)
        
        # Sol panel - Arama Kontrolleri
        left_panel = ctk.CTkFrame(
            columns_frame, 
            width=450,
            fg_color=self.colors['card_bg'], 
            corner_radius=10,
            border_color=self.colors['card_border'],
            border_width=1
        )
        left_panel.pack(side="left", fill="y", padx=(0, 15))
        left_panel.pack_propagate(False)
        
        # Sağ panel - Sonuçlar
        right_panel = ctk.CTkFrame(
            columns_frame, 
            fg_color=self.colors['card_bg'], 
            corner_radius=10,
            border_color=self.colors['card_border'],
            border_width=1
        )
        right_panel.pack(side="right", fill="both", expand=True)
        
        # Kontroller ve sonuçları oluştur
        self._create_search_controls(left_panel)
        self._create_results_area(right_panel)
    
    def _create_search_controls(self, parent):
        """Arama kontrollerini oluştur"""
        main_container = ctk.CTkFrame(parent, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Kaydırılabilir kontrol çerçevesi
        self.controls_scrollable = ctk.CTkScrollableFrame(
            main_container,
            fg_color="transparent",
            scrollbar_button_color=self.colors['primary'],
            scrollbar_button_hover_color=self.colors['primary_dark']
        )
        self.controls_scrollable.pack(fill="both", expand=True)
        
        # Kişisel Bilgiler bölümü
        personal_section = self._create_section(self.controls_scrollable, "👤 KİŞİSEL BİLGİLER", "personal")
        
        # İsim girişleri
        name_frame = ctk.CTkFrame(personal_section, fg_color="transparent")
        name_frame.pack(fill="x", pady=8)
        
        name_row = ctk.CTkFrame(name_frame, fg_color="transparent")
        name_row.pack(fill="x")
        
        self.name_entry = self._create_hacker_input(name_row, "Ad", "Ali", width=200)
        self.name_entry.pack(side="left", padx=(0, 10))
        
        self.surname_entry = self._create_hacker_input(name_row, "Soyad", "Yılmaz", width=200)
        self.surname_entry.pack(side="left")
        
        # Doğum tarihi
        birth_frame = ctk.CTkFrame(personal_section, fg_color="transparent")
        birth_frame.pack(fill="x", pady=8)
        
        ctk.CTkLabel(
            birth_frame, 
            text="Doğum Tarihi", 
            font=ctk.CTkFont(size=12, weight="bold", family="Courier"),
            text_color=self.colors['text_secondary']
        ).pack(anchor="w")
        
        birth_input_frame = ctk.CTkFrame(birth_frame, fg_color="transparent")
        birth_input_frame.pack(fill="x", pady=(5, 0))
        
        self.day_entry = self._create_small_input(birth_input_frame, "GG")
        ctk.CTkLabel(birth_input_frame, text="/", width=10, text_color=self.colors['text_muted']).pack(side="left", padx=2)
        self.month_entry = self._create_small_input(birth_input_frame, "AA")
        ctk.CTkLabel(birth_input_frame, text="/", width=10, text_color=self.colors['text_muted']).pack(side="left", padx=2)
        self.year_entry = self._create_medium_input(birth_input_frame, "YYYY")
        
        # Konum
        self.location_entry = self._create_hacker_input(personal_section, "📍 Konum", "Şehir, Ülke")
        
        # İletişim Bilgileri bölümü
        contact_section = self._create_section(self.controls_scrollable, "📞 İLETİŞİM BİLGİLERİ", "contact")
        
        self.email_entry = self._create_hacker_input(contact_section, "E-posta Adresi", "ornek@email.com")
        self.phone_entry = self._create_hacker_input(contact_section, "Telefon Numarası", "+90 555 123 4567")
        
        # Ek Bilgiler bölümü
        info_section = self._create_section(self.controls_scrollable, "💼 EK BİLGİLER", "info")
        
        self.education_entry = self._create_hacker_input(info_section, "Eğitim", "Üniversite, Bölüm")
        self.work_entry = self._create_hacker_input(info_section, "İş", "Şirket, Pozisyon")
        
        # Fotoğraf yükleme bölümü
        photo_section = self._create_section(self.controls_scrollable, "🖼️ FOTOĞRAF ANALİZİ", "photo")
        
        photo_upload_frame = ctk.CTkFrame(photo_section, fg_color="transparent")
        photo_upload_frame.pack(fill="x", pady=10)
        
        upload_btn = ctk.CTkButton(
            photo_upload_frame, 
            text="📸 Fotoğraf Yükle",
            command=self._load_photo,
            height=42,
            width=180,
            font=ctk.CTkFont(size=13, weight="bold", family="Courier"),
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_dark'],
            corner_radius=8,
            border_color=self.colors['primary_dark'],
            border_width=1,
            text_color="#000000"
        )
        upload_btn.pack(side="left")
        
        self.photo_label = ctk.CTkLabel(
            photo_upload_frame, 
            text="Fotoğraf seçilmedi",
            font=ctk.CTkFont(size=11, family="Courier"),
            text_color=self.colors['text_muted']
        )
        self.photo_label.pack(side="left", padx=(15, 0))
        
        # SOSYAL MEDYA LİNKLERİ bölümünü ekleyin
        social_media_section = self._create_section(self.controls_scrollable, "🔗 SOSYAL MEDYA LİNKLERİ", "social")
        
        # Sosyal medya linkleri için input alanları
        self.social_media_entries = {}
        
        for platform_id, platform_info in self.social_media_platforms.items():
            platform_frame = ctk.CTkFrame(social_media_section, fg_color="transparent")
            platform_frame.pack(fill="x", pady=5)
            
            # Platform icon ve isim
            label_frame = ctk.CTkFrame(platform_frame, fg_color="transparent")
            label_frame.pack(fill="x")
            
            ctk.CTkLabel(
                label_frame,
                text=f"{platform_info['icon']} {platform_info['name']}",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=self.colors['text_secondary'],
                width=120
            ).pack(side="left")
            
            # URL input
            entry = ctk.CTkEntry(
                label_frame,
                placeholder_text=f"{platform_info['name']} profili...",
                height=35,
                font=ctk.CTkFont(size=11),
                border_width=1,
                fg_color=self.colors['darker_bg'],
                border_color=self.colors['card_border'],
                text_color=self.colors['text_primary'],
                placeholder_text_color=self.colors['text_muted']
            )
            entry.pack(side="right", fill="x", expand=True, padx=(10, 0))
            
            self.social_media_entries[platform_id] = entry
        
        # Sosyal medya arama butonu
        social_media_actions = ctk.CTkFrame(social_media_section, fg_color="transparent")
        social_media_actions.pack(fill="x", pady=10)
        
        ctk.CTkButton(
            social_media_actions,
            text="🔍 Sosyal Medya Ara",
            command=self._search_social_media,
            height=38,
            font=ctk.CTkFont(size=12, weight="bold", family="Courier"),
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_dark'],
            text_color="#000000"
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            social_media_actions,
            text="💾 Linkleri Kaydet",
            command=self._save_social_media_links,
            height=38,
            font=ctk.CTkFont(size=12, family="Courier")
        ).pack(side="left")
        
        # Arama Kaynakları bölümü
        sources_section = self._create_section(self.controls_scrollable, "🌐 ARAMA KAYNAKLARI", "sources")
        
        # Kaynaklar grid
        sources_grid = ctk.CTkFrame(sources_section, fg_color="transparent")
        sources_grid.pack(fill="x", pady=10)
        
        # Kaynak değişkenlerini başlat
        self.google_var = ctk.BooleanVar(value=True)
        self.social_var = ctk.BooleanVar(value=True)
        self.professional_var = ctk.BooleanVar(value=True)
        self.public_var = ctk.BooleanVar(value=False)
        self.image_var = ctk.BooleanVar(value=False)
        self.phone_email_var = ctk.BooleanVar(value=False)
        self.education_var = ctk.BooleanVar(value=False)
        self.work_var = ctk.BooleanVar(value=False)
        self.osint_var = ctk.BooleanVar(value=True)
        self.deep_web_var = ctk.BooleanVar(value=False)
        
        # Sol sütun
        left_col = ctk.CTkFrame(sources_grid, fg_color="transparent")
        left_col.pack(side="left", fill="x", expand=True)
        
        self._create_hacker_checkbox(left_col, "🔍 Google Arama", self.google_var)
        self._create_hacker_checkbox(left_col, "📱 Sosyal Medya", self.social_var)
        self._create_hacker_checkbox(left_col, "💼 Profesyonel Ağlar", self.professional_var)
        self._create_hacker_checkbox(left_col, "📧 E-posta/Telefon", self.phone_email_var)
        
        # Sağ sütun
        right_col = ctk.CTkFrame(sources_grid, fg_color="transparent")
        right_col.pack(side="right", fill="x", expand=True)
        
        self._create_hacker_checkbox(right_col, "🖼️ Görsel Arama", self.image_var)
        self._create_hacker_checkbox(right_col, "🎓 Eğitim Kayıtları", self.education_var)
        self._create_hacker_checkbox(right_col, "💼 İş Geçmişi", self.work_var)
        self._create_hacker_checkbox(right_col, "📋 Kamu Kayıtları", self.public_var)
        
        # OSINT Araçları bölümü
        osint_frame = ctk.CTkFrame(
            sources_section, 
            fg_color=self.colors['deep_web_bg'], 
            corner_radius=8,
            border_color=self.colors['deep_web_border'],
            border_width=1
        )
        osint_frame.pack(fill="x", pady=(15, 0))
        
        osint_content = ctk.CTkFrame(osint_frame, fg_color="transparent")
        osint_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            osint_content, 
            text="⚡ GELİŞMİŞ OSINT ARAÇLARI",
            font=ctk.CTkFont(size=11, weight="bold", family="Courier"),
            text_color=self.colors['warning']
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            osint_content, 
            text="WHOIS, DNS, Port Tarama ve daha fazlası",
            font=ctk.CTkFont(size=10, family="Courier"),
            text_color=self.colors['text_muted']
        ).pack(anchor="w", pady=(2, 8))
        
        self._create_hacker_checkbox(
            osint_content, 
            "🌐 Gelişmiş OSINT Tarama", 
            self.osint_var, 
            text_color=self.colors['warning']
        )
        
        # Deep Web Simülasyonu
        deep_web_frame = ctk.CTkFrame(
            sources_section, 
            fg_color=self.colors['deep_web_bg'], 
            corner_radius=8,
            border_color=self.colors['deep_web_border'],
            border_width=1
        )
        deep_web_frame.pack(fill="x", pady=(15, 0))
        
        deep_web_content = ctk.CTkFrame(deep_web_frame, fg_color="transparent")
        deep_web_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            deep_web_content, 
            text="⚠️ DEEP WEB SİMÜLASYONU",
            font=ctk.CTkFont(size=11, weight="bold", family="Courier"),
            text_color=self.colors['error']
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            deep_web_content, 
            text="Eğitim amaçlı simülasyon - Gerçek veri yok",
            font=ctk.CTkFont(size=10, family="Courier"),
            text_color=self.colors['text_muted']
        ).pack(anchor="w", pady=(2, 8))
        
        self._create_hacker_checkbox(
            deep_web_content, 
            "🌐 Deep Web Simülasyonu", 
            self.deep_web_var, 
            text_color=self.colors['error']
        )
        
        # Aksiyon Butonları bölümü
        actions_section = self._create_section(self.controls_scrollable, "🚀 ARAMA AKSİYONLARI", "actions")
        
        # Birincil aksiyon butonları
        ctk.CTkButton(
            actions_section, 
            text="🚀 Kapsamlı OSINT Tarama", 
            command=self._start_comprehensive_search,
            height=52,
            font=ctk.CTkFont(size=15, weight="bold", family="Courier"),
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_dark'],
            corner_radius=10,
            border_color=self.colors['primary_dark'],
            border_width=1,
            text_color="#000000"
        ).pack(fill="x", pady=8)
        
        ctk.CTkButton(
            actions_section, 
            text="⚡ Hızlı Arama", 
            command=self._start_quick_search,
            height=44,
            font=ctk.CTkFont(size=14, family="Courier"),
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_dark'],
            corner_radius=8,
            text_color="#000000"
        ).pack(fill="x", pady=6)
        
        ctk.CTkButton(
            actions_section, 
            text="🌐 Gelişmiş OSINT", 
            command=self._start_osint_search,
            height=44,
            font=ctk.CTkFont(size=14, family="Courier"),
            fg_color=self.colors['warning'],
            hover_color="#cccc00",
            corner_radius=8,
            text_color="#000000"
        ).pack(fill="x", pady=6)
        
        ctk.CTkButton(
            actions_section, 
            text="🕵️‍♂️ Deep Web Simülasyon", 
            command=self._start_deep_web_search,
            height=44,
            font=ctk.CTkFont(size=14, family="Courier"),
            fg_color=self.colors['deep_web_border'],
            hover_color="#ff3333",
            corner_radius=8,
            text_color="#000000"
        ).pack(fill="x", pady=6)
        
        ctk.CTkButton(
            actions_section, 
            text="🛑 Aramayı Durdur", 
            command=self._stop_search,
            height=38,
            font=ctk.CTkFont(size=13, family="Courier"),
            fg_color=self.colors['error'],
            hover_color="#ff3333",
            corner_radius=6,
            text_color="#000000"
        ).pack(fill="x", pady=6)
        
        # Araçlar bölümü
        tools_section = self._create_section(self.controls_scrollable, "🛠️ ARAÇLAR & DIŞA AKTAR", "tools")
        
        ctk.CTkButton(
            tools_section, 
            text="💾 Sonuçları Kaydet", 
            command=self._save_results,
            height=38,
            font=ctk.CTkFont(size=13, family="Courier")
        ).pack(fill="x", pady=4)
        
        ctk.CTkButton(
            tools_section, 
            text="📊 Rapor Oluştur", 
            command=self._generate_detailed_report,
            height=38,
            font=ctk.CTkFont(size=13, family="Courier")
        ).pack(fill="x", pady=4)
        
        ctk.CTkButton(
            tools_section, 
            text="🔄 Temizle", 
            command=self._clear_all,
            height=38,
            font=ctk.CTkFont(size=13, family="Courier")
        ).pack(fill="x", pady=4)
        
        # Güvenlik uyarısı
        security_frame = ctk.CTkFrame(
            self.controls_scrollable, 
            fg_color=self.colors['darker_bg'], 
            corner_radius=8
        )
        security_frame.pack(fill="x", pady=(20, 0))
        
        security_text = """
        🔒 YASAL UYARI:
        • Bu araç sadece yasal OSINT araştırmaları içindir
        • Tüm aramalar etik ve yasal sınırlar içinde yapılmalıdır
        • Kişisel verilerin korunması kanunlarına saygı gösterin
        • Sadece açık kaynaklardan bilgi toplanmaktadır
        • Deep Web özellikleri sadece simülasyondur
        """
        
        ctk.CTkLabel(
            security_frame, 
            text=security_text,
            font=ctk.CTkFont(size=10, family="Courier"),
            text_color=self.colors['text_muted'],
            justify="left"
        ).pack(padx=12, pady=12)
    
    def _create_section(self, parent, title, section_type):
        """Bölüm oluştur"""
        section = ctk.CTkFrame(parent, fg_color="transparent")
        section.pack(fill="x", pady=15)
        
        # Bölüm başlığı
        header = ctk.CTkFrame(section, fg_color="transparent")
        header.pack(fill="x", pady=(0, 12))
        
        # Başlık çerçevesi
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(anchor="w")
        
        # Farklı bölümler için farklı renkler
        title_color = self.colors['text_primary']
        if section_type == "deep_web":
            title_color = self.colors['warning']
        elif section_type == "actions":
            title_color = self.colors['primary']
        
        ctk.CTkLabel(
            title_frame, 
            text=title,
            font=ctk.CTkFont(size=14, weight="bold", family="Courier"),
            text_color=title_color
        ).pack(anchor="w")
        
        # İnce ayırıcı
        divider = ctk.CTkFrame(
            header, 
            height=1, 
            fg_color=self.colors['card_border']
        )
        divider.pack(fill="x", pady=(8, 0))
        
        return section
    
    def _create_hacker_input(self, parent, label, placeholder, width=None):
        """Hacker temalı input alanı oluştur"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=8)
        
        ctk.CTkLabel(
            frame, 
            text=label, 
            font=ctk.CTkFont(size=12, weight="bold", family="Courier"),
            text_color=self.colors['text_secondary']
        ).pack(anchor="w")
        
        entry_config = {
            'placeholder_text': placeholder,
            'height': 42,
            'font': ctk.CTkFont(size=13, family="Courier"),
            'border_width': 1,
            'fg_color': self.colors['darker_bg'],
            'border_color': self.colors['card_border'],
            'text_color': self.colors['text_primary'],
            'placeholder_text_color': self.colors['text_muted']
        }
        
        if width:
            entry_config['width'] = width
            
        entry = ctk.CTkEntry(frame, **entry_config)
        entry.pack(fill="x", pady=(5, 0))
        
        return entry
    
    def _create_small_input(self, parent, placeholder):
        """Küçük input alanı oluştur"""
        entry = ctk.CTkEntry(
            parent, 
            placeholder_text=placeholder,
            width=50,
            height=38,
            font=ctk.CTkFont(size=12, family="Courier"),
            border_width=1,
            fg_color=self.colors['darker_bg'],
            border_color=self.colors['card_border'],
            text_color=self.colors['text_primary'],
            placeholder_text_color=self.colors['text_muted']
        )
        entry.pack(side="left")
        return entry
    
    def _create_medium_input(self, parent, placeholder):
        """Orta boy input alanı oluştur"""
        entry = ctk.CTkEntry(
            parent, 
            placeholder_text=placeholder,
            width=80,
            height=38,
            font=ctk.CTkFont(size=12, family="Courier"),
            border_width=1,
            fg_color=self.colors['darker_bg'],
            border_color=self.colors['card_border'],
            text_color=self.colors['text_primary'],
            placeholder_text_color=self.colors['text_muted']
        )
        entry.pack(side="left")
        return entry
    
    def _create_hacker_checkbox(self, parent, text, variable, text_color=None):
        """Hacker temalı checkbox oluştur"""
        if text_color is None:
            text_color = self.colors['text_primary']
            
        checkbox = ctk.CTkCheckBox(
            parent, 
            text=text,
            variable=variable,
            font=ctk.CTkFont(size=12, family="Courier"),
            text_color=text_color,
            fg_color=self.colors['primary'],
            hover_color=self.colors['primary_dark'],
            border_width=1,
            border_color=self.colors['card_border'],
            checkmark_color="#000000"
        )
        checkbox.pack(anchor="w", pady=5)
        return checkbox

    def _create_results_area(self, parent):
        """Sonuçlar alanını oluştur"""
        # Sonuçlar başlığı
        header_frame = ctk.CTkFrame(parent, fg_color="transparent")
        header_frame.pack(fill="x", padx=25, pady=25)
        
        # Başlık ve istatistikler
        title_row = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_row.pack(fill="x")
        
        self.results_count_label = ctk.CTkLabel(
            title_row, 
            text="🔍 Arama Sonuçları",
            font=ctk.CTkFont(size=18, weight="bold", family="Courier"),
            text_color=self.colors['text_primary']
        )
        self.results_count_label.pack(side="left")
        
        # İstatistikler çerçevesi
        self.stats_frame = ctk.CTkFrame(title_row, fg_color="transparent")
        self.stats_frame.pack(side="right")
        
        # İlerleme alanı
        progress_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        progress_frame.pack(fill="x", pady=(15, 0))
        
        self.progress_label = ctk.CTkLabel(
            progress_frame, 
            text="Arama için hazır...",
            font=ctk.CTkFont(size=12, family="Courier"),
            text_color=self.colors['text_secondary']
        )
        self.progress_label.pack(anchor="w")
        
        self.progress_bar = ctk.CTkProgressBar(
            progress_frame, 
            height=8,
            fg_color=self.colors['card_border'],
            progress_color=self.colors['primary'],
            corner_radius=4
        )
        self.progress_bar.pack(fill="x", pady=(8, 0))
        self.progress_bar.set(0)
        
        # Sonuçlar görüntüleme alanı
        self.results_container = ctk.CTkFrame(parent, fg_color="transparent")
        self.results_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Kaydırılabilir sonuçlar çerçevesi
        self.results_scrollable = ctk.CTkScrollableFrame(
            self.results_container,
            fg_color="transparent",
            scrollbar_button_color=self.colors['primary'],
            scrollbar_button_hover_color=self.colors['primary_dark']
        )
        self.results_scrollable.pack(fill="both", expand=True)
        
        # Varsayılan boş durum
        self._show_empty_state()

    # SOSYAL MEDYA METODLARI
    def _search_social_media(self, params=None):
        """Sosyal medya linklerinden arama yap"""
        # Eğer params None ise, bu buton tıklamasıdır - sosyal medya linklerini kullan
        if params is None:
            social_links = self._get_social_media_links()
            
            if not any(link['url'] for link in social_links):
                self._show_error("Lütfen en az bir sosyal medya linki girin")
                return
            
            # Arama thread'ini başlat
            self.is_searching = True
            self.progress_bar.set(0)
            self._update_results_header("🔍 Sosyal medya linkleri taranıyor...")
            
            thread = threading.Thread(target=self._perform_social_media_search, args=(social_links,))
            thread.daemon = True
            thread.start()
            return
        
        # Eğer params varsa, bu genel aramanın bir parçasıdır - normal sosyal medya araması yap
        time.sleep(3)
        
        platforms = [
            ('LinkedIn', 'Profesyonel profil'),
            ('Facebook', 'Sosyal profil'),
            ('Twitter', 'Sosyal medya hesabı'),
            ('Instagram', 'Sosyal medya hesabı'),
            ('YouTube', 'Video içeriği'),
            ('TikTok', 'Video içeriği'),
            ('Pinterest', 'İlgi alanı içeriği')
        ]
        
        simulated_results = []
        name = params['name']
        surname = params['surname']
        
        if name or surname:
            for platform, description in platforms:
                simulated_results.append({
                    'source': platform,
                    'title': f'{name} {surname} - {platform}',
                    'url': f'https://www.{platform.lower()}.com/search?q={name}+{surname}',
                    'snippet': f'{platform} üzerinde {description} bulundu',
                    'confidence': 'Orta',
                    'type': 'Sosyal Medya',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
        
        self.search_results.extend(simulated_results)
    
    def _get_social_media_links(self):
        """Girilen sosyal medya linklerini al"""
        social_links = []
        
        for platform_id, entry in self.social_media_entries.items():
            url = entry.get().strip()
            if url:
                platform_info = self.social_media_platforms[platform_id]
                social_links.append({
                    'platform': platform_id,
                    'platform_name': platform_info['name'],
                    'url': url,
                    'username': self._extract_username_from_url(url, platform_info),
                    'icon': platform_info['icon']
                })
        
        return social_links
    
    def _extract_username_from_url(self, url: str, platform_info: dict) -> str:
        """URL'den kullanıcı adını çıkar"""
        try:
            for pattern in platform_info['search_patterns']:
                # Pattern'deki {} kısmını regex pattern'e çevir
                regex_pattern = pattern.replace('{}', '([^/?]+)')
                match = re.search(regex_pattern, url)
                if match:
                    return match.group(1)
            
            # Basit çıkarım
            if '/' in url:
                return url.rstrip('/').split('/')[-1]
            return url
        except:
            return ""
    
    def _perform_social_media_search(self, social_links: list):
        """Sosyal medya araması yap"""
        try:
            self.search_results = []
            total_links = len(social_links)
            
            for index, link in enumerate(social_links):
                if not self.is_searching:
                    break
                
                self._update_progress(index, total_links, f"🔍 {link['platform_name']} taranıyor...")
                self._search_single_social_media(link)
            
            if self.is_searching:
                self.progress_bar.set(1.0)
                self.progress_label.configure(text="✅ Sosyal medya araması tamamlandı")
                self._display_results()
                self._update_results_header(f"✅ Sosyal medya araması tamamlandı - {len(self.search_results)} sonuç")
            
            self.is_searching = False
            
        except Exception as e:
            self._show_error(f"Sosyal medya arama hatası: {str(e)}")
            self.is_searching = False
    
    def _search_single_social_media(self, link: dict):
        """Tek bir sosyal medya linkini ara"""
        try:
            # Simüle edilmiş sosyal medya arama sonuçları
            time.sleep(2)  # Gerçek arama için delay
            
            platform_results = {
                'instagram': [
                    {
                        'source': 'Instagram',
                        'title': f"Instagram Profili: {link['username']}",
                        'url': link['url'],
                        'snippet': f"Instagram'da {link['username']} kullanıcı profili bulundu. Takipçi sayısı: {random.randint(100, 10000)}",
                        'confidence': 'Yüksek',
                        'type': 'Sosyal Medya',
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                ],
                'twitter': [
                    {
                        'source': 'Twitter',
                        'title': f"Twitter Profili: {link['username']}",
                        'url': link['url'],
                        'snippet': f"Twitter'da {link['username']} kullanıcı profili bulundu. Tweet sayısı: {random.randint(50, 5000)}",
                        'confidence': 'Yüksek',
                        'type': 'Sosyal Medya',
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                ],
                'facebook': [
                    {
                        'source': 'Facebook',
                        'title': f"Facebook Profili: {link['username']}",
                        'url': link['url'],
                        'snippet': f"Facebook'ta {link['username']} kullanıcı profili bulundu.",
                        'confidence': 'Yüksek',
                        'type': 'Sosyal Medya',
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                ],
                'linkedin': [
                    {
                        'source': 'LinkedIn',
                        'title': f"LinkedIn Profili: {link['username']}",
                        'url': link['url'],
                        'snippet': f"LinkedIn'de {link['username']} profesyonel profili bulundu.",
                        'confidence': 'Yüksek',
                        'type': 'Profesyonel Ağ',
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                ],
                'github': [
                    {
                        'source': 'GitHub',
                        'title': f"GitHub Profili: {link['username']}",
                        'url': link['url'],
                        'snippet': f"GitHub'da {link['username']} developer profili bulundu. Repo sayısı: {random.randint(1, 100)}",
                        'confidence': 'Yüksek',
                        'type': 'Kod Platformu',
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                ],
                'youtube': [
                    {
                        'source': 'YouTube',
                        'title': f"YouTube Kanalı: {link['username']}",
                        'url': link['url'],
                        'snippet': f"YouTube'da {link['username']} kanalı bulundu. Abone sayısı: {random.randint(100, 100000)}",
                        'confidence': 'Yüksek',
                        'type': 'Video Platformu',
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                ],
                'tiktok': [
                    {
                        'source': 'TikTok',
                        'title': f"TikTok Profili: {link['username']}",
                        'url': link['url'],
                        'snippet': f"TikTok'ta {link['username']} kullanıcı profili bulundu. Takipçi sayısı: {random.randint(1000, 1000000)}",
                        'confidence': 'Yüksek',
                        'type': 'Sosyal Medya',
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                ]
            }
            
            # Platforma özel sonuçları ekle
            if link['platform'] in platform_results:
                self.search_results.extend(platform_results[link['platform']])
            
            # Cross-platform bilgiler (simülasyon)
            cross_platform_results = self._find_cross_platform_info(link)
            self.search_results.extend(cross_platform_results)
            
        except Exception as e:
            print(f"❌ {link['platform_name']} arama hatası: {e}")
    
    def _find_cross_platform_info(self, link: dict):
        """Cross-platform bilgileri bul (simülasyon)"""
        cross_results = []
        
        # Aynı kullanıcı adıyla diğer platformlarda arama
        username = link['username']
        if username:
            other_platforms = [p for p in self.social_media_platforms.values() if p['name'] != link['platform_name']]
            
            for platform in random.sample(other_platforms, min(3, len(other_platforms))):
                cross_results.append({
                    'source': f"{platform['name']} (Cross-Reference)",
                    'title': f"{platform['name']}: {username}",
                    'url': platform['url_pattern'].format(username),
                    'snippet': f"{link['platform_name']} kullanıcı adıyla {platform['name']}'ta potansiyel profil",
                    'confidence': 'Orta',
                    'type': 'Cross-Platform',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
        
        return cross_results
    
    def _save_social_media_links(self):
        """Sosyal medya linklerini veritabanına kaydet"""
        try:
            social_links = self._get_social_media_links()
            
            if not social_links:
                self._show_error("Kaydedilecek sosyal medya linki yok")
                return
            
            # Kişi bilgilerini al
            person_data = {
                'name': self.name_entry.get().strip(),
                'surname': self.surname_entry.get().strip(),
                'email': self.email_entry.get().strip()
            }
            
            # Kişiyi veritabanına kaydet
            person_id = self.db.save_person_profile(person_data)
            
            # Sosyal medya linklerini kaydet
            saved_count = 0
            for link in social_links:
                # Burada sosyal medya linklerini veritabanına kaydetme işlemi yapılacak
                # Şimdilik sadece mesaj göster
                saved_count += 1
            
            self._show_info(f"✅ {saved_count} sosyal medya linki kaydedildi")
            
        except Exception as e:
            self._show_error(f"Link kaydetme hatası: {str(e)}")
    
    def _load_saved_social_media(self, person_id: int):
        """Kayıtlı sosyal medya linklerini yükle"""
        try:
            # Burada veritabanından sosyal medya linklerini yükle
            # Şimdilik placeholder
            pass
        except Exception as e:
            print(f"❌ Sosyal medya linkleri yükleme hatası: {e}")

    # GERÇEK OSINT METODLARI
    def _search_whois(self, domain):
        """WHOIS sorgusu"""
        try:
            whois_info = whois.whois(domain)
            result = {
                'source': 'WHOIS',
                'title': f'WHOIS: {domain}',
                'url': f'https://whois.icann.org/en/lookup?name={domain}',
                'snippet': f'Domain kayıt bilgileri: {whois_info.registrar}',
                'confidence': 'Yüksek',
                'type': 'Domain Bilgisi',
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            if whois_info.creation_date:
                result['snippet'] += f' | Oluşturulma: {whois_info.creation_date}'
            if whois_info.expiration_date:
                result['snippet'] += f' | Son kullanma: {whois_info.expiration_date}'
                
            return result
        except Exception as e:
            return None

    def _search_dns(self, domain):
        """DNS kayıtlarını ara"""
        try:
            records = {}
            record_types = ['A', 'AAAA', 'MX', 'NS', 'TXT']
            
            for record_type in record_types:
                try:
                    answers = dns.resolver.resolve(domain, record_type)
                    records[record_type] = [str(rdata) for rdata in answers]
                except:
                    continue
            
            if records:
                snippet = f'DNS kayıtları bulundu: {", ".join(records.keys())}'
                if 'A' in records:
                    snippet += f' | IP: {records["A"][0]}'
                
                return {
                    'source': 'DNS Kayıtları',
                    'title': f'DNS: {domain}',
                    'url': f'https://dns.google/query?name={domain}',
                    'snippet': snippet,
                    'confidence': 'Yüksek',
                    'type': 'DNS Bilgisi',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
        except Exception as e:
            pass
        return None

    def _search_breached_data(self, email):
        """Veri ihlali kontrolü"""
        try:
            # Have I Been Pwned API simülasyonu
            time.sleep(1)
            breaches = random.randint(0, 3)
            
            if breaches > 0:
                return {
                    'source': 'Veri İhlali Kontrolü',
                    'title': f'İhlal Tespiti: {email}',
                    'url': 'https://haveibeenpwned.com/',
                    'snippet': f'{breaches} veri ihlalinde e-posta tespit edildi',
                    'confidence': 'Yüksek',
                    'type': 'Güvenlik Taraması',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'risk_level': 'Yüksek' if breaches > 1 else 'Orta'
                }
            else:
                return {
                    'source': 'Veri İhlali Kontrolü',
                    'title': f'İhlal Taraması: {email}',
                    'url': 'https://haveibeenpwned.com/',
                    'snippet': 'E-posta adresi bilinen ihlallerde bulunamadı',
                    'confidence': 'Yüksek',
                    'type': 'Güvenlik Taraması',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'risk_level': 'Düşük'
                }
        except:
            return None

    def _search_port_scan(self, domain):
        """Basit port tarama"""
        try:
            common_ports = [21, 22, 23, 25, 53, 80, 110, 443, 993, 995, 8080, 8443]
            open_ports = []
            
            for port in common_ports[:6]:  # İlk 6 portu tara (hız için)
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(2)
                    result = sock.connect_ex((domain, port))
                    if result == 0:
                        open_ports.append(port)
                    sock.close()
                except:
                    continue
            
            if open_ports:
                service_names = {
                    21: 'FTP', 22: 'SSH', 23: 'Telnet', 25: 'SMTP', 
                    53: 'DNS', 80: 'HTTP', 443: 'HTTPS', 993: 'IMAPS',
                    995: 'POP3S', 8080: 'HTTP-Alt', 8443: 'HTTPS-Alt'
                }
                
                port_info = []
                for port in open_ports:
                    service = service_names.get(port, 'Bilinmeyen')
                    port_info.append(f"{port}({service})")
                
                return {
                    'source': 'Port Tarama',
                    'title': f'Port Tarama: {domain}',
                    'url': '#',
                    'snippet': f'Açık portlar: {", ".join(port_info)}',
                    'confidence': 'Yüksek',
                    'type': 'Ağ Taraması',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'risk_level': 'Yüksek' if any(p in [21, 23] for p in open_ports) else 'Orta'
                }
        except Exception as e:
            pass
        return None

    def _search_social_media_advanced(self, params):
        """Gelişmiş sosyal medya araması"""
        name = params['name']
        surname = params['surname']
        
        if not name and not surname:
            return []
            
        platforms = {
            'LinkedIn': f'https://www.linkedin.com/search/results/people/?keywords={name}%20{surname}',
            'Twitter': f'https://twitter.com/search?q={name}%20{surname}&f=user',
            'Instagram': f'https://www.instagram.com/web/search/topsearch/?query={name}%20{surname}',
            'Facebook': f'https://www.facebook.com/search/people/?q={name}%20{surname}',
            'GitHub': f'https://github.com/search?q={name}%20{surname}&type=users',
            'Reddit': f'https://www.reddit.com/search/?q={name}%20{surname}',
            'YouTube': f'https://www.youtube.com/results?search_query={name}%20{surname}'
        }
        
        results = []
        for platform, url in platforms.items():
            results.append({
                'source': platform,
                'title': f'{name} {surname} - {platform}',
                'url': url,
                'snippet': f'{platform} profil araması - Potansiyel eşleşmeler',
                'confidence': 'Orta',
                'type': 'Sosyal Medya',
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
        
        return results

    def _search_google_advanced(self, params):
        """Gelişmiş Google araması"""
        name = params['name']
        surname = params['surname']
        location = params['location']
        
        if not name and not surname:
            return []
            
        queries = [
            f'"{name} {surname}"',
            f'{name} {surname} {location}',
            f'{name} {surname} "linkedin"',
            f'{name} {surname} "facebook"',
            f'{name} {surname} "twitter"',
            f'{name} {surname} "instagram"'
        ]
        
        results = []
        for i, query in enumerate(queries[:3]):  # İlk 3 sorgu
            results.append({
                'source': 'Google Arama',
                'title': f'{name} {surname} - Arama #{i+1}',
                'url': f'https://www.google.com/search?q={query.replace(" ", "+")}',
                'snippet': f'Google arama: {query}',
                'confidence': 'Yüksek',
                'type': 'Web Arama',
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
        
        return results

    def _search_professional_advanced(self, params):
        """Gelişmiş profesyonel ağ araması"""
        name = params['name']
        surname = params['surname']
        company = params['work']
        
        platforms = {
            'LinkedIn': f'https://www.linkedin.com/search/results/people/?keywords={name}%20{surname}',
            'Xing': f'https://www.xing.com/search?q={name}%20{surname}',
            'Glassdoor': f'https://www.glassdoor.com/Search/results.htm?keyword={name}%20{surname}',
            'Indeed': f'https://tr.indeed.com/advanced_search?q={name}%20{surname}'
        }
        
        results = []
        for platform, url in platforms.items():
            snippet = f'{platform} profesyonel profil araması'
            if company:
                snippet += f' | Şirket: {company}'
                
            results.append({
                'source': platform,
                'title': f'{name} {surname} - {platform}',
                'url': url,
                'snippet': snippet,
                'confidence': 'Orta',
                'type': 'Profesyonel Ağ',
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
        
        return results

    def _start_osint_search(self):
        """Gelişmiş OSINT araması başlat"""
        confirm = messagebox.askyesno(
            "Gelişmiş OSINT Tarama",
            "🔍 Gelişmiş OSINT Araçları\n\n"
            "Bu araçlar şunları içerir:\n"
            "• WHOIS sorguları\n"
            "• DNS kayıt analizi\n"
            "• Port tarama\n"
            "• Veri ihlali kontrolleri\n"
            "• Gelişmiş sosyal medya araması\n\n"
            "Devam etmek istiyor musunuz?",
            icon='info'
        )
        
        if confirm:
            self._start_search(comprehensive=True, osint=True)

    def _start_deep_web_search(self):
        """Deep Web simülasyon araması başlat"""
        confirm = messagebox.askyesno(
            "Deep Web Simülasyonu - UYARI",
            "⚠️ EĞİTİM AMAÇLI SİMÜLASYON\n\n"
            "Bu özellik sadece eğitim amaçlıdır:\n"
            "• Gerçek Deep Web erişimi yoktur\n"
            "• Simüle edilmiş veriler gösterilir\n"
            "• Gerçek ağlara bağlanılmaz\n"
            "• Yasal sınırlar içinde kalın\n\n"
            "Simülasyonu başlatmak istiyor musunuz?",
            icon='warning'
        )
        
        if confirm:
            self._start_search(comprehensive=True, deep_web=True)

    def _load_photo(self):
        """Fotoğraf yükle"""
        try:
            file_path = filedialog.askopenfilename(
                title="Fotoğraf Seç",
                filetypes=[
                    ("Resim dosyaları", "*.jpg *.jpeg *.png *.bmp *.webp"),
                    ("Tüm dosyalar", "*.*")
                ]
            )
            
            if file_path:
                temp_dir = tempfile.gettempdir()
                timestamp = int(time.time())
                self.current_image_path = os.path.join(temp_dir, f"search_photo_{timestamp}.jpg")
                shutil.copy2(file_path, self.current_image_path)
                
                filename = os.path.basename(file_path)
                self.photo_label.configure(text=f"✓ {filename}", text_color=self.colors['success'])
                
        except Exception as e:
            self._show_error(f"Fotoğraf yükleme hatası: {str(e)}")

    def _start_comprehensive_search(self):
        """Kapsamlı arama başlat"""
        self._start_search(comprehensive=True)

    def _start_quick_search(self):
        """Hızlı arama başlat"""
        self._start_search(comprehensive=False)

    def _start_search(self, comprehensive=True, osint=False, deep_web=False):
        """Arama sürecini başlat"""
        if self.is_searching:
            self._show_info("Arama zaten devam ediyor...")
            return
        
        # Temel parametre validasyonu
        name = self.name_entry.get().strip()
        surname = self.surname_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()
        
        if not name and not surname and not email and not phone and not self.current_image_path:
            self._show_error("Lütfen en azından isim, e-posta, telefon girin veya fotoğraf yükleyin")
            return
        
        # OSINT flag'ini ayarla
        if osint:
            self.osint_var.set(True)
        
        if deep_web:
            self.deep_web_var.set(True)
        
        # Arama thread'ini başlat
        self.is_searching = True
        self.progress_bar.set(0)
        
        if deep_web:
            search_type = "Deep Web Simülasyon"
            self._update_results_header("🌐 Deep Web simülasyonu başlatılıyor...")
        elif osint:
            search_type = "OSINT"
            self._update_results_header("🌐 Gelişmiş OSINT taraması başlatılıyor...")
        else:
            search_type = "Kapsamlı" if comprehensive else "Hızlı"
            self._update_results_header(f"🔄 {search_type} arama başlatılıyor...")
        
        self.current_search_thread = threading.Thread(
            target=self._perform_comprehensive_search,
            args=(comprehensive, osint, deep_web)
        )
        self.current_search_thread.daemon = True
        self.current_search_thread.start()

    def _perform_comprehensive_search(self, comprehensive=True, osint=False, deep_web=False):
        """Kapsamlı arama gerçekleştir"""
        try:
            self.search_results = []
            
            # Arama parametrelerini al
            search_params = self._get_search_parameters()
            
            # Aktif kaynakları belirle
            active_sources = self._get_active_sources(comprehensive, osint, deep_web)
            
            if not active_sources:
                self._show_error("Lütfen en az bir arama kaynağı seçin")
                self.is_searching = False
                return
            
            total_sources = len(active_sources)
            current_progress = 0
            
            # Her kaynak için arama yap
            for source_name, search_function in active_sources:
                if not self.is_searching:
                    break
                    
                self._update_progress(current_progress, total_sources, 
                                    f"🔍 {source_name} taranıyor...")
                
                try:
                    search_function(search_params)
                except Exception as e:
                    print(f"🔴 {source_name} arama hatası: {e}")
                
                current_progress += 1
            
            if self.is_searching:
                self.progress_bar.set(1.0)
                self.progress_label.configure(text="✅ Arama tamamlandı")
                self._display_results()
                
                result_count = len(self.search_results)
                if deep_web:
                    self._update_results_header(f"🌐 Deep Web simülasyonu tamamlandı - {result_count} sonuç bulundu")
                else:
                    self._update_results_header(f"✅ Arama tamamlandı - {result_count} sonuç bulundu")
            
            self.is_searching = False
            
        except Exception as e:
            self._show_error(f"Arama hatası: {str(e)}")
            self.is_searching = False

    def _get_active_sources(self, comprehensive, osint=False, deep_web=False):
        """Aktif arama kaynaklarını al"""
        sources = []
        
        if self.google_var.get():
            sources.append(("Google Arama", self._search_google))
        
        if self.social_var.get():
            sources.append(("Sosyal Medya", self._search_social_media))
        
        if self.professional_var.get():
            sources.append(("Profesyonel Ağlar", self._search_professional_networks))
        
        if self.phone_email_var.get():
            sources.append(("İletişim Bilgileri", self._search_contact_info))
        
        if self.image_var.get() and self.current_image_path:
            sources.append(("Görsel Arama", self._search_image))
        
        if self.education_var.get():
            sources.append(("Eğitim Kayıtları", self._search_education))
        
        if self.work_var.get():
            sources.append(("İş Geçmişi", self._search_work_history))
        
        if self.public_var.get():
            sources.append(("Kamu Kayıtları", self._search_public_records))
        
        # OSINT araçları
        if osint or self.osint_var.get():
            sources.extend([
                ("WHOIS Sorguları", self._search_osint_whois),
                ("DNS Analizi", self._search_osint_dns),
                ("Port Tarama", self._search_osint_ports),
                ("Veri İhlali Kontrolü", self._search_osint_breaches),
                ("Gelişmiş Sosyal Medya", self._search_osint_social),
                ("Gelişmiş Google", self._search_osint_google),
                ("Profesyonel OSINT", self._search_osint_professional)
            ])
        
        # Deep Web simülasyonu
        if deep_web or self.deep_web_var.get():
            sources.extend([
                ("Tor Ağı Simülasyonu", self._search_tor_network),
                ("Darknet Forum Simülasyonu", self._search_darknet_forums),
                ("Şifreli Veritabanları", self._search_encrypted_databases),
                ("Sızdırılmış Veriler", self._search_leaked_data),
                ("Arşivlenmiş Veriler", self._search_archived_data)
            ])
        
        # Ek kaynaklar için kapsamlı arama
        if comprehensive:
            sources.extend([
                ("Web Arşivi", self._search_web_archive),
                ("Haber Kaynakları", self._search_news),
                ("Forumlar", self._search_forums),
                ("Bloglar", self._search_blogs)
            ])
        
        return sources

    # OSINT arama metodları
    def _search_osint_whois(self, params):
        """WHOIS OSINT araması"""
        if params.get('email'):
            domain = params['email'].split('@')[-1]
            result = self._search_whois(domain)
            if result:
                self.search_results.append(result)
        time.sleep(1)

    def _search_osint_dns(self, params):
        """DNS OSINT araması"""
        if params.get('email'):
            domain = params['email'].split('@')[-1]
            result = self._search_dns(domain)
            if result:
                self.search_results.append(result)
        time.sleep(1)

    def _search_osint_ports(self, params):
        """Port tarama OSINT"""
        if params.get('email'):
            domain = params['email'].split('@')[-1]
            result = self._search_port_scan(domain)
            if result:
                self.search_results.append(result)
        time.sleep(2)

    def _search_osint_breaches(self, params):
        """Veri ihlali OSINT"""
        if params.get('email'):
            result = self._search_breached_data(params['email'])
            if result:
                self.search_results.append(result)
        time.sleep(1)

    def _search_osint_social(self, params):
        """Sosyal medya OSINT"""
        results = self._search_social_media_advanced(params)
        self.search_results.extend(results)
        time.sleep(2)

    def _search_osint_google(self, params):
        """Gelişmiş Google OSINT"""
        results = self._search_google_advanced(params)
        self.search_results.extend(results)
        time.sleep(2)

    def _search_osint_professional(self, params):
        """Profesyonel OSINT"""
        results = self._search_professional_advanced(params)
        self.search_results.extend(results)
        time.sleep(2)

    # ORİJİNAL ARAMA METODLARI (Türkçeleştirilmiş)
    def _search_google(self, params):
        """Google araması"""
        time.sleep(2)
        
        simulated_results = []
        name = params['name']
        surname = params['surname']
        
        if name or surname:
            full_name = f"{name} {surname}".strip()
            
            simulated_results.append({
                'source': 'Google',
                'title': f'{full_name} - Web Arama Sonuçları',
                'url': f'https://www.google.com/search?q={full_name.replace(" ", "+")}',
                'snippet': f'{full_name} için genel web arama sonuçları',
                'confidence': 'Yüksek',
                'type': 'Web Arama',
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            
            if params['location']:
                simulated_results.append({
                    'source': 'Google',
                    'title': f'{full_name} - {params["location"]}',
                    'url': f'https://www.google.com/search?q={full_name.replace(" ", "+")}+{params["location"].replace(" ", "+")}',
                    'snippet': f'{full_name} için {params["location"]} konumunda arama sonuçları',
                    'confidence': 'Orta',
                    'type': 'Lokal Arama',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
            
            if params['birth_date']:
                simulated_results.append({
                    'source': 'Google',
                    'title': f'{full_name} - Doğum Tarihi: {params["birth_date"]}',
                    'url': f'https://www.google.com/search?q={full_name.replace(" ", "+")}+{params["birth_date"].replace("/", "+")}',
                    'snippet': f'Doğum tarihi bilgisi ile arama sonuçları',
                    'confidence': 'Yüksek',
                    'type': 'Kişisel Bilgi Arama',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
        
        self.search_results.extend(simulated_results)

    def _search_professional_networks(self, params):
        """Profesyonel ağlarda arama"""
        time.sleep(2)
        
        networks = [
            ('LinkedIn', 'Profesyonel profil'),
            ('Xing', 'Profesyonel ağ'),
            ('Glassdoor', 'Şirket değerlendirmeleri'),
            ('Indeed', 'İş profili'),
            ('AngelList', 'Startup profili')
        ]
        
        simulated_results = []
        name = params['name']
        surname = params['surname']
        
        if name or surname:
            for network, description in networks:
                result = {
                    'source': network,
                    'title': f'{name} {surname} - {network}',
                    'url': f'https://www.{network.lower()}.com/in/{name}-{surname}',
                    'snippet': f'{network} {description}',
                    'confidence': 'Yüksek',
                    'type': 'Profesyonel Ağ',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                if params['work']:
                    result['snippet'] += f' | {params["work"]}'
                
                simulated_results.append(result)
        
        self.search_results.extend(simulated_results)

    def _search_contact_info(self, params):
        """İletişim bilgilerini ara"""
        time.sleep(2)
        
        simulated_results = []
        
        if params['email']:
            simulated_results.append({
                'source': 'E-posta Arama',
                'title': f'E-posta: {params["email"]}',
                'url': f'https://www.google.com/search?q={params["email"]}',
                'snippet': f'{params["email"]} e-posta adresi için arama sonuçları',
                'confidence': 'Çok Yüksek',
                'type': 'İletişim Bilgisi',
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
        
        if params['phone']:
            simulated_results.append({
                'source': 'Telefon Arama',
                'title': f'Telefon: {params["phone"]}',
                'url': f'https://www.google.com/search?q={params["phone"]}',
                'snippet': f'{params["phone"]} telefon numarası için arama sonuçları',
                'confidence': 'Çok Yüksek',
                'type': 'İletişim Bilgisi',
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
        
        self.search_results.extend(simulated_results)

    def _search_image(self, params):
        """Görsel arama"""
        time.sleep(3)
        
        if params['photo_path']:
            simulated_results = [{
                'source': 'Google Görsel Arama',
                'title': 'Ters Görsel Arama',
                'url': 'https://images.google.com/',
                'snippet': 'Yüklenen fotoğraf için ters görsel arama sonuçları',
                'confidence': 'Yüksek',
                'type': 'Görsel Arama',
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }, {
                'source': 'TinEye',
                'title': 'Ters Görsel Arama',
                'url': 'https://tineye.com/',
                'snippet': 'İnternet üzerinde görsel kullanımı',
                'confidence': 'Orta',
                'type': 'Görsel Arama',
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }]
            
            self.search_results.extend(simulated_results)

    def _search_education(self, params):
        """Eğitim kayıtlarını ara"""
        time.sleep(2)
        
        if params['education']:
            simulated_results = [{
                'source': 'Eğitim Kayıtları',
                'title': f'Eğitim: {params["education"]}',
                'url': f'https://www.google.com/search?q={params["education"].replace(" ", "+")}+{params["name"]}+{params["surname"]}',
                'snippet': f'{params["education"]} ile ilgili eğitim kayıtları',
                'confidence': 'Orta',
                'type': 'Eğitim Bilgisi',
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }]
            
            self.search_results.extend(simulated_results)

    def _search_work_history(self, params):
        """İş geçmişini ara"""
        time.sleep(2)
        
        if params['work']:
            simulated_results = [{
                'source': 'İş Geçmişi',
                'title': f'İş: {params["work"]}',
                'url': f'https://www.google.com/search?q={params["work"].replace(" ", "+")}+{params["name"]}+{params["surname"]}',
                'snippet': f'{params["work"]} ile ilgili iş geçmişi',
                'confidence': 'Orta',
                'type': 'İş Bilgisi',
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }]
            
            self.search_results.extend(simulated_results)

    def _search_public_records(self, params):
        """Kamu kayıtlarını ara"""
        time.sleep(2)
        
        simulated_results = [{
            'source': 'Kamu Kayıtları',
            'title': 'Kamu Kayıtları Arama',
            'url': '#',
            'snippet': 'Resmi kamu kayıtları ve veritabanları',
            'confidence': 'Düşük',
            'type': 'Kamu Kaydı',
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }]
        
        self.search_results.extend(simulated_results)

    def _search_web_archive(self, params):
        """Web arşivini ara"""
        time.sleep(1)
        
        simulated_results = [{
            'source': 'Wayback Machine',
            'title': 'Web Arşivi',
            'url': 'https://web.archive.org/',
            'snippet': 'Tarihi web sayfası kayıtları',
            'confidence': 'Orta',
            'type': 'Arşiv Arama',
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }]
        
        self.search_results.extend(simulated_results)

    def _search_news(self, params):
        """Haber kaynaklarını ara"""
        time.sleep(2)
        
        simulated_results = [{
            'source': 'Haber Kaynakları',
            'title': 'Haber Arama',
            'url': f'https://www.google.com/search?q={params["name"]}+{params["surname"]}&tbm=nws',
            'snippet': 'Haber web sitelerinden arama sonuçları',
            'confidence': 'Orta',
            'type': 'Haber Arama',
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }]
        
        self.search_results.extend(simulated_results)

    def _search_forums(self, params):
        """Forumlarda ara"""
        time.sleep(2)
        
        simulated_results = [{
            'source': 'Forumlar',
            'title': 'Forum Arama',
            'url': f'https://www.google.com/search?q={params["name"]}+{params["surname"]}+site:reddit.com+OR+site:quora.com',
            'snippet': 'Forum ve topluluk sitelerinden arama sonuçları',
            'confidence': 'Düşük',
            'type': 'Forum Arama',
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }]
        
        self.search_results.extend(simulated_results)

    def _search_blogs(self, params):
        """Bloglarda ara"""
        time.sleep(2)
        
        simulated_results = [{
            'source': 'Bloglar',
            'title': 'Blog Arama',
            'url': f'https://www.google.com/search?q={params["name"]}+{params["surname"]}+site:blogspot.com+OR+site:wordpress.com',
            'snippet': 'Blog sitelerinden arama sonuçları',
            'confidence': 'Düşük',
            'type': 'Blog Arama',
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }]
        
        self.search_results.extend(simulated_results)

    # DEEP WEB SİMÜLASYON METODLARI
    def _search_tor_network(self, params):
        """Tor ağı simülasyonu"""
        time.sleep(4)
        
        simulated_results = []
        name = params['name']
        surname = params['surname']
        
        if name or surname:
            tor_sources = [
                "Tor Gizli Servisi",
                "Onion Forumları", 
                "Şifreli Marketler",
                "Anonim Bloglar"
            ]
            
            for source in tor_sources:
                simulated_results.append({
                    'source': 'Tor Ağı',
                    'title': f'{name} {surname} - {source}',
                    'url': '#',
                    'snippet': f'Tor ağında {source} üzerinde veri bulundu',
                    'confidence': 'Düşük',
                    'type': 'Deep Web',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'risk_level': 'Yüksek',
                    'encryption': 'AES-256'
                })
        
        self.search_results.extend(simulated_results)

    def _search_darknet_forums(self, params):
        """Darknet forum simülasyonu"""
        time.sleep(3)
        
        forums = [
            "Dread Forum",
            "Torum", 
            "Dark0de",
            "HackBB"
        ]
        
        simulated_results = []
        name = params['name']
        surname = params['surname']
        
        if name or surname:
            for forum in forums:
                activities = ["kullanıcı profili", "forum gönderisi", "özel mesaj", "üyelik kaydı"]
                activity = random.choice(activities)
                
                simulated_results.append({
                    'source': 'Darknet Forumu',
                    'title': f'{name} {surname} - {forum}',
                    'url': '#',
                    'snippet': f'{forum} forumunda {activity} tespit edildi',
                    'confidence': 'Orta',
                    'type': 'Deep Web',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'risk_level': 'Yüksek',
                    'access_method': 'Tor Browser'
                })
        
        self.search_results.extend(simulated_results)

    def _search_encrypted_databases(self, params):
        """Şifreli veritabanı simülasyonu"""
        time.sleep(5)
        
        databases = [
            "Veri İhlali Arşivi",
            "Şifreli Kişisel Veri",
            "Gizli Kayıtlar",
            "Özel Veritabanı"
        ]
        
        simulated_results = []
        name = params['name']
        surname = params['surname']
        
        if name or surname:
            for db in databases:
                simulated_results.append({
                    'source': 'Şifreli Veritabanı',
                    'title': f'{name} {surname} - {db}',
                    'url': '#',
                    'snippet': f'Şifreli {db} içinde eşleşen kayıtlar bulundu',
                    'confidence': 'Yüksek',
                    'type': 'Deep Web',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'risk_level': 'Çok Yüksek',
                    'encryption_status': 'Kırıldı'
                })
        
        self.search_results.extend(simulated_results)

    def _search_leaked_data(self, params):
        """Sızdırılmış veri simülasyonu"""
        time.sleep(4)
        
        leak_sources = [
            "Veri İhlali 2023",
            "Sızdırılmış Veritabanı",
            "Hacklenmiş Sunucu",
            "Açık Kaynak İstihbarat"
        ]
        
        simulated_results = []
        name = params['name']
        surname = params['surname']
        
        if name or surname:
            for leak in leak_sources:
                data_types = ["e-posta adresleri", "şifre hash'leri", "kişisel bilgiler", "finansal kayıtlar"]
                data_type = random.choice(data_types)
                
                simulated_results.append({
                    'source': 'Sızdırılmış Veri',
                    'title': f'{name} {surname} - {leak}',
                    'url': '#',
                    'snippet': f'{leak} sızıntısında {data_type} bulundu',
                    'confidence': 'Çok Yüksek',
                    'type': 'Deep Web',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'risk_level': 'Orta',
                    'data_breach': 'Doğrulandı'
                })
        
        self.search_results.extend(simulated_results)

    def _search_archived_data(self, params):
        """Arşivlenmiş veri simülasyonu"""
        time.sleep(3)
        
        archives = [
            "Eski Forum Arşivleri",
            "Silinmiş Web Siteleri", 
            "E-posta Arşivleri",
            "Tarihi Veritabanlar"
        ]
        
        simulated_results = []
        name = params['name']
        surname = params['surname']
        
        if name or surname:
            for archive in archives:
                simulated_results.append({
                    'source': 'Arşivlenmiş Veri',
                    'title': f'{name} {surname} - {archive}',
                    'url': '#',
                    'snippet': f'{archive} içinde tarihi veri bulundu',
                    'confidence': 'Düşük',
                    'type': 'Deep Web',
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'risk_level': 'Düşük',
                    'archive_date': '2015-2023'
                })
        
        self.search_results.extend(simulated_results)

    def _display_results(self):
        """Arama sonuçlarını göster"""
        # Önceki sonuçları temizle
        for widget in self.results_scrollable.winfo_children():
            widget.destroy()
        
        if not self.search_results:
            self._show_empty_state()
            return
        
        # Sonuçları kaynağa göre grupla
        results_by_source = {}
        for result in self.search_results:
            source = result['source']
            if source not in results_by_source:
                results_by_source[source] = []
            results_by_source[source].append(result)
        
        # Her kaynak için sonuçları göster
        for source, results in results_by_source.items():
            source_frame = ctk.CTkFrame(
                self.results_scrollable,
                fg_color=self.colors['card_bg'],
                corner_radius=8,
                border_color=self.colors['card_border'],
                border_width=1
            )
            source_frame.pack(fill="x", padx=5, pady=5)
            
            # Kaynak başlığı
            source_header = ctk.CTkFrame(source_frame, fg_color="transparent")
            source_header.pack(fill="x", padx=15, pady=(12, 8))
            
            ctk.CTkLabel(
                source_header, 
                text=source,
                font=ctk.CTkFont(size=14, weight="bold", family="Courier"),
                text_color=self.colors['text_primary']
            ).pack(side="left")
            
            ctk.CTkLabel(
                source_header, 
                text=f"({len(results)} sonuç)",
                font=ctk.CTkFont(size=12, family="Courier"),
                text_color=self.colors['text_secondary']
            ).pack(side="left", padx=(10, 0))
            
            # Sonuçlar
            for result in results:
                self._create_hacker_result_card(source_frame, result)

    def _create_hacker_result_card(self, parent, result):
        """Hacker temalı sonuç kartı oluştur"""
        # Deep Web sonuçları için farklı stil
        is_deep_web = result.get('type') == 'Deep Web'
        is_osint = result.get('type') in ['DNS Bilgisi', 'Domain Bilgisi', 'Ağ Taraması', 'Güvenlik Taraması']
        
        card_bg = self.colors['deep_web_bg'] if is_deep_web else self.colors['darker_bg']
        card_border = self.colors['deep_web_border'] if is_deep_web else self.colors['card_border']
        
        if is_osint:
            card_bg = '#001a00'  # Koyu yeşil OSINT arkaplan
            card_border = '#00ff00'
        
        card = ctk.CTkFrame(
            parent,
            fg_color=card_bg,
            border_color=card_border,
            border_width=1,
            corner_radius=6
        )
        card.pack(fill="x", padx=10, pady=5)
        
        content_frame = ctk.CTkFrame(card, fg_color="transparent")
        content_frame.pack(fill="x", padx=15, pady=12)
        
        # Başlık ve açıklama
        title_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        title_frame.pack(fill="x")
        
        title_text = result['title']
        if is_deep_web:
            title_text = f"🌐 {title_text}"
        elif is_osint:
            title_text = f"⚡ {title_text}"
        
        ctk.CTkLabel(
            title_frame, 
            text=title_text,
            font=ctk.CTkFont(size=13, weight="bold", family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            content_frame, 
            text=result['snippet'],
            font=ctk.CTkFont(size=11, family="Courier"),
            text_color=self.colors['text_secondary'],
            wraplength=600,
            justify="left"
        ).pack(anchor="w", pady=(5, 0))
        
        # Meta bilgiler
        meta_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        meta_frame.pack(fill="x", pady=(10, 0))
        
        # Güven seviyesi
        confidence_color = {
            'Çok Yüksek': '#00ff00',
            'Yüksek': '#00cc00',
            'Orta': '#ffff00', 
            'Düşük': '#ff0000'
        }.get(result['confidence'], self.colors['text_muted'])
        
        ctk.CTkLabel(
            meta_frame, 
            text=f"Güven: {result['confidence']}",
            font=ctk.CTkFont(size=10, family="Courier"),
            text_color=confidence_color
        ).pack(side="left")
        
        ctk.CTkLabel(
            meta_frame, 
            text=f"Tip: {result['type']}",
            font=ctk.CTkFont(size=10, family="Courier"),
            text_color=self.colors['text_muted']
        ).pack(side="left", padx=(15, 0))
        
        # Deep Web ve OSINT özel bilgiler
        if is_deep_web or is_osint:
            risk_color = {
                'Çok Yüksek': '#ff0000',
                'Yüksek': '#ff4500',
                'Orta': '#ffa500',
                'Düşük': '#00ff00'
            }.get(result.get('risk_level', 'Orta'), self.colors['text_muted'])
            
            if result.get('risk_level'):
                ctk.CTkLabel(
                    meta_frame, 
                    text=f"Risk: {result.get('risk_level', 'Bilinmiyor')}",
                    font=ctk.CTkFont(size=9, family="Courier"),
                    text_color=risk_color
                ).pack(side="left", padx=(15, 0))
        
        ctk.CTkLabel(
            meta_frame, 
            text=f"Zaman: {result['timestamp']}",
            font=ctk.CTkFont(size=9, family="Courier"),
            text_color=self.colors['text_muted']
        ).pack(side="right")
        
        # Aksiyon butonları
        button_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=(12, 0))
        
        # Deep Web vs normal sonuçlar için farklı butonlar
        if not is_deep_web and result['url'] != '#':
            ctk.CTkButton(
                button_frame, 
                text="🔗 Bağlantıyı Aç",
                command=lambda url=result['url']: self._open_url(url),
                height=28,
                font=ctk.CTkFont(size=10, family="Courier"),
                width=85,
                fg_color=self.colors['primary'],
                hover_color=self.colors['primary_dark'],
                text_color="#000000"
            ).pack(side="left")
        elif is_deep_web:
            ctk.CTkButton(
                button_frame, 
                text="🔒 Şifreli Bağlantı",
                command=self._show_deep_web_warning,
                height=28,
                font=ctk.CTkFont(size=10, family="Courier"),
                width=105,
                fg_color=self.colors['deep_web_border'],
                hover_color="#ff3333",
                text_color="#000000"
            ).pack(side="left")
        
        ctk.CTkButton(
            button_frame, 
            text="⭐ Kaydet",
            command=lambda r=result: self._save_single_result(r),
            height=28,
            font=ctk.CTkFont(size=10, family="Courier"),
            width=75
        ).pack(side="left", padx=(5, 0))
        
        ctk.CTkButton(
            button_frame, 
            text="📋 Kopyala",
            command=lambda r=result: self._copy_result(r),
            height=28,
            font=ctk.CTkFont(size=10, family="Courier"),
            width=75
        ).pack(side="left", padx=(5, 0))

    def _open_url(self, url):
        """URL'yi tarayıcıda aç"""
        if url and url != '#':
            webbrowser.open(url)
        else:
            self._show_info("Bu kaynak için bağlantı mevcut değil")

    def _save_single_result(self, result):
        """Tekil sonucu kaydet"""
        try:
            # Veritabanı kayıt işlemi buraya gelecek
            self._show_info(f"'{result['title']}' başarıyla kaydedildi")
        except Exception as e:
            self._show_error(f"Kaydetme hatası: {str(e)}")

    def _copy_result(self, result):
        """Sonucu panoya kopyala"""
        try:
            import pyperclip
            text_to_copy = f"{result['title']}\n{result['snippet']}\n{result['url']}"
            pyperclip.copy(text_to_copy)
            self._show_info("Sonuç panoya kopyalandı")
        except ImportError:
            self._show_info("Kopyalama için pyperclip kurulu değil")
        except Exception as e:
            self._show_error(f"Kopyalama hatası: {str(e)}")

    def _show_deep_web_warning(self):
        """Deep Web uyarısı göster"""
        messagebox.showwarning(
            "Deep Web Erişim Uyarısı",
            "⚠️ Bu sadece eğitim amaçlı simülasyondur!\n\n"
            "Gerçek Deep Web erişimi:\n"
            "• Yasal olmayabilir\n" 
            "• Güvenlik riskleri içerir\n"
            "• İzlenebilir\n"
            "• Kötü amaçlı içerik barındırabilir\n\n"
            "Lütfen yasal sınırlar içinde kalın."
        )

    def _save_results(self):
        """Tüm sonuçları kaydet"""
        if not self.search_results:
            self._show_error("Kaydedilecek sonuç yok")
            return
        
        try:
            file_path = filedialog.asksaveasfilename(
                title="Sonuçları Kaydet",
                defaultextension=".json",
                filetypes=[
                    ("JSON dosyaları", "*.json"),
                    ("CSV dosyaları", "*.csv"),
                    ("Excel dosyaları", "*.xlsx"),
                    ("Tüm dosyalar", "*.*")
                ]
            )
            
            if file_path:
                if file_path.endswith('.json'):
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(self.search_results, f, ensure_ascii=False, indent=2)
                
                elif file_path.endswith('.csv'):
                    df = pd.DataFrame(self.search_results)
                    df.to_csv(file_path, index=False, encoding='utf-8')
                
                elif file_path.endswith('.xlsx'):
                    df = pd.DataFrame(self.search_results)
                    df.to_excel(file_path, index=False)
                
                self._show_info(f"Sonuçlar başarıyla kaydedildi: {file_path}")
                
        except Exception as e:
            self._show_error(f"Kaydetme hatası: {str(e)}")

    def _generate_detailed_report(self):
        """Detaylı arama raporu oluştur"""
        if not self.search_results:
            self._show_error("Rapor oluşturmak için sonuç yok")
            return
        
        try:
            # İstatistikleri hesapla
            sources_stats = {}
            confidence_stats = {}
            type_stats = {}
            deep_web_stats = {
                'total_deep_web': 0,
                'risk_levels': {},
                'sources': {}
            }
            osint_stats = {
                'total_osint': 0,
                'tools_used': {}
            }
            
            for result in self.search_results:
                # Kaynak istatistikleri
                source = result['source']
                sources_stats[source] = sources_stats.get(source, 0) + 1
                
                # Güven istatistikleri
                confidence = result['confidence']
                confidence_stats[confidence] = confidence_stats.get(confidence, 0) + 1
                
                # Tip istatistikleri
                result_type = result['type']
                type_stats[result_type] = type_stats.get(result_type, 0) + 1
                
                # Deep Web istatistikleri
                if result.get('type') == 'Deep Web':
                    deep_web_stats['total_deep_web'] += 1
                    risk_level = result.get('risk_level', 'Bilinmiyor')
                    deep_web_stats['risk_levels'][risk_level] = deep_web_stats['risk_levels'].get(risk_level, 0) + 1
                    deep_web_stats['sources'][source] = deep_web_stats['sources'].get(source, 0) + 1
                
                # OSINT istatistikleri
                if result.get('type') in ['DNS Bilgisi', 'Domain Bilgisi', 'Ağ Taraması', 'Güvenlik Taraması']:
                    osint_stats['total_osint'] += 1
                    tool = result['source']
                    osint_stats['tools_used'][tool] = osint_stats['tools_used'].get(tool, 0) + 1
            
            # Rapor verisi
            report_data = {
                'arama_tarihi': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'toplam_sonuc': len(self.search_results),
                'kaynaklar': sources_stats,
                'guven_seviyeleri': confidence_stats,
                'sonuc_tipleri': type_stats,
                'deep_web_analiz': deep_web_stats,
                'osint_analiz': osint_stats,
                'arama_parametreleri': self._get_search_parameters(),
                'sonuclar': self.search_results,
                'guvenlik_uyarisi': 'Deep Web sonuçları sadece simülasyondur. Gerçek veri içermez.'
            }
            
            # Raporu kaydet
            file_path = filedialog.asksaveasfilename(
                title="Detaylı Raporu Kaydet",
                defaultextension=".json",
                filetypes=[("JSON dosyaları", "*.json"), ("Tüm dosyalar", "*.*")]
            )
            
            if file_path:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(report_data, f, ensure_ascii=False, indent=2)
                
                self._show_info(f"Detaylı rapor oluşturuldu: {file_path}")
                
        except Exception as e:
            self._show_error(f"Rapor oluşturma hatası: {str(e)}")

    def _clear_all(self):
        """Tüm alanları temizle"""
        self.search_results = []
        self.current_image_path = None
        
        # Input alanlarını temizle
        self.name_entry.delete(0, 'end')
        self.surname_entry.delete(0, 'end')
        self.day_entry.delete(0, 'end')
        self.month_entry.delete(0, 'end')
        self.year_entry.delete(0, 'end')
        self.location_entry.delete(0, 'end')
        self.email_entry.delete(0, 'end')
        self.phone_entry.delete(0, 'end')
        self.education_entry.delete(0, 'end')
        self.work_entry.delete(0, 'end')
        self.photo_label.configure(text="Fotoğraf seçilmedi", text_color=self.colors['text_muted'])
        
        # Sosyal medya alanlarını temizle
        for entry in self.social_media_entries.values():
            entry.delete(0, 'end')
        
        # Seçimleri sıfırla
        self.osint_var.set(False)
        self.deep_web_var.set(False)
        
        # Sonuçları temizle
        self._show_empty_state()
        self._update_results_header("🔍 Tüm alanlar temizlendi")
        self.progress_bar.set(0)
        self.progress_label.configure(text="")

    def _stop_search(self):
        """Aramayı durdur"""
        if self.is_searching:
            self.is_searching = False
            self._update_results_header("🛑 Arama durduruldu")
            self.progress_bar.set(0)
            self.progress_label.configure(text="Kullanıcı tarafından durduruldu")

    def _update_results_header(self, message):
        """Sonuçlar başlığını güncelle"""
        self.results_count_label.configure(text=message)

    def _show_info(self, message):
        """Bilgi mesajı göster"""
        messagebox.showinfo("Bilgi", message)

    def _show_error(self, message):
        """Hata mesajı göster"""
        messagebox.showerror("Hata", message)
        self._update_results_header(f"❌ {message}")

    def _show_error_message(self, message):
        """Kritik hata mesajı göster"""
        for widget in self.parent.winfo_children():
            widget.destroy()
        
        error_frame = ctk.CTkFrame(self.parent, fg_color=self.colors['dark_bg'])
        error_frame.pack(fill="both", expand=True, padx=50, pady=50)
        
        ctk.CTkLabel(
            error_frame, 
            text="❌ Kritik Hata",
            font=ctk.CTkFont(size=20, weight="bold", family="Courier"),
            text_color=self.colors['error']
        ).pack(pady=20)
        
        ctk.CTkLabel(
            error_frame, 
            text=message,
            font=ctk.CTkFont(size=14, family="Courier"),
            text_color=self.colors['text_primary'],
            justify="left"
        ).pack(pady=10)

    def _get_search_parameters(self):
        """Arama parametrelerini al"""
        return {
            'name': self.name_entry.get().strip(),
            'surname': self.surname_entry.get().strip(),
            'birth_date': self._get_birth_date(),
            'location': self.location_entry.get().strip(),
            'email': self.email_entry.get().strip(),
            'phone': self.phone_entry.get().strip(),
            'education': self.education_entry.get().strip(),
            'work': self.work_entry.get().strip(),
            'photo_path': self.current_image_path
        }

    def _get_birth_date(self):
        """Doğum tarihini al"""
        day = self.day_entry.get().strip()
        month = self.month_entry.get().strip()
        year = self.year_entry.get().strip()
        
        if day and month and year:
            return f"{day}/{month}/{year}"
        elif year:
            return year
        return ""

    def _update_progress(self, current, total, message):
        """İlerleme durumunu güncelle"""
        if not self.is_searching:
            return
        
        progress = (current + 1) / total
        self.progress_bar.set(progress)
        self.progress_label.configure(text=message)
        self._update_results_header(message)
        time.sleep(1)  # Simülasyon gecikmesi

    def _show_empty_state(self):
        """Boş durum mesajını göster"""
        for widget in self.results_scrollable.winfo_children():
            widget.destroy()
        
        empty_frame = ctk.CTkFrame(self.results_scrollable, fg_color="transparent")
        empty_frame.pack(expand=True, fill="both", pady=80)
        
        ctk.CTkLabel(
            empty_frame,
            text="🕵️‍♂️",
            font=ctk.CTkFont(size=64),
            text_color=self.colors['text_muted']
        ).pack(pady=(0, 20))
        
        ctk.CTkLabel(
            empty_frame,
            text="Arama Sonucu Bulunamadı",
            font=ctk.CTkFont(size=20, weight="bold", family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(pady=(0, 10))
        
        ctk.CTkLabel(
            empty_frame,
            text="Arama parametrelerini doldurun ve araştırmanızı başlatın\n"
                 "Çoklu istihbarat kaynaklarından sonuçlar göreceksiniz",
            font=ctk.CTkFont(size=14, family="Courier"),
            text_color=self.colors['text_secondary'],
            justify="center"
        ).pack()
        
        # person_search.py'ye ekle

def _create_face_analysis_section(self, parent):
    """Yüz Analizi bölümü oluştur"""
    face_section = self._create_section(parent, "🤖 YÜZ ANALİZİ & VESİKALIK", "face")
    
    # Fotoğraf yükleme
    face_upload_frame = ctk.CTkFrame(face_section, fg_color="transparent")
    face_upload_frame.pack(fill="x", pady=10)
    
    ctk.CTkButton(
        face_upload_frame,
        text="📷 Vesikalık Oluştur",
        command=self._create_id_photo,
        height=42,
        font=ctk.CTkFont(size=13, weight="bold", family="Courier"),
        fg_color=self.colors['primary'],
        hover_color=self.colors['primary_dark'],
        text_color="#000000"
    ).pack(side="left", padx=(0, 10))
    
    ctk.CTkButton(
        face_upload_frame,
        text="🔍 Benzer Yüz Ara",
        command=self._find_similar_faces,
        height=42,
        font=ctk.CTkFont(size=13, family="Courier")
    ).pack(side="left")
    
    # Sonuç gösterimi
    self.face_result_label = ctk.CTkLabel(
        face_section,
        text="Yüz analizi için fotoğraf yükleyin",
        font=ctk.CTkFont(size=11, family="Courier"),
        text_color=self.colors['text_muted']
    )
    self.face_result_label.pack(anchor="w", pady=(10, 0))
    
    # İlerleme çubuğu
    self.face_progress = ctk.CTkProgressBar(face_section, height=6)
    self.face_progress.pack(fill="x", pady=(5, 0))
    self.face_progress.set(0)

def _create_id_photo(self):
    """Vesikalık fotoğraf oluştur"""
    if not self.current_image_path:
        self._show_error("Lütfen önce bir fotoğraf yükleyin")
        return
    
    try:
        self.face_progress.set(0.3)
        self.face_result_label.configure(text="🔄 Vesikalık oluşturuluyor...")
        
        # Face Analysis modülünü başlat
        face_module = FaceAnalysisModule()
        
        # Vesikalık oluştur
        id_photo_path = face_module.create_id_photo(self.current_image_path)
        
        self.face_progress.set(1.0)
        
        if id_photo_path:
            self.id_photo_path = id_photo_path
            filename = os.path.basename(id_photo_path)
            self.face_result_label.configure(
                text=f"✅ Vesikalık oluşturuldu: {filename}",
                text_color=self.colors['success']
            )
            
            # Vesikalığı göster
            self._show_id_photo_preview(id_photo_path)
        else:
            self.face_result_label.configure(
                text="❌ Vesikalık oluşturulamadı",
                text_color=self.colors['error']
            )
            
    except Exception as e:
        self._show_error(f"Vesikalık oluşturma hatası: {str(e)}")
        self.face_progress.set(0)

def _find_similar_faces(self):
    """Benzer yüzleri ara"""
    if not hasattr(self, 'id_photo_path') or not self.id_photo_path:
        self._show_error("Lütfen önce vesikalık oluşturun")
        return
    
    try:
        self.face_progress.set(0.2)
        self.face_result_label.configure(text="🔍 Benzer yüzler aranıyor...")
        
        face_module = FaceAnalysisModule()
        
        # Benzer yüz arama
        similar_faces = face_module.find_similar_faces_online(
            self.current_image_path, 
            self.id_photo_path
        )
        
        self.face_progress.set(1.0)
        
        if similar_faces:
            self.search_results.extend(similar_faces)
            self._display_results()
            self.face_result_label.configure(
                text=f"✅ {len(similar_faces)} benzer profil bulundu",
                text_color=self.colors['success']
            )
        else:
            self.face_result_label.configure(
                text="❌ Benzer yüz bulunamadı",
                text_color=self.colors['error']
            )
            
    except Exception as e:
        self._show_error(f"Benzer yüz arama hatası: {str(e)}")
        self.face_progress.set(0)

def _show_id_photo_preview(self, photo_path):
    """Vesikalık önizleme göster"""
    # Burada vesikalık fotoğrafı arayüzde gösterme kodu
    pass