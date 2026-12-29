from PySide6.QtGui import QUndoCommand


class AddObjectCommand(QUndoCommand):
    def __init__(self, viewport, obj):
        super().__init__(f"Add {obj['type'].capitalize()}")

        self.viewport = viewport
        self.obj = obj
        self.index = len(viewport.objects)

    def redo(self):
        self.viewport.insert_object(self.index, self.obj)

    def undo(self):
        self.viewport.remove_object(self.index)

class DeleteObjectCommand(QUndoCommand):
    def __init__(self, viewport, obj, index):
        super().__init__("Delete Object")

        self.viewport = viewport
        self.obj = obj
        self.index = index

    def redo(self):
        self.viewport.remove_object(self.index)

    def undo(self):
        self.viewport.insert_object(self.index, self.obj)