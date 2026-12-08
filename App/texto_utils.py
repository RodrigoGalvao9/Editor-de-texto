"""Ferramentas de texto: ortografia, pesquisa e substituição."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QTextCharFormat, QTextCursor, QTextDocument
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)
from spellchecker import SpellChecker


class FerramentasTexto:
    """Operações de texto sobre um QTextEdit."""
    def __init__(self, text_edit):
        self.text_edit = text_edit
        self.spell_checker = SpellChecker(language='pt')

    def check_spelling(self):
        """Verifica a ortografia do texto no QTextEdit e sublinha palavras incorretas."""
        document = self.text_edit.document()
        cursor = self.text_edit.textCursor()
        cursor.select(QTextCursor.Document)
        text = cursor.selectedText()

        words = text.split()
        misspelled = self.spell_checker.unknown(words)

        # Os destaques são só visuais: não alteram o texto nem a formatação
        selections = []
        highlight = QTextCharFormat()
        highlight.setUnderlineStyle(QTextCharFormat.SingleUnderline)
        highlight.setUnderlineColor(Qt.red)
        flags = QTextDocument.FindCaseSensitively | QTextDocument.FindWholeWords

        for word in misspelled:
            # Cria um novo cursor para busca
            found = QTextCursor(document)

            while True:
                found = document.find(word, found, flags)
                if found.isNull():
                    break
                selections.append(self._selection(found, highlight))

        self.text_edit.setExtraSelections(selections)

    def _selection(self, cursor, char_format):
        selection = QTextEdit.ExtraSelection()
        selection.cursor = cursor
        selection.format = char_format
        return selection

    def search_text(self, query, replace_with=None):
        """Pesquisa e, opcionalmente, substitui texto no QTextEdit."""
        document = self.text_edit.document()
        cursor = self.text_edit.textCursor()
        cursor.movePosition(QTextCursor.Start)

        flags = QTextDocument.FindCaseSensitively | QTextDocument.FindWholeWords

        selections = []
        highlight_format = QTextCharFormat()
        highlight_format.setBackground(Qt.yellow)

        while True:
            found_cursor = document.find(query, cursor, flags)

            if found_cursor.isNull():
                break

            self.text_edit.setTextCursor(found_cursor)
            if replace_with:
                found_cursor.insertText(replace_with)
            else:
                # Realça o texto encontrado
                selections.append(self._selection(found_cursor, highlight_format))

            cursor = found_cursor

        self.text_edit.setExtraSelections(selections)

    def search_and_replace(self):
        """Caixa de diálogo para pesquisar e substituir texto."""
        dialog = QDialog()
        dialog.setWindowTitle("Pesquisar e Substituir")
        dialog_layout = QVBoxLayout()

        search_label = QLabel("Procurar:")
        search_input = QLineEdit()
        dialog_layout.addWidget(search_label)
        dialog_layout.addWidget(search_input)

        replace_label = QLabel("Substituir por:")
        replace_input = QLineEdit()
        dialog_layout.addWidget(replace_label)
        dialog_layout.addWidget(replace_input)

        button_layout = QHBoxLayout()
        search_button = QPushButton("Procurar")
        replace_button = QPushButton("Substituir")
        button_layout.addWidget(search_button)
        button_layout.addWidget(replace_button)
        dialog_layout.addLayout(button_layout)

        dialog.setLayout(dialog_layout)

        # Conectar ações dos botões
        def search():
            query = search_input.text()
            if query:
                self.search_text(query)

        def replace():
            query = search_input.text()
            replace_with = replace_input.text()
            if query and replace_with:
                self.search_text(query, replace_with=replace_with)

        search_button.clicked.connect(search)
        replace_button.clicked.connect(replace)

        # Pré-preenche o campo com texto selecionado, se houver
        selected_text = self.text_edit.textCursor().selectedText()
        if selected_text:
            search_input.setText(selected_text)

        dialog.exec()
