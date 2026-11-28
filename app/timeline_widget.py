import pyqtgraph as pg
from PySide6.QtWidgets import QVBoxLayout, QWidget


class TimelineWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.plot = pg.PlotWidget(background="#151a20")
        layout.addWidget(self.plot)
        self.plot.showGrid(x=True, y=False, alpha=0.18)
        self.plot.setLabel("bottom", "Active recording time", units="s")
        self.plot.setMouseEnabled(x=True, y=False)
        self.plot.getPlotItem().hideButtons()
        self.position = pg.InfiniteLine(angle=90, pen=pg.mkPen("#f4c96b", width=2))
        self.plot.addItem(self.position)
        self.scatter = pg.ScatterPlotItem(pxMode=True)
        self.plot.addItem(self.scatter)
        self.key_rows = {}
        self.palette = ["#70d6c2", "#ffb477", "#9cbcff", "#f08da8", "#d5d880", "#c69ee8"]
        self.plot.setYRange(-1, 5)
        self.plot.setXRange(0, 10)

    def refresh(self, events, position_ms):
        for event in events:
            if event.key not in self.key_rows:
                self.key_rows[event.key] = len(self.key_rows)
        visible = events[-20000:]
        spots = []
        for event in visible:
            row = self.key_rows[event.key]
            spots.append({"pos": (event.active_time_ms / 1000, row), "symbol": "o" if event.event_type == "KEY_DOWN" else "t", "size": 9 if event.event_type == "KEY_DOWN" else 7, "brush": pg.mkBrush(self.palette[row % len(self.palette)]) if event.event_type == "KEY_DOWN" else pg.mkBrush(None), "pen": pg.mkPen(self.palette[row % len(self.palette)], width=1.5)})
        self.scatter.setData(spots)
        self.plot.getAxis("left").setTicks([[(row, key) for key, row in self.key_rows.items()]])
        self.plot.setYRange(-1, max(5, len(self.key_rows)), padding=0)
        self.position.setValue(position_ms / 1000)

    def clear(self):
        self.key_rows.clear()
        self.scatter.clear()
        self.plot.getAxis("left").setTicks([])
        self.position.setValue(0)

    def zoom(self, factor):
        self.plot.getViewBox().scaleBy((factor, 1))