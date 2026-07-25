import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QSlider, QLabel, QFileDialog, QMessageBox)
from PyQt6.QtCore import Qt
from dicom_handler import DicomHandler
from image_canvas import ImageCanvas
from playback_controller import PlaybackController

class ViewerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Antigravity DICOM Viewer")
        self.resize(1024, 768)

        self.dicom_handler = None
        self.playback_controller = PlaybackController(self)
        self.playback_controller.frame_updated.connect(self.on_frame_updated)

        self.setup_ui()
        
    def setup_ui(self):
        # Main widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Top Bar (Controls)
        top_bar = QHBoxLayout()
        btn_open = QPushButton("Open DICOM File")
        btn_open.clicked.connect(self.open_file)
        top_bar.addWidget(btn_open)
        
        self.lbl_info = QLabel("No image loaded")
        top_bar.addWidget(self.lbl_info)
        top_bar.addStretch()
        
        main_layout.addLayout(top_bar)

        # Image Canvas
        self.canvas = ImageCanvas()
        self.canvas.frame_changed.connect(self.on_canvas_frame_changed)
        main_layout.addWidget(self.canvas)

        # Bottom Bar (Playback)
        playback_bar = QHBoxLayout()
        
        self.btn_play = QPushButton("Play")
        self.btn_play.setEnabled(False)
        self.btn_play.clicked.connect(self.toggle_playback)
        playback_bar.addWidget(self.btn_play)
        
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setEnabled(False)
        self.slider.sliderMoved.connect(self.on_slider_moved)
        playback_bar.addWidget(self.slider)
        
        self.lbl_frame = QLabel("0/0")
        playback_bar.addWidget(self.lbl_frame)
        
        main_layout.addLayout(playback_bar)

    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open DICOM File", "", "DICOM Files (*.dcm *.ima);;All Files (*)")
        if file_path:
            self.load_dicom(file_path)

    def load_dicom(self, file_path):
        try:
            self.dicom_handler = DicomHandler(file_path)
            
            if self.dicom_handler.pixel_array is None:
                import os
                import pydicom
                base_dir = os.path.dirname(file_path)
                valid_file = None
                # Auto-scan for a file with PixelData
                for root, _, files in os.walk(base_dir):
                    for f in files:
                        test_path = os.path.join(root, f)
                        if test_path == file_path:
                            continue
                        try:
                            ds = pydicom.dcmread(test_path, stop_before_pixels=True)
                            if 'PixelData' in ds:
                                valid_file = test_path
                                break
                        except Exception:
                            pass
                    if valid_file:
                        break
                
                if valid_file:
                    self.load_dicom(valid_file)
                    return
                else:
                    QMessageBox.warning(self, "No Image Data", 
                        "This file does not contain image data (it might be a DICOMDIR index file or a structured report).\n\n"
                        "Please select an actual image file from inside the DICOM/ subfolders.")
                    return
                
            # Setup Canvas
            self.canvas.set_image(self.dicom_handler.pixel_array, self.dicom_handler.is_multiframe())
            
            # Setup Info Label
            meta = self.dicom_handler.metadata
            info_text = f"Patient: {meta.get('PatientName', '')} | Modality: {meta.get('Modality', '')} | Date: {meta.get('StudyDate', '')}"
            self.lbl_info.setText(info_text)
            
            # Setup Playback
            num_frames = self.dicom_handler.num_frames()
            self.playback_controller.setup(num_frames, meta.get('fps', 15))
            
            self.slider.setMinimum(0)
            self.slider.setMaximum(num_frames - 1)
            self.slider.setValue(0)
            
            if num_frames > 1:
                self.btn_play.setEnabled(True)
                self.slider.setEnabled(True)
                self.btn_play.setText("Play")
            else:
                self.btn_play.setEnabled(False)
                self.slider.setEnabled(False)
                
            self.update_frame_label(0, num_frames)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load DICOM: {str(e)}")

    def toggle_playback(self):
        self.playback_controller.toggle_play()
        if self.playback_controller.is_playing:
            self.btn_play.setText("Pause")
        else:
            self.btn_play.setText("Play")

    def on_frame_updated(self, frame_index):
        # From timer
        self.slider.blockSignals(True)
        self.slider.setValue(frame_index)
        self.slider.blockSignals(False)
        
        self.canvas.set_frame(frame_index)
        self.update_frame_label(frame_index, self.dicom_handler.num_frames())

    def on_slider_moved(self, frame_index):
        # From user scrubbing slider
        self.playback_controller.set_frame(frame_index)
        
    def on_canvas_frame_changed(self, frame_index):
        # From pyqtgraph's built-in slider
        self.slider.blockSignals(True)
        self.slider.setValue(frame_index)
        self.slider.blockSignals(False)
        self.playback_controller.current_frame = frame_index
        if self.dicom_handler:
            self.update_frame_label(frame_index, self.dicom_handler.num_frames())

    def update_frame_label(self, current, total):
        self.lbl_frame.setText(f"{current + 1}/{total}")

