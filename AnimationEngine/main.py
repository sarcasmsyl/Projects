import sys

from shiboken6 import Shiboken
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QDockWidget, 
    QWidget,
    QPushButton,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem,
    QListView,
    QStyle)
from PySide6.QtCore import (
    Qt,
    QSize,
    QSignalBlocker,
    QRectF)
from PySide6.QtGui import (
    QPixmap,
    QPainter,
    QColor,
    QIcon,
    QUndoStack,
    QKeySequence,
    QAction)

from viewport import Viewport, draw_shape
from theme import apply_theme, recolor_icon, THEMES

class MainWindow(QMainWindow):
    def __init__(self, theme_name="light"):
        super().__init__()

        # ---
        # Main Window Settings
        # ---
        self.setWindowTitle("Animation Engine")
        self.resize(1920, 1080)

        # ---
        # Edit Tracking
        # ---
        self.undo_stack = QUndoStack(self)
        self.undo_stack.setUndoLimit(100)

        # ---
        # Viewport Settings
        # ---
        self.viewport = Viewport(self.undo_stack)
        self.setCentralWidget(self.viewport)

        # ---
        # Assets Dock
        # ---
        self.asset_dock = QDockWidget("Assets", self)

        self.asset_panel = QWidget()
        self.asset_layout = QVBoxLayout(self.asset_panel)

        # Buttons Within Assets Dock
        self.square_button = QPushButton("Square")
        self.circle_button = QPushButton("Circle")
        self.triangle_button = QPushButton("Triangle")

        self.asset_layout.addWidget(self.square_button)
        self.asset_layout.addWidget(self.circle_button)
        self.asset_layout.addWidget(self.triangle_button)
        self.asset_layout.addStretch()

        self.asset_dock.setWidget(self.asset_panel)

        self.square_button.clicked.connect(
            self.viewport.add_square
            )

        self.circle_button.clicked.connect(
            self.viewport.add_circle
        )

        self.triangle_button.clicked.connect(
            self.viewport.add_triangle
        )

        # Widget to add Assets Dock
        self.addDockWidget(
            Qt.DockWidgetArea.LeftDockWidgetArea,
            self.asset_dock    
            )
        #Auto Hide Assets Dock
        self.asset_dock.hide()

        # Edit Bar
        self.menu_bar = self.menuBar()
        self.edit_menu = self.menu_bar.addMenu("Edit")

        self.undo_action = self.undo_stack.createUndoAction(
            self, "Undo"
        )

        self.redo_action = self.undo_stack.createRedoAction(
            self, "Redo"
        )

        self.undo_action.setShortcut(QKeySequence("Ctrl+Z"))
        self.redo_action.setShortcut(QKeySequence("Ctrl+Y"))

        self.edit_menu.addAction(self.undo_action)
        self.edit_menu.addAction(self.redo_action)

        self.delete_button = QAction("Delete Object", self)

        self.delete_button.triggered.connect(
            self.viewport.delete_selected_object
        )

        self.delete_button.setShortcut(QKeySequence("Delete"))



        # ---
        # Toolbar Creation and Settings
        # ---
        self.toolbar = self.addToolBar("Tools")
        self.toolbar.setToolButtonStyle(
            Qt.ToolButtonStyle.ToolButtonIconOnly
        )

        # Redo/Undo
        self.toolbar.addAction(self.undo_action)
        self.toolbar.addAction(self.redo_action)
        self.toolbar.addAction(self.delete_button)
        self.toolbar.addSeparator()

        self.toolbar.addAction(
            self.asset_dock.toggleViewAction()
        )

        # Icon Colors

        icon_color = THEMES[theme_name]["text"]

        self.undo_action.setIcon(
            recolor_icon(QIcon.fromTheme("edit-undo"), icon_color)
        )
        self.redo_action.setIcon(
            recolor_icon(QIcon.fromTheme("edit-redo"), icon_color)
        )

        self.undo_stack.undoTextChanged.connect(
            self.update_undo_tooltip
        )

        self.undo_stack.redoTextChanged.connect(
            self.update_redo_tooltip
        )

        self.undo_action.setToolTip("Undo (Ctrl+Z)")
        self.redo_action.setToolTip("Redo (Ctrl+Y)")

        undo_button = self.toolbar.widgetForAction(
            self.undo_action
        )

        redo_button = self.toolbar.widgetForAction(
            self.redo_action
        )

        button_width = 34
        button_height = 34

        icon_size_width = 18
        icon_size_height = 18

        undo_button.setFixedSize(button_width, button_height)
        redo_button.setFixedSize(button_width, button_height)

        undo_button.setIconSize(QSize(icon_size_width, icon_size_height))
        redo_button.setIconSize(QSize(icon_size_width, icon_size_height))

        undo_button.setStyleSheet("padding: 0px;")
        redo_button.setStyleSheet("padding: 0px;")

        # Delete Button

        self.delete_button.setToolTip("Delete selected object")

        self.delete_button.setIcon(
            self.style().standardIcon(
                QStyle.StandardPixmap.SP_TrashIcon
            )
        )

        delete_button = self.toolbar.widgetForAction(self.delete_button)

        delete_button.setFixedSize(button_width, button_height)
        delete_button.setIconSize(QSize(icon_size_width, icon_size_height))


        # ---
        # Scene Dock
        # ---
        self.scene_dock = QDockWidget("Scene Objects", self)

        # Widget to add Scene Dock
        self.addDockWidget(
            Qt.DockWidgetArea.BottomDockWidgetArea,
            self.scene_dock
        )

        self.scene_list = QListWidget()

        self.scene_list.setViewMode(
            QListView.ViewMode.IconMode
        )

        self.scene_list.setFlow(
            QListView.Flow.LeftToRight
        )

        self.scene_list.setWrapping(False)

        self.scene_list.setMovement(
            QListView.Movement.Static
        )

        self.viewport.objects_changed.connect(
            self.refresh_scene_list
        )

        self.viewport.selection_changed.connect(
            self.sync_scene_selection
        )

        self.scene_list.setIconSize(QSize(64, 64))
        self.scene_list.setSpacing(8)

        self.scene_dock.setWidget(self.scene_list)

        self.scene_list.currentRowChanged.connect(
            self.on_scene_selection_changed
        )

        # Add to toolbar
        self.toolbar.addAction(
            self.scene_dock.toggleViewAction()
        )

    def refresh_scene_list(self):
        blocker = QSignalBlocker(self.scene_list)
        self.scene_list.clear()
        for index, obj in enumerate(self.viewport.objects):
            name = f"{obj['type'].capitalize()} {index + 1}"

            item = QListWidgetItem(name)

            item.setIcon(
                self.create_thumbnail(obj)
            )

            self.scene_list.addItem(item)

        self.sync_scene_selection()

    def create_thumbnail(self, obj):
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)

        rect = QRectF(8, 8, 48, 48)

        draw_shape(painter, obj, rect)

        painter.end()

        return QIcon(pixmap)

    def sync_scene_selection(self):
        blocker = QSignalBlocker(self.scene_list)
        selected = self.viewport.selected_object
        
        for index, obj in enumerate(self.viewport.objects):
            if obj is selected:
                self.scene_list.setCurrentRow(index)
                return

        self.scene_list.setCurrentRow(-1)
        self.scene_list.clearSelection()

    def on_scene_selection_changed(self, index):
        if index == -1:
            self.viewport.deselect_object()
        else:
            obj = self.viewport.objects[index]
            self.viewport.set_selected_object(obj)

    def update_undo_tooltip(self, text):
        if Shiboken.isValid(self.undo_action):
            self.undo_action.setToolTip(
                f"Undo {text}" if text else "Undo"
        )

    def update_redo_tooltip(self, text):
        if Shiboken.isValid(self.redo_action):
            self.redo_action.setToolTip(
                f"Redo {text}" if text else "Redo"
            )

if __name__ == "__main__":
    app = QApplication(sys.argv)

    theme_name = "light"

    apply_theme(app, theme_name)

    window = MainWindow(theme_name)
    window.show()

    sys.exit(app.exec())