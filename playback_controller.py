from PyQt6.QtCore import QObject, QTimer, pyqtSignal

class PlaybackController(QObject):
    frame_updated = pyqtSignal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_timeout)
        self.is_playing = False
        self.current_frame = 0
        self.total_frames = 1
        self.fps = 15

    def setup(self, total_frames, fps):
        self.stop()
        self.total_frames = total_frames
        self.fps = fps if fps > 0 else 15
        self.current_frame = 0
        
    def play(self):
        if self.total_frames > 1 and not self.is_playing:
            self.is_playing = True
            interval = int(1000 / self.fps)
            self.timer.start(interval)
            
    def pause(self):
        if self.is_playing:
            self.is_playing = False
            self.timer.stop()
            
    def stop(self):
        self.pause()
        self.current_frame = 0
        self.frame_updated.emit(self.current_frame)
        
    def toggle_play(self):
        if self.is_playing:
            self.pause()
        else:
            self.play()

    def set_frame(self, frame_index):
        if 0 <= frame_index < self.total_frames:
            self.current_frame = frame_index
            self.frame_updated.emit(self.current_frame)
            
    def _on_timeout(self):
        self.current_frame += 1
        if self.current_frame >= self.total_frames:
            self.current_frame = 0 # loop back
        self.frame_updated.emit(self.current_frame)
