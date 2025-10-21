@echo off
echo OSINT App Manuel Kurulum
echo ========================

echo 1. Python ve pip kontrol ediliyor...
python --version
if errorlevel 1 (
    echo HATA: Python kurulu değil!
    echo https://python.org adresinden Python 3.10 indirin
    pause
    exit /b 1
)

pip --version
if errorlevel 1 (
    echo HATA: pip bulunamadı!
    pause
    exit /b 1
)

echo 2. Gerekli araçlar kuruluyor...
pip install --upgrade pip setuptools wheel

echo 3. CMake kuruluyor...
pip install cmake

echo 4. Visual C++ Build Tools kontrolü...
echo Eğer hata alırsanız: https://visualstudio.microsoft.com/visual-cpp-build-tools/

echo 5. Temel paketler kuruluyor...
pip install numpy opencv-python pillow matplotlib seaborn pandas scikit-learn

echo 6. Dlib alternatif kurulumu deneniyor...
pip install dlib --no-cache-dir --force-reinstall

if errorlevel 1 (
    echo Dlib kurulumu başarısız, alternatif yöntem deneniyor...
    pip install https://files.pythonhosted.org/packages/1e/62/aacb236d21fbd08138b4c9d45d3e9c8d39ce9a10b83c9b378e54b6e5b82d/dlib-19.24.99-cp311-cp311-win_amd64.whl
)

echo 7. Diğer paketler kuruluyor...
pip install customtkinter>=5.2.0
pip install requests>=2.31.0
pip install beautifulsoup4>=4.12.0
pip install selenium>=4.15.0
pip install cryptography>=41.0.0
pip install python-docx>=1.1.0
pip install reportlab>=4.0.0
pip install openpyxl>=3.0.0
pip install face-recognition>=1.3.0
pip install mediapipe>=0.10.0
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install facenet-pytorch>=2.5.0
pip install instaloader>=4.10
pip install tweepy>=4.14.0
pip install facebook-sdk>=3.1.0
pip install google-api-python-client>=2.100.0
pip install urllib3>=1.26.0
pip install lxml>=4.9.0
pip install psutil>=5.9.0
pip install GPUtil>=1.4.0

echo.
echo Kurulum tamamlandı!
echo Uygulamayı çalıştırmak için:
echo python src/app.py
pause