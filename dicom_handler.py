import pydicom
import numpy as np

class DicomHandler:
    def __init__(self, filepath):
        self.filepath = filepath
        self.dataset = pydicom.dcmread(filepath)
        self.pixel_array = self._get_pixel_array()
        self.metadata = self._extract_metadata()

    def _get_pixel_array(self):
        if not hasattr(self.dataset, 'pixel_array'):
            return None
            
        arr = self.dataset.pixel_array.astype(np.float32)
        
        # Apply Rescale Slope and Intercept if present
        slope = getattr(self.dataset, 'RescaleSlope', 1)
        intercept = getattr(self.dataset, 'RescaleIntercept', 0)
        
        if slope != 1 or intercept != 0:
            arr = arr * slope + intercept
            
        return arr

    def _extract_metadata(self):
        meta = {
            "PatientName": str(getattr(self.dataset, 'PatientName', 'Unknown')),
            "PatientID": str(getattr(self.dataset, 'PatientID', 'Unknown')),
            "Modality": str(getattr(self.dataset, 'Modality', 'Unknown')),
            "StudyDate": str(getattr(self.dataset, 'StudyDate', 'Unknown')),
            "SeriesDescription": str(getattr(self.dataset, 'SeriesDescription', '')),
        }
        
        # Try to find frame rate for multiframe
        fps = 15 # default
        if hasattr(self.dataset, 'RecommendedDisplayFrameRate'):
            fps = float(self.dataset.RecommendedDisplayFrameRate)
        elif hasattr(self.dataset, 'CineRate'):
            fps = float(self.dataset.CineRate)
        meta['fps'] = fps
        
        return meta

    def is_multiframe(self):
        if self.pixel_array is None:
            return False
            
        # Standard 2D image is (rows, cols)
        # Multiframe is (frames, rows, cols)
        # RGB 2D is (rows, cols, 3)
        # RGB Multiframe is (frames, rows, cols, 3)
        
        if hasattr(self.dataset, 'NumberOfFrames') and int(self.dataset.NumberOfFrames) > 1:
            return True
            
        ndim = self.pixel_array.ndim
        samples = getattr(self.dataset, 'SamplesPerPixel', 1)
        
        if samples == 1 and ndim == 3:
            return True
        if samples > 1 and ndim == 4:
            return True
            
        return False

    def get_frame(self, frame_index):
        if not self.is_multiframe():
            return self.pixel_array
        if 0 <= frame_index < self.num_frames():
            return self.pixel_array[frame_index]
        return None

    def num_frames(self):
        if not self.is_multiframe():
            return 1
        return self.pixel_array.shape[0]
