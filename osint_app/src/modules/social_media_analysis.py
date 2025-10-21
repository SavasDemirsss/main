# src/modules/social_media_analysis.py
import customtkinter as ctk
import requests
import json
import time
import threading
from tkinter import filedialog, messagebox
import pandas as pd
import os
from datetime import datetime, timedelta
import webbrowser
import re
from PIL import Image, ImageTk
import tempfile
import shutil
import random
from bs4 import BeautifulSoup
import urllib.parse

class SocialMediaAnalysisModule:
    """
    Sosyal Medya Analiz Modülü - Web Scraping Temelli
    """
    
    def __init__(self, parent, database):
        self.parent = parent
        self.db = database
        self.analysis_results = {}
        self.current_analysis_thread = None
        self.is_analyzing = False
        
        # Profesyonel renkler
        self.colors = {
            'primary': '#3b82f6',
            'success': '#10b981',
            'warning': '#f59e0b',
            'error': '#ef4444',
            'dark_bg': '#0f172a',
            'card_bg': '#1e293b',
            'text_primary': '#f8fafc',
        }
        
        # Sosyal medya platformları
        self.social_platforms = {
            'instagram': {'name': 'Instagram', 'color': '#E1306C', 'icon': '📷'},
            'twitter': {'name': 'Twitter', 'color': '#1DA1F2', 'icon': '🐦'},
            'youtube': {'name': 'YouTube', 'color': '#FF0000', 'icon': '📺'},
            'tiktok': {'name': 'TikTok', 'color': '#000000', 'icon': '🎵'},
            'linkedin': {'name': 'LinkedIn', 'color': '#0A66C2', 'icon': '💼'},
        }
        
        print("✅ SocialMediaAnalysisModule başlatıldı")
    
    def show(self):
        """Modül arayüzünü göster"""
        try:
            self._clear_parent()
            self._create_interface()
            print("✅ Sosyal medya analiz arayüzü oluşturuldu")
        except Exception as e:
            print(f"❌ Arayüz oluşturma hatası: {e}")
            self._show_error(str(e))
    
    def _clear_parent(self):
        """Ana içeriği temizle"""
        for widget in self.parent.winfo_children():
            widget.destroy()
    
    def _create_interface(self):
        """Arayüz oluştur"""
        # Ana container
        main_frame = ctk.CTkFrame(self.parent, fg_color=self.colors['dark_bg'])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Başlık
        header = ctk.CTkFrame(main_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            header,
            text="📱 SOSYAL MEDYA ANALİZ",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=self.colors['text_primary']
        ).pack()
        
        ctk.CTkLabel(
            header,
            text="Çoklu Platform Sosyal Medya İstihbaratı",
            font=ctk.CTkFont(size=16),
            text_color="lightblue"
        ).pack(pady=(5, 0))
        
        # İçerik alanı
        content_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        content_frame.pack(fill="both", expand=True)
        
        # Sol panel - Kontroller
        left_panel = ctk.CTkFrame(content_frame, fg_color=self.colors['card_bg'], width=400)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Sağ panel - Sonuçlar
        right_panel = ctk.CTkFrame(content_frame, fg_color=self.colors['card_bg'])
        right_panel.pack(side="right", fill="both", expand=True)
        
        self._create_controls(left_panel)
        self._create_results(right_panel)
    
    def _create_controls(self, parent):
        """Kontrol paneli"""
        controls_frame = ctk.CTkFrame(parent, fg_color="transparent")
        controls_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Kullanıcı adı girişi
        ctk.CTkLabel(controls_frame, text="Kullanıcı Adı:", 
                    font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(0, 5))
        self.username_entry = ctk.CTkEntry(controls_frame, placeholder_text="örn: johndoe")
        self.username_entry.pack(fill="x", pady=(0, 15))
        
        # Platform seçimi
        ctk.CTkLabel(controls_frame, text="Platformlar:", 
                    font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(0, 5))
        
        self.platform_vars = {}
        for platform_id, platform_data in self.social_platforms.items():
            var = ctk.BooleanVar(value=True)
            self.platform_vars[platform_id] = var
            
            cb = ctk.CTkCheckBox(
                controls_frame,
                text=f"{platform_data['icon']} {platform_data['name']}",
                variable=var,
                text_color=platform_data['color']
            )
            cb.pack(anchor="w", pady=2)
        
        # Analiz butonları
        button_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=20)
        
        ctk.CTkButton(
            button_frame,
            text="🚀 Analiz Başlat",
            command=self._start_analysis,
            height=45,
            fg_color=self.colors['success'],
            font=ctk.CTkFont(weight="bold")
        ).pack(fill="x", pady=5)
        
        ctk.CTkButton(
            button_frame,
            text="🛑 Durdur",
            command=self._stop_analysis,
            height=35,
            fg_color=self.colors['error']
        ).pack(fill="x", pady=5)
    
    def _create_results(self, parent):
        """Sonuçlar paneli"""
        results_frame = ctk.CTkFrame(parent, fg_color="transparent")
        results_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Sonuçlar başlığı
        self.results_header = ctk.CTkLabel(
            results_frame,
            text="Analiz sonuçları burada görünecek",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.results_header.pack(anchor="w", pady=(0, 10))
        
        # İlerleme çubuğu
        self.progress_bar = ctk.CTkProgressBar(results_frame)
        self.progress_bar.pack(fill="x", pady=(0, 10))
        self.progress_bar.set(0)
        
        self.progress_label = ctk.CTkLabel(
            results_frame,
            text="Hazır",
            font=ctk.CTkFont(size=12)
        )
        self.progress_label.pack(anchor="w", pady=(0, 20))
        
        # Sonuçlar alanı
        self.results_text = ctk.CTkTextbox(
            results_frame,
            height=400,
            font=ctk.CTkFont(family="Consolas", size=12)
        )
        self.results_text.pack(fill="both", expand=True)
    
    def _start_analysis(self):
        """Analiz başlat"""
        username = self.username_entry.get().strip()
        if not username:
            self._show_error("Lütfen kullanıcı adı girin")
            return
        
        active_platforms = [pid for pid, var in self.platform_vars.items() if var.get()]
        if not active_platforms:
            self._show_error("Lütfen en az bir platform seçin")
            return
        
        self.is_analyzing = True
        self.progress_bar.set(0)
        self.results_text.delete("1.0", "end")
        
        self.current_analysis_thread = threading.Thread(
            target=self._perform_analysis,
            args=(username, active_platforms)
        )
        self.current_analysis_thread.daemon = True
        self.current_analysis_thread.start()
    
    def _stop_analysis(self):
        """Analizi durdur"""
        self.is_analyzing = False
        self.progress_label.configure(text="Kullanıcı tarafından durduruldu")
    
    def _perform_analysis(self, username, platforms):
        """Analiz gerçekleştir"""
        try:
            total = len(platforms)
            results = []
            
            for i, platform_id in enumerate(platforms):
                if not self.is_analyzing:
                    break
                
                platform_data = self.social_platforms[platform_id]
                progress = (i + 1) / total
                
                self.progress_bar.set(progress)
                self.progress_label.configure(text=f"{platform_data['name']} analiz ediliyor...")
                
                # Platform analizi
                result = self._analyze_platform(platform_id, username)
                results.append(result)
                
                # Sonuçları göster
                self._display_result(result)
                
                time.sleep(1)  # Simülasyon
            
            if self.is_analyzing:
                self.progress_bar.set(1.0)
                self.progress_label.configure(text="✅ Analiz tamamlandı")
                self.results_header.configure(text=f"✅ {len(results)} platform analiz edildi")
            
            self.is_analyzing = False
            
        except Exception as e:
            self._show_error(f"Analiz hatası: {str(e)}")
            self.is_analyzing = False
    
    def _analyze_platform(self, platform_id, username):
        """Platform analizi"""
        platform_data = self.social_platforms[platform_id]
        
        try:
            if platform_id == 'instagram':
                return self._analyze_instagram(username)
            elif platform_id == 'twitter':
                return self._analyze_twitter(username)
            elif platform_id == 'youtube':
                return self._analyze_youtube(username)
            elif platform_id == 'tiktok':
                return self._analyze_tiktok(username)
            elif platform_id == 'linkedin':
                return self._analyze_linkedin(username)
        except Exception as e:
            return {
                'platform': platform_data['name'],
                'username': username,
                'error': str(e),
                'exists': False
            }
    
    def _analyze_instagram(self, username):
        """Instagram analizi - Web scraping"""
        try:
            # Basit bir kontrol
            url = f"https://www.instagram.com/{username}/"
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return {
                    'platform': 'Instagram',
                    'username': username,
                    'exists': True,
                    'profile_url': url,
                    'method': 'web_scraping',
                    'note': 'Profil mevcut (detaylı analiz için API gerekli)'
                }
            else:
                return {
                    'platform': 'Instagram',
                    'username': username,
                    'exists': False,
                    'error': 'Profil bulunamadı'
                }
                
        except Exception as e:
            return {
                'platform': 'Instagram',
                'username': username,
                'exists': False,
                'error': f'Bağlantı hatası: {str(e)}'
            }
    
    def _analyze_twitter(self, username):
        """Twitter analizi"""
        try:
            url = f"https://twitter.com/{username}"
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return {
                    'platform': 'Twitter',
                    'username': username,
                    'exists': True,
                    'profile_url': url,
                    'method': 'web_scraping'
                }
            else:
                return {
                    'platform': 'Twitter',
                    'username': username,
                    'exists': False,
                    'error': 'Profil bulunamadı'
                }
                
        except Exception as e:
            return {
                'platform': 'Twitter',
                'username': username,
                'exists': False,
                'error': f'Bağlantı hatası: {str(e)}'
            }
    
    def _analyze_youtube(self, username):
        """YouTube analizi"""
        try:
            url = f"https://www.youtube.com/@{username}"
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return {
                    'platform': 'YouTube',
                    'username': username,
                    'exists': True,
                    'profile_url': url,
                    'method': 'web_scraping'
                }
            else:
                return {
                    'platform': 'YouTube',
                    'username': username,
                    'exists': False,
                    'error': 'Kanal bulunamadı'
                }
                
        except Exception as e:
            return {
                'platform': 'YouTube',
                'username': username,
                'exists': False,
                'error': f'Bağlantı hatası: {str(e)}'
            }
    
    def _analyze_tiktok(self, username):
        """TikTok analizi"""
        try:
            url = f"https://www.tiktok.com/@{username}"
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return {
                    'platform': 'TikTok',
                    'username': username,
                    'exists': True,
                    'profile_url': url,
                    'method': 'web_scraping'
                }
            else:
                return {
                    'platform': 'TikTok',
                    'username': username,
                    'exists': False,
                    'error': 'Profil bulunamadı'
                }
                
        except Exception as e:
            return {
                'platform': 'TikTok',
                'username': username,
                'exists': False,
                'error': f'Bağlantı hatası: {str(e)}'
            }
    
    def _analyze_linkedin(self, username):
        """LinkedIn analizi"""
        try:
            url = f"https://www.linkedin.com/in/{username}"
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return {
                    'platform': 'LinkedIn',
                    'username': username,
                    'exists': True,
                    'profile_url': url,
                    'method': 'web_scraping'
                }
            else:
                return {
                    'platform': 'LinkedIn',
                    'username': username,
                    'exists': False,
                    'error': 'Profil bulunamadı'
                }
                
        except Exception as e:
            return {
                'platform': 'LinkedIn',
                'username': username,
                'exists': False,
                'error': f'Bağlantı hatası: {str(e)}'
            }
    
    def _display_result(self, result):
        """Sonucu göster"""
        text = f"\n=== {result['platform']} ===\n"
        text += f"Kullanıcı: {result['username']}\n"
        text += f"Durum: {'✅ Mevcut' if result.get('exists') else '❌ Bulunamadı'}\n"
        
        if result.get('error'):
            text += f"Hata: {result['error']}\n"
        
        if result.get('profile_url'):
            text += f"URL: {result['profile_url']}\n"
        
        if result.get('method'):
            text += f"Yöntem: {result['method']}\n"
        
        text += "-" * 40
        
        # UI thread'inde güncelle
        def update_text():
            self.results_text.insert("end", text + "\n")
            self.results_text.see("end")
        
        self.parent.after(0, update_text)
    
    def _show_error(self, message):
        """Hata mesajı göster"""
        def show():
            messagebox.showerror("Hata", message)
        self.parent.after(0, show)