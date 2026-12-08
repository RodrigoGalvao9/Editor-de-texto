"""Formatação de caracteres e parágrafos do texto."""
from PySide6.QtGui import QFont, QTextBlockFormat, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import QColorDialog


class Formatador:
    """Aplica formatação ao texto de um QTextEdit."""
    def __init__(self, text_edit):
        self.text_edit = text_edit
        self.default_font = QFont("Arial", 12)

    def toggle_bold(self):
        """Alterna entre negrito e normal no texto selecionado."""
        cursor = self.text_edit.textCursor()
        if not cursor.hasSelection():
            return

        char_format = cursor.charFormat()
        if char_format.fontWeight() == QFont.Bold:
            char_format.setFontWeight(QFont.Normal)
        else:
            char_format.setFontWeight(QFont.Bold)
        cursor.setCharFormat(char_format)

    def toggle_italic(self):
        """Alterna entre itálico e normal no texto selecionado."""
        cursor = self.text_edit.textCursor()
        if not cursor.hasSelection():
            return

        char_format = cursor.charFormat()
        char_format.setFontItalic(not char_format.fontItalic())
        cursor.setCharFormat(char_format)

    def toggle_underline(self):
        """Alterna entre sublinhado e sem sublinhado no texto selecionado."""
        cursor = self.text_edit.textCursor()
        if not cursor.hasSelection():
            return

        char_format = cursor.charFormat()
        char_format.setFontUnderline(not char_format.fontUnderline())
        cursor.setCharFormat(char_format)

    def increase_font_size(self):
        """Aumenta o tamanho da fonte do texto selecionado."""
        cursor = self.text_edit.textCursor()
        if not cursor.hasSelection():
            return

        char_format = cursor.charFormat()
        current_size = char_format.fontPointSize()
        char_format.setFontPointSize(current_size + 2 if current_size else 14)
        cursor.setCharFormat(char_format)

    def decrease_font_size(self):
        """Diminui o tamanho da fonte do texto selecionado."""
        cursor = self.text_edit.textCursor()
        if not cursor.hasSelection():
            return

        char_format = cursor.charFormat()
        current_size = char_format.fontPointSize()
        char_format.setFontPointSize(max(current_size - 2, 8) if current_size else 12)
        cursor.setCharFormat(char_format)

    def change_text_color(self):
        """Abre um diálogo para alterar a cor do texto selecionado."""
        color = QColorDialog.getColor()
        if color.isValid():
            cursor = self.text_edit.textCursor()
            char_format = cursor.charFormat()
            char_format.setForeground(color)
            cursor.setCharFormat(char_format)

    def change_font_family(self, font_family: str) -> None:
        """Muda a fonte da seleção ou do que for digitado em seguida."""
        cursor = self.text_edit.textCursor()
        char_format = cursor.charFormat()
        char_format.setFontFamilies([font_family])

        if cursor.hasSelection():
            cursor.mergeCharFormat(char_format)
        else:
            self.text_edit.setCurrentCharFormat(char_format)

    def reset_formatting(self):
        """Reseta a formatação do texto no QTextEdit para o estado original."""
        cursor = self.text_edit.textCursor()
        cursor.beginEditBlock()

        cursor.select(QTextCursor.Document)

        # Reseta a formatação de caracteres (cor, negrito, etc)
        default_format = QTextCharFormat()
        cursor.setCharFormat(default_format)

        # Reseta a formatação de parágrafo (alinhamento, recuo, etc)
        block_format = QTextBlockFormat()
        cursor.setBlockFormat(block_format)

        cursor.endEditBlock()

        self.text_edit.setTextCursor(cursor)
