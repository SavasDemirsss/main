"""
OSINT Desktop Application - Main Entry Point
"""

import sys
import os

# Add src directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    from app import OSINTDesktopApp
    print("🚀 OSINT Pro Uygulaması Başlatılıyor...")
    
    # Uygulamayı başlat
    app = OSINTDesktopApp()
    app.run()
    
except ImportError as e:
    print(f"❌ Import hatası: {e}")
    print("📁 Mevcut modüller:")
    
    # src dizinindeki dosyaları listele
    src_path = os.path.join(os.path.dirname(__file__), 'src')
    if os.path.exists(src_path):
        for file in os.listdir(src_path):
            if file.endswith('.py'):
                print(f"  - {file}")
    
    # modules dizinini kontrol et
    modules_path = os.path.join(src_path, 'modules')
    if os.path.exists(modules_path):
        print("📂 modules/ dizini:")
        for file in os.listdir(modules_path):
            if file.endswith('.py'):
                print(f"  - {file}")
    
    input("\n⚠️  Enter'a basarak çıkın...")

except Exception as e:
    print(f"❌ Beklenmeyen hata: {e}")
    import traceback
    traceback.print_exc()
    input("\n⚠️  Enter'a basarak çıkın...")