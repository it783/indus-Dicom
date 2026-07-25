import pyqtgraph as pg
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtCore import pyqtSignal

class ImageCanvas(QWidget):
    frame_changed = pyqtSignal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        # pyqtgraph ImageView provides a lot of out-of-the-box features:
        # - Window / Level (Histogram LUT)
        # - Pan / Zoom (Mouse interaction)
        # - Time series slider (though we might hide it and use our own for better control)
        self.image_view = pg.ImageView()
        self.image_view.ui.roiBtn.hide()
        self.image_view.ui.menuBtn.hide()
        self.layout.addWidget(self.image_view)
        
        self.pixel_array = None
        self.is_multiframe = False

    def set_image(self, pixel_array, is_multiframe=False):
        self.pixel_array = pixel_array
        self.is_multiframe = is_multiframe
        
        if self.pixel_array is None:
            self.image_view.clear()
            return
            
        # pyqtgraph expects image data as (x, y) not (row, col)
        # So we usually need to transpose the axes or tell it to auto-transpose.
        # DICOM arrays are (y, x) -> (rows, cols)
        # If multiframe: (t, y, x)
        
        if self.is_multiframe:
            # (frames, rows, cols) -> transpose to (frames, cols, rows)
            data = self.pixel_array.transpose(0, 2, 1)
            # The ImageView's built-in slider triggers sigTimeChanged
            self.image_view.setImage(data, axes={'t': 0, 'x': 1, 'y': 2})
            self.image_view.sigTimeChanged.connect(self._on_time_changed)
        else:
            # (rows, cols) -> transpose to (cols, rows)
            data = self.pixel_array.transpose(1, 0)
            self.image_view.setImage(data)

    def _on_time_changed(self, ind, time):
        self.frame_changed.emit(int(ind))

    def set_frame(self, frame_index):
        if self.is_multiframe and self.pixel_array is not None:
            self.image_view.setCurrentIndex(frame_index)
