import sys
from PyQt6.QtWidgets import QApplication
from viewer_window import ViewerWindow

def main():
    app = QApplication(sys.argv)
    
    # Optional: set a dark theme or clean style
    app.setStyle("Fusion")
    
    window = ViewerWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
