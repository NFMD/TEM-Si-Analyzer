import sys
import os
import cv2
import numpy as np
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QFileDialog, 
                             QSlider, QGroupBox, QFormLayout, QStatusBar, 
                             QLCDNumber, QListWidget, QAbstractItemView, QMessageBox)
from PyQt6.QtGui import QImage, QPixmap, QFont
from PyQt6.QtCore import Qt, QThread, pyqtSignal

class StitchingThread(QThread):
    finished = pyqtSignal(object, str)

    def __init__(self, image_paths):
        super().__init__()
        self.image_paths = image_paths

    def run(self):
        images = []
        for path in self.image_paths:
            img = cv2.imread(path)
            if img is not None:
                images.append(img)
        
        if len(images) < 2:
            self.finished.emit(None, "스티칭을 위해 최소 2장 이상의 이미지가 필요합니다.")
            return

        stitcher = cv2.Stitcher_create(cv2.Stitcher_PANORAMA)
        status, stitched = stitcher.stitch(images)

        if status == cv2.Stitcher_OK:
            self.finished.emit(stitched, "Success")
        else:
            self.finished.emit(None, f"스티칭 실패 (에러 코드: {status}). 이미지 간 겹치는 영역이 충분한지 확인하세요.")

class TEMAnalyzer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.image_list = []
        self.original_image = None
        self.processed_image = None

    def initUI(self):
        self.setWindowTitle('HR-TEM 3x3 Grid Si Analyzer (Stitching Mode)')
        self.setGeometry(100, 100, 1500, 950)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # --- Left: Control Panel ---
        left_panel = QVBoxLayout()
        
        # 1. File Management
        file_group = QGroupBox("이미지 관리 (3x3 Grid)")
        file_layout = QVBoxLayout()
        self.btn_load_grid = QPushButton('9장 이미지 불러오기 (3x3)')
        self.btn_load_grid.setFixedHeight(40)
        self.btn_load_grid.clicked.connect(self.load_grid_images)
        file_layout.addWidget(self.btn_load_grid)
        
        self.list_widget = QListWidget()
        file_layout.addWidget(self.list_widget)
        
        self.btn_stitch = QPushButton('이미지 자동 합성 (Stitch)')
        self.btn_stitch.setFixedHeight(45)
        self.btn_stitch.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold;")
        self.btn_stitch.clicked.connect(self.start_stitching)
        file_layout.addWidget(self.btn_stitch)
        
        file_group.setLayout(file_layout)
        left_panel.addWidget(file_group, 2)

        # 2. Analysis Settings
        settings_group = QGroupBox("분석 설정")
        settings_layout = QFormLayout()
        
        self.threshold_slider = QSlider(Qt.Orientation.Horizontal)
        self.threshold_slider.setRange(0, 255)
        self.threshold_slider.setValue(70)
        self.threshold_slider.valueChanged.connect(self.process_image)
        settings_layout.addRow("밝기 임계값:", self.threshold_slider)

        self.dist_slider = QSlider(Qt.Orientation.Horizontal)
        self.dist_slider.setRange(1, 30)
        self.dist_slider.setValue(5)
        self.dist_slider.valueChanged.connect(self.process_image)
        settings_layout.addRow("접합 판단 거리:", self.dist_slider)

        self.area_slider = QSlider(Qt.Orientation.Horizontal)
        self.area_slider.setRange(10, 5000)
        self.area_slider.setValue(200)
        self.area_slider.valueChanged.connect(self.process_image)
        settings_layout.addRow("최소 면적:", self.area_slider)

        settings_group.setLayout(settings_layout)
        left_panel.addWidget(settings_group, 1)

        # 3. Statistics
        stats_group = QGroupBox("통합 분석 결과")
        stats_layout = QVBoxLayout()
        stats_layout.addWidget(QLabel("전체 접합부 개수 (C1, C2...):"))
        self.lcd_count = QLCDNumber()
        self.lcd_count.setDigitCount(5)
        self.lcd_count.setStyleSheet("color: red; background-color: black;")
        self.lcd_count.setFixedHeight(60)
        stats_layout.addWidget(self.lcd_count)
        stats_group.setLayout(stats_layout)
        left_panel.addWidget(stats_group)

        self.btn_save = QPushButton('최종 결과 저장')
        self.btn_save.setFixedHeight(45)
        self.btn_save.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold;")
        self.btn_save.clicked.connect(self.save_result)
        left_panel.addWidget(self.btn_save)

        main_layout.addLayout(left_panel, 1)

        # --- Right: Image Display ---
        image_display_layout = QVBoxLayout()
        self.img_label = QLabel('3x3 이미지를 불러온 후 [이미지 자동 합성]을 눌러주세요.')
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_label.setStyleSheet("border: 2px solid #333; background-color: #111; color: #aaa;")
        image_display_layout.addWidget(self.img_label)
        
        main_layout.addLayout(image_display_layout, 4)

        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Ready")

    def load_grid_images(self):
        files, _ = QFileDialog.getOpenFileNames(self, '3x3 이미지 선택', '', "Images (*.jpg *.jpeg *.png *.bmp *.tif *.tiff)")
        if files:
            self.image_list = files
            self.list_widget.clear()
            for f in files:
                self.list_widget.addItem(os.path.basename(f))
            self.statusBar.showMessage(f"{len(files)}장의 이미지가 로드되었습니다.")

    def start_stitching(self):
        if len(self.image_list) < 2:
            QMessageBox.warning(self, "경고", "합성을 위해 최소 2장 이상의 이미지가 필요합니다.")
            return
        
        self.statusBar.showMessage("이미지 합성 중... 잠시만 기다려 주세요.")
        self.btn_stitch.setEnabled(False)
        
        self.stitch_thread = StitchingThread(self.image_list)
        self.stitch_thread.finished.connect(self.on_stitching_finished)
        self.stitch_thread.start()

    def on_stitching_finished(self, stitched_img, message):
        self.btn_stitch.setEnabled(True)
        if stitched_img is not None:
            self.original_image = stitched_img
            self.statusBar.showMessage("이미지 합성 성공! 분석을 시작합니다.")
            self.process_image()
        else:
            QMessageBox.critical(self, "오류", message)
            self.statusBar.showMessage("이미지 합성 실패")

    def display_image(self, img):
        if img is None: return
        h, w = img.shape[:2]
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        qimg = QImage(img_rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg)
        scaled_pixmap = pixmap.scaled(self.img_label.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.img_label.setPixmap(scaled_pixmap)

    def process_image(self):
        if self.original_image is None: return
        
        thresh_val = self.threshold_slider.value()
        dist_limit = self.dist_slider.value()
        min_area = self.area_slider.value()
        
        gray = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        _, binary = cv2.threshold(blurred, thresh_val, 255, cv2.THRESH_BINARY_INV)
        
        kernel = np.ones((3,3), np.uint8)
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
        
        result = self.original_image.copy()
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        contact_mask = np.zeros_like(binary)
        for cnt in contours:
            if cv2.contourArea(cnt) < 10: continue
            mask = np.zeros_like(binary)
            cv2.drawContours(mask, [cnt], -1, 255, -1)
            dilated = cv2.dilate(mask, kernel, iterations=dist_limit)
            others = cv2.subtract(binary, mask)
            intersection = cv2.bitwise_and(dilated, others)
            
            if np.any(intersection > 0):
                color = (0, 0, 255) # RED
                cv2.drawContours(contact_mask, [cnt], -1, 255, -1)
            else:
                color = (0, 255, 0) # GREEN
            cv2.drawContours(result, [cnt], -1, color, 2)

        contact_mask_dilated = cv2.dilate(contact_mask, kernel, iterations=2)
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(contact_mask_dilated, connectivity=8)
        
        contact_count = 0
        for i in range(1, num_labels):
            area = stats[i, cv2.CC_STAT_AREA]
            if area >= min_area:
                contact_count += 1
                x, y = centroids[i]
                cv2.putText(result, f"C{contact_count}", (int(x)-20, int(y)), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        self.lcd_count.display(contact_count)
        self.processed_image = result
        self.display_image(result)

    def save_result(self):
        if self.processed_image is None: return
        fname, _ = QFileDialog.getSaveFileName(self, '결과 저장', 'Stitched_Analysis_Result.png', "PNG (*.png);;JPG (*.jpg)")
        if fname:
            cv2.imwrite(fname, self.processed_image)
            self.statusBar.showMessage(f"저장 완료: {fname}")

    def resizeEvent(self, event):
        if self.processed_image is not None:
            self.display_image(self.processed_image)
        super().resizeEvent(event)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = TEMAnalyzer()
    ex.show()
    sys.exit(app.exec())
