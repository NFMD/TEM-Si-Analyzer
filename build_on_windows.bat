@echo off
setlocal
echo ======================================================
echo HR-TEM Si Analyzer - 윈도우 실행 파일(.exe) 생성 도구
echo ======================================================
echo.
echo 1. 필요한 라이브러리를 설치합니다...
pip install pyqt6 opencv-python numpy pyinstaller

echo.
echo 2. 독립 실행형 파일(.exe)을 생성 중입니다. 잠시만 기다려 주세요...
echo (이 과정은 PC 성능에 따라 수 분이 소요될 수 있습니다.)
pyinstaller --noconfirm --onefile --windowed --name "TEM_Si_Analyzer" main_gui.py

echo.
echo ======================================================
echo 빌드가 완료되었습니다!
echo.
echo [결과물 위치]
echo 'dist' 폴더 안에 'TEM_Si_Analyzer.exe' 파일이 생성되었습니다.
echo.
echo [안내]
echo 이 .exe 파일은 파이썬이 설치되지 않은 다른 윈도우 PC에서도 
echo 복사해서 바로 사용할 수 있는 독립 실행형 파일입니다.
echo ======================================================
echo.
pause
