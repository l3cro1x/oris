import sys

from PyQt6.QtCore import pyqtSignal, QObject
from PyQt6.QtWidgets import QPushButton, QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget


class Worker(QObject):
    signal = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.counter = 0

    def work(self):
        self.counter +=1
        self.signal.emit(self.counter)

def app():
    application = QApplication(sys.argv)
    window = QMainWindow()
    window.resize(300, 150)
    widget = QWidget()
    layout = QVBoxLayout()
    label = QLabel()
    worker = Worker()
    btn = QPushButton()
    layout.addWidget(label)
    layout.addWidget(btn)
    widget.setLayout(layout)
    window.setCentralWidget(widget)
    btn.clicked.connect(worker.work)
    worker.signal.connect(lambda val: label.setText(str(val)))
    window.show()
    application.exec()
app()
