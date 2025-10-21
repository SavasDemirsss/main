# src/modules/settings.py
import customtkinter as ctk
import json
import os
from tkinter import messagebox
import threading
import psutil
import sys
from datetime import datetime

class SettingsModule:
    """
    Ayarlar ve Sistem Optimizasyon Modülü - Güncellenmiş
    """
    
    def __init__(self, parent, database):
        self.parent = parent
        self.db = database
        self.settings_file = "data/settings.json"
        self.settings = self._load_settings()
        
        # Hacker teması renkleri
        self.colors = {
            'primary': '#00ff00',
            'dark_bg': '#000000',
            'darker_bg': '#0a0a0a',
            'card_bg': '#111111',
            'text_primary': '#00ff00',
            'text_secondary': '#00cc00'
        }
        
        print("✅ SettingsModule başlatıldı")
    
    def _load_settings(self):
        """Ayarları yükle"""
        default_settings = {
            'theme': 'dark',
            'language': 'turkish',
            'auto_update': True,
            'notifications': True,
            'performance_mode': False,
            'data_retention_days': 30,
            'max_threads': 4,
            'cache_size_mb': 500,
            'backup_interval': 7,
            'ui_animations': True,
            'max_search_depth': 3,
            'enable_scraping': True
        }
        
        try:
            os.makedirs('data', exist_ok=True)
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    loaded_settings = json.load(f)
                    # Eski ve yeni ayarları birleştir
                    return {**default_settings, **loaded_settings}
        except Exception as e:
            print(f"❌ Ayarlar yüklenemedi: {e}")
        
        return default_settings
    
    def _save_settings(self):
        """Ayarları kaydet"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"❌ Ayarlar kaydedilemedi: {e}")
            return False
    
    def show(self):
        """Modül arayüzünü göster"""
        try:
            self._clear_parent()
            self._create_interface()
            print("✅ Ayarlar modülü arayüzü oluşturuldu")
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
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Başlık
        header = ctk.CTkFrame(main_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            header,
            text="⚙️ SİSTEM AYARLARI",
            font=ctk.CTkFont(size=28, weight="bold", family="Courier"),
            text_color=self.colors['primary']
        ).pack()
        
        ctk.CTkLabel(
            header,
            text="Uygulama Ayarları ve Performans Optimizasyonu",
            font=ctk.CTkFont(size=14, family="Courier"),
            text_color=self.colors['text_secondary']
        ).pack(pady=(5, 0))
        
        # İçerik alanı - Scrollable
        content_scrollable = ctk.CTkScrollableFrame(
            main_frame, 
            fg_color="transparent",
            scrollbar_button_color=self.colors['primary']
        )
        content_scrollable.pack(fill="both", expand=True)
        
        # Sol panel - Ayarlar
        left_panel = ctk.CTkFrame(content_scrollable, fg_color=self.colors['card_bg'], width=400)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Sağ panel - Sistem Bilgisi
        right_panel = ctk.CTkFrame(content_scrollable, fg_color=self.colors['card_bg'])
        right_panel.pack(side="right", fill="both", expand=True)
        
        self._create_settings_panel(left_panel)
        self._create_system_info_panel(right_panel)
    
    def _create_settings_panel(self, parent):
        """Ayarlar paneli oluştur"""
        settings_frame = ctk.CTkFrame(parent, fg_color="transparent")
        settings_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # OSINT Ayarları
        self._create_section(settings_frame, "🔍 OSINT AYARLARI", "osint")
        
        # Arama derinliği
        ctk.CTkLabel(
            settings_frame,
            text="Maksimum Arama Derinliği:",
            font=ctk.CTkFont(size=12, weight="bold", family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(anchor="w", pady=(10, 5))
        
        self.depth_var = ctk.StringVar(value=str(self.settings['max_search_depth']))
        depth_combo = ctk.CTkComboBox(
            settings_frame,
            values=["1", "2", "3", "4", "5"],
            variable=self.depth_var,
            width=100,
            font=ctk.CTkFont(family="Courier")
        )
        depth_combo.pack(anchor="w", pady=5)
        
        # Web Scraping
        self.scraping_var = ctk.BooleanVar(value=self.settings['enable_scraping'])
        scraping_cb = ctk.CTkCheckBox(
            settings_frame,
            text="Web Scraping Etkin",
            variable=self.scraping_var,
            font=ctk.CTkFont(size=12, family="Courier"),
            text_color=self.colors['text_primary']
        )
        scraping_cb.pack(anchor="w", pady=10)
        
        # Arayüz Ayarları
        self._create_section(settings_frame, "🎨 ARAYÜZ AYARLARI", "interface")
        
        # Tema seçimi
        ctk.CTkLabel(
            settings_frame,
            text="Tema:",
            font=ctk.CTkFont(size=12, weight="bold", family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(anchor="w", pady=(10, 5))
        
        self.theme_var = ctk.StringVar(value=self.settings['theme'])
        theme_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        theme_frame.pack(fill="x", pady=5)
        
        ctk.CTkRadioButton(
            theme_frame,
            text="🌙 Koyu Tema",
            variable=self.theme_var,
            value="dark",
            font=ctk.CTkFont(size=11, family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkRadioButton(
            theme_frame,
            text="☀️ Açık Tema",
            variable=self.theme_var,
            value="light",
            font=ctk.CTkFont(size=11, family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(side="left")
        
        # Dil seçimi
        ctk.CTkLabel(
            settings_frame,
            text="Dil:",
            font=ctk.CTkFont(size=12, weight="bold", family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(anchor="w", pady=(15, 5))
        
        self.language_var = ctk.StringVar(value=self.settings['language'])
        language_combo = ctk.CTkComboBox(
            settings_frame,
            values=["turkish", "english"],
            variable=self.language_var,
            width=150,
            font=ctk.CTkFont(family="Courier")
        )
        language_combo.pack(anchor="w", pady=5)
        
        # Performans Ayarları
        self._create_section(settings_frame, "⚡ PERFORMANS AYARLARI", "performance")
        
        # Performans modu
        self.performance_var = ctk.BooleanVar(value=self.settings['performance_mode'])
        ctk.CTkCheckBox(
            settings_frame,
            text="Yüksek Performans Modu",
            variable=self.performance_var,
            font=ctk.CTkFont(size=12, family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(anchor="w", pady=5)
        
        # Maksimum thread sayısı
        ctk.CTkLabel(
            settings_frame,
            text="Maksimum İş Parçacığı:",
            font=ctk.CTkFont(size=12, weight="bold", family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(anchor="w", pady=(15, 5))
        
        self.threads_var = ctk.IntVar(value=self.settings['max_threads'])
        threads_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        threads_frame.pack(fill="x", pady=5)
        
        threads_label = ctk.CTkLabel(
            threads_frame,
            text=str(self.threads_var.get()),
            font=ctk.CTkFont(size=11, weight="bold", family="Courier"),
            width=30,
            text_color=self.colors['primary']
        )
        threads_label.pack(side="left")
        
        threads_slider = ctk.CTkSlider(
            threads_frame,
            from_=1,
            to=8,
            number_of_steps=7,
            variable=self.threads_var,
            command=lambda v: threads_label.configure(text=str(int(v))),
            width=150
        )
        threads_slider.pack(side="left", padx=10)
        
        # Veri Yönetimi
        self._create_section(settings_frame, "💾 VERİ YÖNETİMİ", "data")
        
        # Otomatik güncelleme
        self.update_var = ctk.BooleanVar(value=self.settings['auto_update'])
        ctk.CTkCheckBox(
            settings_frame,
            text="Otomatik Güncellemeler",
            variable=self.update_var,
            font=ctk.CTkFont(size=12, family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(anchor="w", pady=5)
        
        # Bildirimler
        self.notifications_var = ctk.BooleanVar(value=self.settings['notifications'])
        ctk.CTkCheckBox(
            settings_frame,
            text="Sistem Bildirimleri",
            variable=self.notifications_var,
            font=ctk.CTkFont(size=12, family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(anchor="w", pady=5)
        
        # Veri saklama süresi
        ctk.CTkLabel(
            settings_frame,
            text="Veri Saklama Süresi (gün):",
            font=ctk.CTkFont(size=12, weight="bold", family="Courier"),
            text_color=self.colors['text_primary']
        ).pack(anchor="w", pady=(15, 5))
        
        self.retention_var = ctk.StringVar(value=str(self.settings['data_retention_days']))
        retention_combo = ctk.CTkComboBox(
            settings_frame,
            values=["7", "30", "90", "365"],
            variable=self.retention_var,
            width=100,
            font=ctk.CTkFont(family="Courier")
        )
        retention_combo.pack(anchor="w", pady=5)
        
        # İşlem Butonları
        self._create_section(settings_frame, "🔧 İŞLEMLER", "actions")
        
        button_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=10)
        
        ctk.CTkButton(
            button_frame,
            text="💾 Ayarları Kaydet",
            command=self._save_settings_changes,
            height=40,
            fg_color=self.colors['primary'],
            font=ctk.CTkFont(weight="bold", family="Courier"),
            text_color="#000000"
        ).pack(fill="x", pady=5)
        
        ctk.CTkButton(
            button_frame,
            text="🔄 Varsayılana Sıfırla",
            command=self._reset_to_default,
            height=35,
            font=ctk.CTkFont(family="Courier")
        ).pack(fill="x", pady=5)
        
        ctk.CTkButton(
            button_frame,
            text="🧹 Önbelleği Temizle",
            command=self._clear_cache,
            height=35,
            font=ctk.CTkFont(family="Courier")
        ).pack(fill="x", pady=5)
    
    def _create_system_info_panel(self, parent):
        """Sistem bilgisi paneli oluştur"""
        info_frame = ctk.CTkFrame(parent, fg_color="transparent")
        info_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Sistem bilgisi başlığı
        ctk.CTkLabel(
            info_frame,
            text="🖥️ SİSTEM BİLGİSİ",
            font=ctk.CTkFont(size=18, weight="bold", family="Courier"),
            text_color=self.colors['primary']
        ).pack(anchor="w", pady=(0, 15))
        
        # Gerçek zamanlı sistem bilgisi
        self.system_info_text = ctk.CTkTextbox(
            info_frame,
            font=ctk.CTkFont(family="Courier", size=11),
            wrap="word",
            height=300,
            fg_color=self.colors['darker_bg'],
            text_color=self.colors['text_primary']
        )
        self.system_info_text.pack(fill="both", expand=True)
        
        # Sistem bilgisini güncelle
        self._update_system_info()
        
        # Optimizasyon butonları
        optimization_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        optimization_frame.pack(fill="x", pady=(15, 0))
        
        ctk.CTkButton(
            optimization_frame,
            text="🚀 Performans Testi",
            command=self._run_performance_test,
            height=35,
            fg_color=self.colors['primary'],
            font=ctk.CTkFont(family="Courier"),
            text_color="#000000"
        ).pack(side="left", padx=(0, 10), fill="x", expand=True)
        
        ctk.CTkButton(
            optimization_frame,
            text="🔍 Sistem Taraması",
            command=self._system_scan,
            height=35,
            font=ctk.CTkFont(family="Courier")
        ).pack(side="left", fill="x", expand=True)
    
    def _create_section(self, parent, title, section_type):
        """Bölüm oluştur"""
        section = ctk.CTkFrame(parent, fg_color="transparent")
        section.pack(fill="x", pady=15)
        
        # Bölüm başlığı
        header = ctk.CTkFrame(section, fg_color="transparent")
        header.pack(fill="x", pady=(0, 10))
        
        title_color = self.colors['text_primary']
        if section_type == "performance":
            title_color = '#00ff00'
        elif section_type == "data":
            title_color = '#00ccff'
        elif section_type == "actions":
            title_color = '#ffaa00'
        elif section_type == "osint":
            title_color = '#ff00ff'
        
        ctk.CTkLabel(
            header, 
            text=title,
            font=ctk.CTkFont(size=14, weight="bold", family="Courier"),
            text_color=title_color
        ).pack(anchor="w")
        
        # İnce ayırıcı
        divider = ctk.CTkFrame(
            header, 
            height=1, 
            fg_color=title_color
        )
        divider.pack(fill="x", pady=(8, 0))
        
        return section
    
    def _update_system_info(self):
        """Sistem bilgisini güncelle"""
        try:
            # Sistem bilgilerini topla
            info_text = "=== SİSTEM DURUMU ===\n\n"
            
            # CPU bilgisi
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            info_text += f"💻 İŞLEMCİ:\n"
            info_text += f"  Kullanım: {cpu_percent}%\n"
            info_text += f"  Çekirdek: {cpu_count}\n\n"
            
            # Bellek bilgisi
            memory = psutil.virtual_memory()
            info_text += f"🧠 BELLEK:\n"
            info_text += f"  Kullanım: {memory.percent}%\n"
            info_text += f"  Toplam: {memory.total // (1024**3)} GB\n"
            info_text += f"  Boş: {memory.available // (1024**3)} GB\n\n"
            
            # Disk bilgisi
            disk = psutil.disk_usage('/')
            info_text += f"💾 DEPOLAMA:\n"
            info_text += f"  Kullanım: {disk.percent}%\n"
            info_text += f"  Toplam: {disk.total // (1024**3)} GB\n"
            info_text += f"  Boş: {disk.free // (1024**3)} GB\n\n"
            
            # Sistem bilgisi
            info_text += f"🖥️ SİSTEM:\n"
            info_text += f"  Platform: {os.name}\n"
            info_text += f"  Python: {sys.version.split()[0]}\n"
            info_text += f"  Zaman: {datetime.now().strftime('%H:%M:%S')}\n"
            
            # UI thread'inde güncelle
            def update_ui():
                self.system_info_text.configure(state="normal")
                self.system_info_text.delete("1.0", "end")
                self.system_info_text.insert("1.0", info_text)
                self.system_info_text.configure(state="disabled")
            
            self.parent.after(0, update_ui)
            
            # 5 saniye sonra tekrar güncelle
            self.parent.after(5000, self._update_system_info)
            
        except Exception as e:
            error_text = f"Sistem bilgisi alınamadı:\n{str(e)}"
            
            def update_error():
                self.system_info_text.configure(state="normal")
                self.system_info_text.delete("1.0", "end")
                self.system_info_text.insert("1.0", error_text)
                self.system_info_text.configure(state="disabled")
            
            self.parent.after(0, update_error)
    
    def _save_settings_changes(self):
        """Ayarları kaydet"""
        try:
            # Ayarları güncelle
            self.settings.update({
                'theme': self.theme_var.get(),
                'language': self.language_var.get(),
                'auto_update': self.update_var.get(),
                'notifications': self.notifications_var.get(),
                'performance_mode': self.performance_var.get(),
                'data_retention_days': int(self.retention_var.get()),
                'max_threads': self.threads_var.get(),
                'max_search_depth': int(self.depth_var.get()),
                'enable_scraping': self.scraping_var.get()
            })
            
            # Dosyaya kaydet
            if self._save_settings():
                messagebox.showinfo("Başarılı", "✅ Ayarlar başarıyla kaydedildi!")
                print("✅ Ayarlar kaydedildi")
            else:
                messagebox.showerror("Hata", "❌ Ayarlar kaydedilemedi!")
                
        except Exception as e:
            self._show_error(f"Ayarlar kaydedilirken hata: {str(e)}")
    
    def _reset_to_default(self):
        """Varsayılan ayarlara sıfırla"""
        if messagebox.askyesno("Onay", "Tüm ayarlar varsayılan değerlere sıfırlanacak. Emin misiniz?"):
            try:
                # Varsayılan ayarlar
                default_settings = {
                    'theme': 'dark',
                    'language': 'turkish',
                    'auto_update': True,
                    'notifications': True,
                    'performance_mode': False,
                    'data_retention_days': 30,
                    'max_threads': 4,
                    'max_search_depth': 3,
                    'enable_scraping': True
                }
                
                self.settings = default_settings
                self._save_settings()
                
                # UI'yı güncelle
                self.theme_var.set('dark')
                self.language_var.set('turkish')
                self.update_var.set(True)
                self.notifications_var.set(True)
                self.performance_var.set(False)
                self.retention_var.set('30')
                self.threads_var.set(4)
                self.depth_var.set('3')
                self.scraping_var.set(True)
                
                messagebox.showinfo("Başarılı", "✅ Ayarlar varsayılana sıfırlandı!")
                print("✅ Ayarlar sıfırlandı")
                
            except Exception as e:
                self._show_error(f"Sıfırlama hatası: {str(e)}")
    
    def _clear_cache(self):
        """Önbelleği temizle"""
        try:
            # Önbellek temizleme işlemi
            import shutil
            import glob
            
            cache_dirs = [
                'temp',
                '__pycache__',
                '*.pyc',
                '*.log'
            ]
            
            cleaned_files = 0
            
            for pattern in cache_dirs:
                for file_path in glob.glob(pattern, recursive=True):
                    try:
                        if os.path.isfile(file_path):
                            os.remove(file_path)
                            cleaned_files += 1
                        elif os.path.isdir(file_path):
                            shutil.rmtree(file_path)
                            cleaned_files += 1
                    except:
                        continue
            
            messagebox.showinfo("Başarılı", f"✅ Önbellek temizlendi!\nSilinen dosya: {cleaned_files}")
            print("✅ Önbellek temizlendi")
            
        except Exception as e:
            self._show_error(f"Önbellek temizleme hatası: {str(e)}")
    
    def _run_performance_test(self):
        """Performans testi çalıştır"""
        def run_test():
            try:
                results = []
                
                # CPU testi
                import time
                start_time = time.time()
                for i in range(10**7):
                    _ = i * i
                cpu_time = time.time() - start_time
                results.append(f"CPU Test: {cpu_time:.2f}s")
                
                # Bellek testi
                start_time = time.time()
                test_list = [i for i in range(10**6)]
                _ = [x * 2 for x in test_list]
                memory_time = time.time() - start_time
                results.append(f"Bellek Test: {memory_time:.2f}s")
                
                # Sonuçları göster
                result_text = "=== PERFORMANS TEST SONUÇLARI ===\n\n"
                for result in results:
                    result_text += f"✅ {result}\n"
                
                result_text += f"\n📊 Genel Skor: {int(100/(cpu_time + memory_time))}"
                
                def show_results():
                    messagebox.showinfo("Performans Testi", result_text)
                
                self.parent.after(0, show_results)
                print("✅ Performans testi tamamlandı")
                
            except Exception as e:
                def show_error():
                    self._show_error(f"Performans testi hatası: {str(e)}")
                self.parent.after(0, show_error)
        
        # Testi thread'de çalıştır
        threading.Thread(target=run_test, daemon=True).start()
        messagebox.showinfo("Bilgi", "⚡ Performans testi başlatıldı...")
    
    def _system_scan(self):
        """Sistem taraması"""
        try:
            hardware_info = "=== SİSTEM TARAMASI ===\n\n"
            
            # CPU bilgisi
            hardware_info += "💻 İŞLEMCİ:\n"
            hardware_info += f"  Çekirdek: {psutil.cpu_count()}\n"
            hardware_info += f"  Kullanım: {psutil.cpu_percent()}%\n\n"
            
            # Bellek bilgisi
            memory = psutil.virtual_memory()
            hardware_info += "🧠 BELLEK:\n"
            hardware_info += f"  Toplam: {memory.total // (1024**3)} GB\n"
            hardware_info += f"  Kullanılan: {memory.used // (1024**3)} GB\n\n"
            
            # Disk bilgisi
            disk = psutil.disk_usage('/')
            hardware_info += "💾 DEPOLAMA:\n"
            hardware_info += f"  Toplam: {disk.total // (1024**3)} GB\n"
            hardware_info += f"  Boş: {disk.free // (1024**3)} GB\n"
            
            self.system_info_text.configure(state="normal")
            self.system_info_text.delete("1.0", "end")
            self.system_info_text.insert("1.0", hardware_info)
            self.system_info_text.configure(state="disabled")
            
            messagebox.showinfo("Başarılı", "✅ Sistem taraması tamamlandı!")
            print("✅ Sistem taraması tamamlandı")
            
        except Exception as e:
            self._show_error(f"Sistem tarama hatası: {str(e)}")
    
    def _show_error(self, message):
        """Hata mesajı göster"""
        messagebox.showerror("Hata", message)
    
    def get_setting(self, key, default=None):
        """Belirli bir ayarı getir"""
        return self.settings.get(key, default)