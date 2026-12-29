from PySide6.QtWidgets import QWidget, QMenu
from PySide6.QtGui import QPainter, QColor, QPen, QPolygonF
from PySide6.QtCore import Signal, Qt, QRectF, QPointF
from commands import AddObjectCommand, DeleteObjectCommand

def draw_shape(painter, obj, rect, outline=False):
    painter.save()

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(obj["color"]))

    if obj["type"] == "square":
        painter.drawRect(rect)

    elif obj["type"] == "circle":
        painter.drawEllipse(rect)

    elif obj["type"] == "triangle":
        points = QPolygonF([
            QPointF(rect.center().x(), rect.top()),
            QPointF(rect.left(), rect.bottom()),
            QPointF(rect.right(), rect.bottom())
        ])

        painter.drawPolygon(points)

class Viewport(QWidget):

    objects_changed = Signal()
    selection_changed = Signal()

    def __init__(self, undo_stack):
        super().__init__()

        self.undo_stack = undo_stack
        self.objects = []
        self.selected_object = None
        self.is_dragging = False
        self.last_mouse_position = None

    def deselect_object(self):
        self.set_selected_object(None)
        self.use_bounding_box = False


    def delete_selected_object(self):
        if self.selected_object is None:
            return

        for index, obj in enumerate(self.objects):
            if obj is self.selected_object:
                self.undo_stack.push(
                    DeleteObjectCommand(self, obj, index)
                )
                return

    def add_shape(self, shape_type):
        size = 100

        x = (self.width() - size) / 2
        y = (self.height() - size) / 2

        obj = {
            "type": shape_type,
            "x": x,
            "y": y,
            "width": size,
            "height": size,
            "fill": True,
            "color": "#64b4ff"
        }

        self.undo_stack.push(AddObjectCommand(self, obj))

    def add_square(self):
        self.add_shape("square")

    def add_circle(self):
        self.add_shape("circle")

    def add_triangle(self):
        self.add_shape("triangle")

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.fillRect(
            self.rect(),
            QColor(25, 30, 40)
        )

        for obj in self.objects:
            rect = QRectF(
                    obj["x"],
                    obj["y"],
                    obj["width"],
                    obj["height"]
                )

            draw_shape(painter, obj, rect)

        if self.selected_object is not None:
            obj = self.selected_object

            painter.setPen(
                QPen(QColor(255,190,70), 2)
            )

            painter.setBrush(Qt.BrushStyle.NoBrush)

            painter.drawRect(
                    obj["x"] - 3,
                    obj["y"] - 3,
                    obj["width"] + 6,
                    obj["height"] + 6
            )

        

    def insert_object(self, index, obj):
        self.objects.insert(index, obj)
        self.notify_scene_changed()


    def remove_object(self, index):

        obj = self.objects.pop(index)

        if self.selected_object is obj:
            self.deselect_object()

        self.notify_scene_changed()


    def notify_scene_changed(self):
        self.objects_changed.emit()
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            obj = self.find_object_at(event.position())

            self.set_selected_object(obj)

            self.is_dragging = obj is not None
            self.last_mouse_position = event.position()
        elif event.button() == Qt.MouseButton.RightButton:
            menu = QMenu(self)

            menu.addAction("New Features In Progress")

            # Deselect Object
            deselect_menu_action = menu.addAction("Deselect Object")

            deselect_menu_action.triggered.connect(
                self.deselect_object
            )

            deselect_menu_action.setEnabled(
                self.selected_object is not None
            )

            # Delete Object
            delete_menu_action = menu.addAction("Delete Object")
            delete_menu_action.triggered.connect(self.delete_selected_object)
            delete_menu_action.setEnabled(
                self.selected_object is not None
            )

            menu.exec(event.globalPosition().toPoint())
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.is_dragging and self.selected_object is not None:
            current_position = event.position()
            delta = current_position - self.last_mouse_position

            self.selected_object["x"] += delta.x()
            self.selected_object["y"] += delta.y()

            self.last_mouse_position = current_position
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragging = False
            self.last_mouse_position = None
        else:
            super().mouseReleaseEvent(event)

    def find_object_at(self, position):
        for obj in reversed(self.objects):
            bounds = QRectF(
                obj["x"],
                obj["y"],
                obj["width"],
                obj["height"],
            )

            if bounds.contains(position):
                return obj

        return None

    def set_selected_object(self, obj):
        if self.selected_object is obj:
            return

        self.selected_object = obj

        self.selection_changed.emit()
        self.update()