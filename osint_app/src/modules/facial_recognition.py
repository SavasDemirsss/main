# src/modules/facial_recognition.py
import customtkinter as ctk
import cv2
import numpy as np
from PIL import Image, ImageTk
import os
import shutil
from tkinter import filedialog, messagebox
import tempfile
import time
import sys

class FacialRecognitionModule:
    """
    Profesyonel Yüz ve Nesne Tanıma Modülü
    Gelişmiş OpenCV algoritmaları ile çoklu tespit
    """
    
    def __init__(self, parent, database):
        self.parent = parent
        self.db = database
        self.current_image_path = None
        self.processed_image = None
        
        # Cascade classifier'ları yükle
        self.cascades = {}
        self._initialize_cascades()
        
        print("✅ FacialRecognitionModule başlatıldı")
    
    def _initialize_cascades(self):
        """Tüm gerekli cascade classifier'ları yükler"""
        try:
            cascade_files = {
                'face': 'haarcascade_frontalface_default.xml',
                'face_alt': 'haarcascade_frontalface_alt.xml',
                'face_alt2': 'haarcascade_frontalface_alt2.xml',
                'profile_face': 'haarcascade_profileface.xml',
                'eye': 'haarcascade_eye.xml',
                'eye_glasses': 'haarcascade_eye_tree_eyeglasses.xml',
                'smile': 'haarcascade_smile.xml',
                'upper_body': 'haarcascade_upperbody.xml',
                'full_body': 'haarcascade_fullbody.xml',
            }
            
            for key, filename in cascade_files.items():
                cascade_path = cv2.data.haarcascades + filename
                if os.path.exists(cascade_path):
                    self.cascades[key] = cv2.CascadeClassifier(cascade_path)
                    print(f"✅ {key} cascade yüklendi")
                else:
                    print(f"⚠️  {key} cascade bulunamadı: {cascade_path}")
                    
        except Exception as e:
            print(f"❌ Cascade yükleme hatası: {e}")
    
    def show(self):
        """Modül arayüzünü göster"""
        try:
            self._clear_parent()
            self._create_interface()
            print("✅ Yüz tanıma arayüzü oluşturuldu")
        except Exception as e:
            print(f"❌ Arayüz oluşturma hatası: {e}")
            self._show_error_message(str(e))
    
    def _clear_parent(self):
        """Ana içeriği temizle"""
        for widget in self.parent.winfo_children():
            widget.destroy()
    
    def _create_interface(self):
        """Ana arayüzü oluştur"""
        # Ana container
        main_container = ctk.CTkFrame(self.parent)
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ctk.CTkFrame(main_container, height=80)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        title = ctk.CTkLabel(header_frame, 
                           text="🎭 Gelişmiş Yüz ve Nesne Tanıma",
                           font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(pady=20)
        
        # Content area
        content_frame = ctk.CTkFrame(main_container)
        content_frame.pack(fill="both", expand=True)
        
        # Left panel - Controls
        left_panel = ctk.CTkFrame(content_frame, width=300)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Right panel - Display
        right_panel = ctk.CTkFrame(content_frame)
        right_panel.pack(side="right", fill="both", expand=True)
        
        # Kontrolleri oluştur
        self._create_controls(left_panel)
        
        # Görsel ve sonuç alanını oluştur
        self._create_display_area(right_panel)
    
    def _create_controls(self, parent):
        """Kontrol panelini oluştur"""
        # File section
        file_frame = ctk.CTkFrame(parent)
        file_frame.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(file_frame, text="📁 Dosya İşlemleri",
                   font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(0, 10))
        
        ctk.CTkButton(file_frame, text="📸 Fotoğraf Yükle",
                     command=self._load_image,
                     height=40,
                     font=ctk.CTkFont(size=14)).pack(fill="x", pady=5)
        
        # Detection section
        detect_frame = ctk.CTkFrame(parent)
        detect_frame.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(detect_frame, text="🔍 Tespit Seçenekleri",
                   font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(0, 10))
        
        ctk.CTkButton(detect_frame, text="🎯 Tümünü Tespit Et",
                     command=self._detect_all,
                     height=45,
                     font=ctk.CTkFont(size=14),
                     fg_color="#2e8b57", hover_color="#1f5e3d").pack(fill="x", pady=5)
        
        ctk.CTkButton(detect_frame, text="👤 Sadece Yüzler",
                     command=self._detect_faces_only,
                     height=35,
                     font=ctk.CTkFont(size=12)).pack(fill="x", pady=2)
        
        ctk.CTkButton(detect_frame, text="👓 Aksesuarları Tespit Et",
                     command=self._detect_accessories,
                     height=35,
                     font=ctk.CTkFont(size=12)).pack(fill="x", pady=2)
        
        # Tools section
        tools_frame = ctk.CTkFrame(parent)
        tools_frame.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(tools_frame, text="🛠️ Araçlar",
                   font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(0, 10))
        
        ctk.CTkButton(tools_frame, text="🔄 Görseli Optimize Et",
                     command=self._optimize_image,
                     height=35,
                     font=ctk.CTkFont(size=12)).pack(fill="x", pady=2)
        
        ctk.CTkButton(tools_frame, text="💾 Sonuçları Kaydet",
                     command=self._save_results,
                     height=35,
                     font=ctk.CTkFont(size=12)).pack(fill="x", pady=2)
        
        # Stats section
        stats_frame = ctk.CTkFrame(parent)
        stats_frame.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(stats_frame, text="📊 Sistem Bilgisi",
                   font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(0, 10))
        
        stats_text = f"""
        • {len(self.cascades)} cascade yüklü
        • OpenCV {cv2.__version__}
        • PIL {Image.__version__}
        """
        
        ctk.CTkLabel(stats_frame, text=stats_text,
                   font=ctk.CTkFont(size=11),
                   justify="left").pack()
    
    def _create_display_area(self, parent):
        """Görsel ve sonuç gösterim alanını oluştur"""
        # Image display
        self.image_frame = ctk.CTkFrame(parent)
        self.image_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Default image message
        self.image_label = ctk.CTkLabel(self.image_frame, 
                                      text="📸 Lütfen bir fotoğraf yükleyin",
                                      font=ctk.CTkFont(size=16))
        self.image_label.pack(expand=True)
        
        # Results display
        self.results_frame = ctk.CTkScrollableFrame(parent, height=200)
        self.results_frame.pack(fill="x", pady=(10, 0))
        
        # Default results message
        self.results_label = ctk.CTkLabel(self.results_frame,
                                        text="🔍 Tespit sonuçları burada gösterilecek",
                                        font=ctk.CTkFont(size=12))
        self.results_label.pack(pady=10)
    
    def _load_image(self):
        """Fotoğraf yükle"""
        try:
            file_path = filedialog.askopenfilename(
                title="Fotoğraf Seçin",
                filetypes=[
                    ("Image files", "*.jpg *.jpeg *.png *.bmp"),
                    ("All files", "*.*")
                ]
            )
            
            if file_path:
                # Geçici dosyaya kopyala
                temp_dir = tempfile.gettempdir()
                timestamp = int(time.time())
                self.current_image_path = os.path.join(temp_dir, f"osint_img_{timestamp}.jpg")
                shutil.copy2(file_path, self.current_image_path)
                
                # Görseli göster
                self._display_original_image()
                self._update_results("✅ Fotoğraf başarıyla yüklendi\n\nTespit işlemini başlatabilirsiniz.")
                
        except Exception as e:
            self._show_error(f"Fotoğraf yükleme hatası: {str(e)}")
    
    def _display_original_image(self):
        """Orijinal görseli göster"""
        try:
            if self.current_image_path and os.path.exists(self.current_image_path):
                pil_image = Image.open(self.current_image_path)
                
                # Container boyutuna göre ölçekle
                container_width = 600
                container_height = 400
                pil_image.thumbnail((container_width, container_height), Image.Resampling.LANCZOS)
                
                ctk_image = ctk.CTkImage(
                    light_image=pil_image,
                    dark_image=pil_image,
                    size=pil_image.size
                )
                
                # Eski görseli temizle
                for widget in self.image_frame.winfo_children():
                    widget.destroy()
                
                # Yeni görseli göster
                self.image_label = ctk.CTkLabel(self.image_frame, image=ctk_image, text="")
                self.image_label.image = ctk_image
                self.image_label.pack(expand=True)
                
        except Exception as e:
            self._show_error(f"Görsel gösterim hatası: {str(e)}")
    
    def _detect_all(self):
        """Tüm yüz ve nesneleri tespit et"""
        if not self._check_image_loaded():
            return
        
        try:
            start_time = time.time()
            self._update_results("🔍 Tüm nesneler tespit ediliyor...")
            
            # Görseli yükle ve işle
            image = cv2.imread(self.current_image_path)
            if image is None:
                self._show_error("Görsel yüklenemedi")
                return
            
            # Optimize et
            image = self._optimize_image_size(image)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            gray = cv2.equalizeHist(gray)
            
            # Tüm tespitleri yap
            detections = self._perform_all_detections(image, gray)
            
            # Sonuçları işle
            processing_time = time.time() - start_time
            self._process_detection_results(image, detections, processing_time)
            
        except Exception as e:
            self._show_error(f"Tespit hatası: {str(e)}")
    
    def _perform_all_detections(self, image, gray):
        """Tüm tespit algoritmalarını çalıştır"""
        detections = {}
        
        # Yüz tespiti
        faces = []
        for face_key in ['face', 'face_alt', 'face_alt2']:
            if face_key in self.cascades:
                detected_faces = self.cascades[face_key].detectMultiScale(
                    gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
                )
                faces.extend(detected_faces)
        
        detections['faces'] = self._merge_close_detections(faces)
        
        # Göz tespiti
        if 'eye_glasses' in self.cascades:
            glasses_eyes = self.cascades['eye_glasses'].detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=3, minSize=(20, 20)
            )
            detections['glasses_eyes'] = glasses_eyes
        
        if 'eye' in self.cascades:
            normal_eyes = self.cascades['eye'].detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=3, minSize=(20, 20)
            )
            detections['normal_eyes'] = normal_eyes
        
        # Gülümseme tespiti
        if 'smile' in self.cascades:
            smiles = self.cascades['smile'].detectMultiScale(
                gray, scaleFactor=1.8, minNeighbors=20, minSize=(25, 25)
            )
            detections['smiles'] = smiles
        
        return detections
    
    def _merge_close_detections(self, detections, threshold=30):
        """Yakın tespitleri birleştir"""
        # DÜZELTME: Array boş mu kontrolü düzeltildi
        if detections is None or len(detections) == 0:
            return []
        
        merged = []
        used = set()
        
        for i, (x1, y1, w1, h1) in enumerate(detections):
            if i in used:
                continue
            
            current = [x1, y1, w1, h1]
            for j, (x2, y2, w2, h2) in enumerate(detections[i+1:], i+1):
                if j in used:
                    continue
                
                # Merkezler arası mesafe
                center1 = (x1 + w1/2, y1 + h1/2)
                center2 = (x2 + w2/2, y2 + h2/2)
                distance = np.sqrt((center1[0]-center2[0])**2 + (center1[1]-center2[1])**2)
                
                if distance < threshold:
                    # Birleştir
                    current = [
                        min(x1, x2), min(y1, y2),
                        max(x1+w1, x2+w2) - min(x1, x2),
                        max(y1+h1, y2+h2) - min(y1, y2)
                    ]
                    used.add(j)
            
            merged.append(tuple(map(int, current)))
            used.add(i)
        
        return merged
    
    def _optimize_image_size(self, image):
        """Görsel boyutunu optimize et"""
        height, width = image.shape[:2]
        
        if height > 1000 or width > 1000:
            scale = 800 / max(height, width)
            new_width = int(width * scale)
            new_height = int(height * scale)
            return cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
        
        return image
    
    def _process_detection_results(self, image, detections, processing_time):
        """Tespit sonuçlarını işle ve göster"""
        # Görsel üzerine çiz
        result_image = self._draw_detections(image.copy(), detections)
        
        # İşlenmiş görseli göster
        self._display_processed_image(result_image)
        
        # Sonuçları göster
        self._show_detailed_results(detections, processing_time)
    
    def _draw_detections(self, image, detections):
        """Tespitleri görsel üzerine çiz"""
        colors = {
            'faces': (0, 255, 0),        # Yeşil
            'glasses_eyes': (255, 0, 0), # Mavi
            'normal_eyes': (0, 0, 255),  # Kırmızı
            'smiles': (0, 255, 255),     # Sarı
        }
        
        labels = {
            'faces': 'Yüz',
            'glasses_eyes': 'Gözlüklü Göz',
            'normal_eyes': 'Göz',
            'smiles': 'Gülümseme',
        }
        
        for detection_type, items in detections.items():
            if detection_type in colors and items is not None and len(items) > 0:
                color = colors[detection_type]
                label = labels[detection_type]
                
                for i, (x, y, w, h) in enumerate(items):
                    cv2.rectangle(image, (x, y), (x+w, y+h), color, 2)
                    cv2.putText(image, f'{label}', (x, y-10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return image
    
    def _display_processed_image(self, image):
        """İşlenmiş görseli göster"""
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(image_rgb)
        
        # Container boyutuna göre ölçekle
        container_width = 600
        container_height = 400
        pil_image.thumbnail((container_width, container_height), Image.Resampling.LANCZOS)
        
        ctk_image = ctk.CTkImage(
            light_image=pil_image,
            dark_image=pil_image,
            size=pil_image.size
        )
        
        # Eski görseli temizle
        for widget in self.image_frame.winfo_children():
            widget.destroy()
        
        # Yeni görseli göster
        self.image_label = ctk.CTkLabel(self.image_frame, image=ctk_image, text="")
        self.image_label.image = ctk_image
        self.image_label.pack(expand=True)
    
    def _show_detailed_results(self, detections, processing_time):
        """Detaylı sonuçları göster"""
        # DÜZELTME: None kontrolü eklendi
        total = 0
        for items in detections.values():
            if items is not None:
                total += len(items)
        
        if total == 0:
            results_text = f"""
            🔍 TESPİT SONUÇLARI:
            
            📊 Toplam Tespit: 0
            ⏱️ İşlem Süresi: {processing_time:.2f}s
            
            ❌ Hiçbir nesne bulunamadı
            
            💡 İpuçları:
            • Daha net bir fotoğraf deneyin
            • Yüzün doğrudan kameraya baktığından emin olun
            • Aydınlatmayı iyileştirin
            """
        else:
            details = []
            for det_type, count in [
                ('faces', 'Yüz'),
                ('glasses_eyes', 'Gözlüklü Göz'),
                ('normal_eyes', 'Normal Göz'),
                ('smiles', 'Gülümseme')
            ]:
                items = detections.get(det_type, [])
                if items is not None and len(items) > 0:
                    details.append(f"• {count}: {len(items)} adet")
            
            details_text = "\n".join(details)
            
            results_text = f"""
            🎉 TESPİT SONUÇLARI:
            
            ✅ Toplam Tespit: {total} adet
            ⏱️ İşlem Süresi: {processing_time:.2f}s
            
            📋 Detaylar:
            {details_text}
            
            🎯 Renk Kodları:
            🟢 Yeşil: Yüzler
            🔵 Mavi: Gözlüklü gözler
            🔴 Kırmızı: Normal gözler
            🟡 Sarı: Gülümsemeler
            """
        
        self._update_results(results_text)
    
    def _detect_faces_only(self):
        """Sadece yüzleri tespit et"""
        if not self._check_image_loaded():
            return
        
        try:
            start_time = time.time()
            self._update_results("👤 Sadece yüzler tespit ediliyor...")
            
            image = cv2.imread(self.current_image_path)
            if image is None:
                self._show_error("Görsel yüklenemedi")
                return
            
            image = self._optimize_image_size(image)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            gray = cv2.equalizeHist(gray)
            
            # Sadece yüz tespiti
            faces = []
            for face_key in ['face', 'face_alt', 'face_alt2']:
                if face_key in self.cascades:
                    detected_faces = self.cascades[face_key].detectMultiScale(
                        gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
                    )
                    faces.extend(detected_faces)
            
            detections = {'faces': self._merge_close_detections(faces)}
            
            processing_time = time.time() - start_time
            self._process_detection_results(image, detections, processing_time)
            
        except Exception as e:
            self._show_error(f"Yüz tespit hatası: {str(e)}")
    
    def _detect_accessories(self):
        """Aksesuarları tespit et"""
        if not self._check_image_loaded():
            return
        
        try:
            start_time = time.time()
            self._update_results("👓 Aksesuarlar tespit ediliyor...")
            
            image = cv2.imread(self.current_image_path)
            if image is None:
                self._show_error("Görsel yüklenemedi")
                return
            
            image = self._optimize_image_size(image)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            gray = cv2.equalizeHist(gray)
            
            # Göz ve gülümseme tespiti
            detections = {}
            
            if 'eye_glasses' in self.cascades:
                glasses_eyes = self.cascades['eye_glasses'].detectMultiScale(
                    gray, scaleFactor=1.1, minNeighbors=3, minSize=(20, 20)
                )
                detections['glasses_eyes'] = glasses_eyes
            
            if 'eye' in self.cascades:
                normal_eyes = self.cascades['eye'].detectMultiScale(
                    gray, scaleFactor=1.1, minNeighbors=3, minSize=(20, 20)
                )
                detections['normal_eyes'] = normal_eyes
            
            if 'smile' in self.cascades:
                smiles = self.cascades['smile'].detectMultiScale(
                    gray, scaleFactor=1.8, minNeighbors=20, minSize=(25, 25)
                )
                detections['smiles'] = smiles
            
            processing_time = time.time() - start_time
            self._process_detection_results(image, detections, processing_time)
            
        except Exception as e:
            self._show_error(f"Aksesuar tespit hatası: {str(e)}")
    
    def _optimize_image(self):
        """Görseli optimize et"""
        if not self._check_image_loaded():
            return
        
        try:
            self._update_results("🔄 Görsel optimize ediliyor...")
            
            image = cv2.imread(self.current_image_path)
            if image is None:
                self._show_error("Görsel yüklenemedi")
                return
            
            # Görüntü iyileştirme
            optimized = cv2.detailEnhance(image, sigma_s=10, sigma_r=0.15)
            optimized = cv2.medianBlur(optimized, 3)
            
            # İyileştirilmiş görseli göster
            image_rgb = cv2.cvtColor(optimized, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(image_rgb)
            
            container_width = 600
            container_height = 400
            pil_image.thumbnail((container_width, container_height), Image.Resampling.LANCZOS)
            
            ctk_image = ctk.CTkImage(
                light_image=pil_image,
                dark_image=pil_image,
                size=pil_image.size
            )
            
            for widget in self.image_frame.winfo_children():
                widget.destroy()
            
            self.image_label = ctk.CTkLabel(self.image_frame, image=ctk_image, text="")
            self.image_label.image = ctk_image
            self.image_label.pack(expand=True)
            
            self._update_results("✅ Görsel başarıyla optimize edildi\n\n• Detay zenginleştirme uygulandı\n• Gürültü azaltma yapıldı\n• Kontrast iyileştirildi")
            
        except Exception as e:
            self._show_error(f"Optimizasyon hatası: {str(e)}")
    
    def _save_results(self):
        """Sonuçları kaydet"""
        if not self._check_image_loaded():
            return
        
        try:
            file_path = filedialog.asksaveasfilename(
                title="Sonuçları Kaydet",
                defaultextension=".jpg",
                filetypes=[
                    ("JPEG files", "*.jpg"),
                    ("PNG files", "*.png"),
                    ("All files", "*.*")
                ]
            )
            
            if file_path:
                if self.processed_image is not None:
                    cv2.imwrite(file_path, self.processed_image)
                else:
                    # Eğer işlenmiş görsel yoksa, orijinali kaydet
                    shutil.copy2(self.current_image_path, file_path)
                
                self._update_results(f"✅ Sonuçlar başarıyla kaydedildi:\n{file_path}")
                
        except Exception as e:
            self._show_error(f"Kaydetme hatası: {str(e)}")
    
    def _check_image_loaded(self):
        """Görsel yüklenmiş mi kontrol et"""
        if not self.current_image_path or not os.path.exists(self.current_image_path):
            self._show_error("Lütfen önce bir fotoğraf yükleyin")
            return False
        return True
    
    def _update_results(self, message):
        """Sonuçları güncelle"""
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        
        self.results_label = ctk.CTkLabel(self.results_frame, text=message,
                                        font=ctk.CTkFont(size=12),
                                        justify="left")
        self.results_label.pack(pady=10, padx=10, anchor="w")
    
    def _show_error(self, message):
        """Hata mesajı göster"""
        error_message = f"❌ {message}"
        self._update_results(error_message)
        print(f"ERROR: {message}")
    
    def _show_error_message(self, message):
        """Kritik hata mesajı göster"""
        for widget in self.parent.winfo_children():
            widget.destroy()
        
        error_frame = ctk.CTkFrame(self.parent)
        error_frame.pack(fill="both", expand=True, padx=50, pady=50)
        
        ctk.CTkLabel(error_frame, text="❌ Kritik Hata",
                   font=ctk.CTkFont(size=20, weight="bold"),
                   text_color="red").pack(pady=20)
        
        ctk.CTkLabel(error_frame, text=message,
                   font=ctk.CTkFont(size=14),
                   justify="left").pack(pady=10)