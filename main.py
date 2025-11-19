import sys
import cv2
import numpy as np
from PyQt5.QtCore import QTimer, Qt, pyqtSignal, QObject
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout

# ===========================================================
#                CALLBACK PIPELINE COMPONENTS
# ===========================================================

class VideoSource(QObject):
    frame_ready = pyqtSignal(np.ndarray)

    def __init__(self, source=0):
        super().__init__()
        self.cap = cv2.VideoCapture(source)

    def read_frame(self):
        ret, frame = self.cap.read()
        if ret:
            self.frame_ready.emit(frame)
        else:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # loop video files


class VQGanProcessor(QObject):
    processed_ready = pyqtSignal(np.ndarray)

    def __init__(self):
        super().__init__()
        # Stub: load your VQGAN or other latent model here
        self.model = self._load_vqgan_stub()

    def _load_vqgan_stub(self):
        # Replace with real VQGAN model
        return None

    def encode(self, frame):
        # Stub: "compress" to latent space
        # real version: latents = self.model.encode(frame)
        return frame[::4, ::4]  # very fake "latent"

    def decode(self, latent):
        # Stub: "decode" from latent
        # real version: frame = self.model.decode(latents)
        return cv2.resize(latent, (640, 480))

    def process(self, frame):
        latent = self.encode(frame)
        reconstructed = self.decode(latent)
        self.processed_ready.emit(reconstructed)


class QtVideoDisplay(QWidget):
    def __init__(self):
        super().__init__()
        self.label = QLabel()
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        self.setLayout(layout)

    def show_frame(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, c = rgb.shape
        qimg = QImage(rgb.data, w, h, 3 * w, QImage.Format_RGB888)
        self.label.setPixmap(QPixmap.fromImage(qimg))


# ===========================================================
#                APPLICATION WIRING / CALLBACKS
# ===========================================================

class AppController:
    """
    This class wires together:
    - Video Source → VQGanProcessor → Qt Display
    using callback signals
    """

    def __init__(self, source=0):
        self.video = VideoSource(source)
        self.processor = VQGanProcessor()
        self.display = QtVideoDisplay()

        # Connect callbacks
        self.video.frame_ready.connect(self.processor.process)
        self.processor.processed_ready.connect(self.display.show_frame)

        # Timer drives the frame loop (Qt-friendly)
        self.timer = QTimer()
        self.timer.timeout.connect(self.video.read_frame)
        self.timer.start(1)  # ~1000 fps polling (actual depends on camera)

    def widget(self):
        return self.display


# ===========================================================
#                         MAIN
# ===========================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Change to "video.mp4" to read a file instead of webcam
    controller = AppController(source=0)

    window = controller.widget()
    window.setWindowTitle("Real-Time VQGAN Pipeline (Stub)")
    window.resize(800, 600)
    window.show()

    sys.exit(app.exec_())
