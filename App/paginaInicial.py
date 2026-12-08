"""Janela principal do editor: abas, menus, arquivos e auto-save."""
import os

from PySide6.QtCore import QTimer
from PySide6.QtGui import QAction, QFont, QKeySequence
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenuBar,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
)

from App.formatador import Formatador
from App.markdown_utils import (
    has_formatting,
    has_unsupported_formatting,
    is_markdown_path,
)
from App.switch_theme import apply_theme
from App.texto_utils import FerramentasTexto
from App.update_utils import check_for_updates


class NotePad(QMainWindow):
    """Janela principal, com uma aba por documento."""
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Editor de Texto")
        self.setGeometry(100, 100, 800, 600)

        self.file_paths = {}
        self.markdown_tabs = set()  # abas cujo conteúdo é salvo como Markdown
        self.default_font = QFont("Arial", 12)
        self.auto_save_enabled = True

        self.default_theme = "dark"

        self.init_ui()
        self.apply_default_theme()
        self.init_auto_save()

    def init_ui(self):
        # Layout principal
        """Monta as abas, a barra inferior e o menu."""
        central_widget = QVBoxLayout()
        container = self.centralWidget()
        if not container:
            container = QTabWidget()
            self.setCentralWidget(container)
        container.setLayout(central_widget)

        # Tabs
        self.tab_widget = QTabWidget()
        central_widget.addWidget(self.tab_widget)

        # Barra inferior
        bottom_layout = QHBoxLayout()
        self.status_label = QLabel("Auto-save ativo")
        bottom_layout.addWidget(self.status_label)

        self.toggle_auto_save_button = QPushButton("Desativar Auto-save")
        self.toggle_auto_save_button.clicked.connect(self.toggle_auto_save)
        bottom_layout.addWidget(self.toggle_auto_save_button)

        central_widget.addLayout(bottom_layout)

        # Nova aba inicial
        self.new_tab()

        # Menu
        self.init_menu()

    def init_menu(self):
        """Cria os menus e seus atalhos."""
        menu_bar = QMenuBar(self)
        self.setMenuBar(menu_bar)

        # Menu Arquivo
        file_menu = menu_bar.addMenu("Arquivo")

        new_action = QAction("Nova Aba", self)
        new_action.setShortcut(QKeySequence("Ctrl+N"))
        new_action.triggered.connect(self.new_tab)
        file_menu.addAction(new_action)

        open_action = QAction("Abrir", self)
        open_action.setShortcut(QKeySequence("Ctrl+O"))
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)

        save_action = QAction("Salvar", self)
        save_action.setShortcut(QKeySequence("Ctrl+S"))
        save_action.triggered.connect(self.save_file)
        file_menu.addAction(save_action)

        save_as_action = QAction("Salvar Como", self)
        save_as_action.setShortcut(QKeySequence("Ctrl+Shift+S"))
        save_as_action.triggered.connect(self.save_as)
        file_menu.addAction(save_as_action)

        save_as_action = QAction("Fechar Aba", self)
        save_as_action.setShortcut(QKeySequence("Ctrl+Q"))
        save_as_action.triggered.connect(self.close_tab)
        file_menu.addAction(save_as_action)

        # Menu Editar
        edit_menu = menu_bar.addMenu("Editar")

        undo_action = QAction("Desfazer", self)
        undo_action.setShortcut(QKeySequence("Ctrl+Z"))
        undo_action.triggered.connect(self.undo)
        edit_menu.addAction(undo_action)

        redo_action = QAction("Refazer", self)
        redo_action.setShortcut(QKeySequence("Ctrl+Y"))
        redo_action.triggered.connect(self.redo)
        edit_menu.addAction(redo_action)

        # Menu Formatar
        format_menu = menu_bar.addMenu("Formatar")

        bold_action = QAction("Negrito", self)
        bold_action.setShortcut(QKeySequence("Ctrl+B"))
        bold_action.triggered.connect(self.toggle_bold)
        format_menu.addAction(bold_action)

        italic_action = QAction("Itálico", self)
        italic_action.setShortcut(QKeySequence("Ctrl+I"))
        italic_action.triggered.connect(self.toggle_italic)
        format_menu.addAction(italic_action)

        underline_action = QAction("Sublinhado", self)
        underline_action.setShortcut(QKeySequence("Ctrl+U"))
        underline_action.triggered.connect(self.toggle_underline)
        format_menu.addAction(underline_action)

        increase_font_action = QAction("Aumentar Fonte", self)
        increase_font_action.setShortcut(QKeySequence("Ctrl+="))
        increase_font_action.triggered.connect(self.increase_font_size)
        format_menu.addAction(increase_font_action)

        decrease_font_action = QAction("Diminuir Fonte", self)
        decrease_font_action.setShortcut(QKeySequence("Ctrl+_"))
        decrease_font_action.triggered.connect(self.decrease_font_size)
        format_menu.addAction(decrease_font_action)

        change_color_action = QAction("Alterar Cor", self)
        change_color_action.setShortcut(QKeySequence("Ctrl+Shift+C"))
        change_color_action.triggered.connect(self.change_text_color)
        format_menu.addAction(change_color_action)

        reset_format_action = QAction("Resetar Formatação", self)
        reset_format_action.setShortcut(QKeySequence("Ctrl+R"))
        reset_format_action.triggered.connect(self.reset_formatting)
        format_menu.addAction(reset_format_action)

        font_menu = format_menu.addMenu("Fonte")

        times_new_roman_action = QAction("Times New Roman", self)
        times_new_roman_action.triggered.connect(lambda: self.change_font("Times New Roman"))
        font_menu.addAction(times_new_roman_action)

        arial_action = QAction("Arial", self)
        arial_action.triggered.connect(lambda: self.change_font("Arial"))
        font_menu.addAction(arial_action)

        courier_action = QAction("Courier New", self)
        courier_action.triggered.connect(lambda: self.change_font("Courier New"))
        font_menu.addAction(courier_action)

        # Menu Ferramentas
        tools_menu = menu_bar.addMenu("Ferramentas")

        spell_check_action = QAction("Verificar Ortografia", self)
        spell_check_action.setShortcut(QKeySequence("Ctrl+Shift+P"))
        spell_check_action.triggered.connect(self.check_spelling)
        tools_menu.addAction(spell_check_action)

        search_action = QAction("Pesquisar e Substituir", self)
        search_action.setShortcut(QKeySequence("Ctrl+F"))
        search_action.triggered.connect(self.search_and_replace)
        tools_menu.addAction(search_action)

        check_update_action = QAction("Verificar Atualizações", self)
        check_update_action.triggered.connect(self.check_for_updates)
        tools_menu.addAction(check_update_action)

        # Menu Temas
        theme_menu = menu_bar.addMenu("Temas")

        themes = {
            "Claro": "light",
            "Escuro": "dark",
            "Solarizado": "solarized",
            "Midnight": "midnight",
            "Dracula": "dracula"
        }

        for label, theme_key in themes.items():
            action = QAction(label, self)
            action.triggered.connect(lambda checked, theme=theme_key: apply_theme(theme))
            theme_menu.addAction(action)

    def apply_default_theme(self):
        """Aplica o tema padrão."""
        apply_theme(self.default_theme)

    # métodos de manipulação de abas(Arquivo)
    def new_tab(self):
        """Abre uma aba vazia, ainda sem arquivo associado."""
        text_edit = QTextEdit()
        text_edit.setFont(self.default_font)
        self.tab_widget.addTab(text_edit, "Nova Aba")
        self.file_paths[text_edit] = None

    def get_current_tab(self):
        """Retorna o editor da aba atual, ou None se não houver abas."""
        current_widget = self.tab_widget.currentWidget()
        return current_widget

    def open_file(self):
        """Abre um arquivo escolhido pelo usuário, sem apagar texto de abas em uso."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Abrir Arquivo", "", "Texto e Markdown (*.txt *.md);;Todos os Arquivos (*)")
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    content = file.read()

                # Só reaproveita a aba atual se ela estiver sem uso, para não apagar texto
                tab = self.get_current_tab()
                if tab is None or self.file_paths.get(tab) or tab.toPlainText():
                    self.new_tab()
                    self.tab_widget.setCurrentIndex(self.tab_widget.count() - 1)

                current_tab = self.get_current_tab()
                if is_markdown_path(file_path):
                    current_tab.setMarkdown(content)
                    self.markdown_tabs.add(current_tab)
                else:
                    current_tab.setPlainText(content)
                    self.markdown_tabs.discard(current_tab)
                current_tab.document().setModified(False)
                self.file_paths[current_tab] = file_path
                self.tab_widget.setTabText(
                    self.tab_widget.currentIndex(), os.path.basename(file_path))
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Não foi possível abrir o arquivo: {e}")

    def has_unsaved_changes(self, tab):
        """Indica se a aba tem alterações que seriam perdidas."""
        if not tab.document().isModified():
            return False
        # Uma aba nova e vazia não tem nada a perder
        return bool(self.file_paths.get(tab) or tab.toPlainText())

    def confirm_close(self, tab):
        """Retorna True se a aba pode ser fechada sem perder texto por engano."""
        if not self.has_unsaved_changes(tab):
            return True

        # Mostra a aba sobre a qual a pergunta é feita
        self.tab_widget.setCurrentWidget(tab)
        name = self.tab_widget.tabText(self.tab_widget.indexOf(tab))
        answer = self.ask_save(name)

        if answer == QMessageBox.Save:
            # Se salvar falhar ou for cancelado, a aba continua aberta
            return self.save_file()
        return answer == QMessageBox.Discard

    def ask_save(self, name):
        """Pergunta se as alterações da aba devem ser salvas."""
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Fechar Aba")
        msg_box.setText(f"Deseja salvar as alterações em '{name}' antes de fechar?")
        msg_box.setIcon(QMessageBox.Question)
        msg_box.setStandardButtons(QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel)
        msg_box.button(QMessageBox.Save).setText("Salvar")
        msg_box.button(QMessageBox.Discard).setText("Não salvar")
        msg_box.button(QMessageBox.Cancel).setText("Cancelar")
        msg_box.setDefaultButton(QMessageBox.Save)
        return msg_box.exec()

    def close_tab(self):
        """Fecha a aba atual, após confirmação se necessário."""
        current_index = self.tab_widget.currentIndex()
        if current_index == -1:
            return

        current_tab = self.tab_widget.widget(current_index)
        if self.confirm_close(current_tab):
            self.tab_widget.removeTab(current_index)
            del self.file_paths[current_tab]
            self.markdown_tabs.discard(current_tab)

    def closeEvent(self, event):
        """Pergunta sobre cada aba não salva antes de fechar a janela."""
        for i in range(self.tab_widget.count()):
            if not self.confirm_close(self.tab_widget.widget(i)):
                event.ignore()
                return
        event.accept()

    def save_file(self):
        """Salva a aba atual, pedindo um caminho se ela ainda não tiver um."""
        current_tab = self.get_current_tab()
        file_path = self.file_paths.get(current_tab)
        if file_path:
            return self.write_tab(current_tab, file_path)
        return self.save_as()

    def save_as(self):
        """Salva a aba atual no caminho escolhido pelo usuário."""
        current_tab = self.get_current_tab()
        filters = ["Arquivos de Texto (*.txt)", "Markdown (*.md)", "Todos os Arquivos (*)"]
        if has_formatting(current_tab.document()):
            filters.insert(0, filters.pop(1))
        file_path, _ = QFileDialog.getSaveFileName(self, "Salvar Como", "", ";;".join(filters))
        if file_path:
            return self.write_tab(current_tab, file_path)
        return False

    def write_tab(self, tab, file_path):
        """Salva a aba, avisando antes se a formatação pedir Markdown ou for perdida."""
        document = tab.document()
        formatted = has_formatting(document)
        unsupported = has_unsupported_formatting(document)
        markdown = is_markdown_path(file_path)

        if formatted and not markdown:
            target = os.path.splitext(file_path)[0] + ".md"
            answer = self.ask_markdown(target, unsupported, allow_plain=True)
            if answer == QMessageBox.Cancel:
                return False
            if answer == QMessageBox.Yes:
                if os.path.exists(target) and not self.confirm_overwrite(target):
                    return False
                file_path, markdown = target, True
        elif markdown and unsupported:
            if self.ask_markdown(file_path, True, allow_plain=False) != QMessageBox.Yes:
                return False

        use_markdown = markdown and (formatted or tab in self.markdown_tabs)
        try:
            self.write_content(tab, file_path, use_markdown)
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Não foi possível salvar o arquivo: {e}")
            return False

        self.file_paths[tab] = file_path
        if use_markdown:
            self.markdown_tabs.add(tab)
        else:
            self.markdown_tabs.discard(tab)
        self.tab_widget.setTabText(self.tab_widget.indexOf(tab), os.path.basename(file_path))
        document.setModified(False)
        self.status_label.setText("Salvo")
        return True

    def write_content(self, tab, file_path, use_markdown):
        """Grava o conteúdo da aba como Markdown ou texto puro."""
        content = tab.toMarkdown() if use_markdown else tab.toPlainText()
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(content)

    def ask_markdown(self, target, unsupported, allow_plain):
        """Avisa que o salvamento usará Markdown e retorna a opção escolhida."""
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Salvar com formatação")
        msg_box.setIcon(QMessageBox.Warning)
        text = f"O texto tem formatação e será salvo em Markdown como '{os.path.basename(target)}'."
        if unsupported:
            text += "\n\nCores, fontes e tamanhos não são preservados em Markdown."
        msg_box.setText(text)
        buttons = QMessageBox.Yes | QMessageBox.Cancel
        if allow_plain:
            buttons |= QMessageBox.No
        msg_box.setStandardButtons(buttons)
        msg_box.button(QMessageBox.Yes).setText("Salvar como .md")
        msg_box.button(QMessageBox.Cancel).setText("Cancelar")
        if allow_plain:
            msg_box.button(QMessageBox.No).setText("Salvar só o texto")
        msg_box.setDefaultButton(QMessageBox.Yes)
        return msg_box.exec()

    def confirm_overwrite(self, path):
        """Pergunta se um arquivo existente pode ser substituído."""
        answer = QMessageBox.question(
            self, "Substituir arquivo", f"'{os.path.basename(path)}' já existe. Substituir?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        return answer == QMessageBox.Yes


    # métodos de edição(Editar)
    def undo(self):
        """Desfaz a última alteração da aba atual."""
        current_tab = self.get_current_tab()
        current_tab.undo()

    def redo(self):
        """Refaz a alteração desfeita na aba atual."""
        current_tab = self.get_current_tab()
        current_tab.redo()

    # métodos de formatação(Formatação)
    def toggle_auto_save(self):
        """Liga ou desliga o salvamento automático."""
        self.auto_save_enabled = not self.auto_save_enabled
        if self.auto_save_enabled:
            self.status_label.setText("Auto-save ativo")
            self.toggle_auto_save_button.setText("Desativar Auto-save")
        else:
            self.status_label.setText("Auto-save desativado")
            self.toggle_auto_save_button.setText("Ativar Auto-save")

    def init_auto_save(self):
        """Inicia o temporizador do salvamento automático."""
        self.auto_save_timer = QTimer(self)
        self.auto_save_timer.timeout.connect(self.auto_save)
        self.auto_save_timer.start(60000)  # 60 segundos

    def auto_save(self):
        """Salva as abas alteradas que já têm arquivo, sem abrir diálogos de formatação."""
        if not self.auto_save_enabled:
            return

        for i in range(self.tab_widget.count()):
            text_edit = self.tab_widget.widget(i)
            file_path = self.file_paths.get(text_edit)
            document = text_edit.document()
            if file_path and document.isModified():
                markdown = is_markdown_path(file_path)
                formatted = has_formatting(document)
                use_markdown = markdown and (formatted or text_edit in self.markdown_tabs)
                try:
                    self.write_content(text_edit, file_path, use_markdown)
                except Exception as e:
                    QMessageBox.critical(self, "Erro", f"Erro ao salvar automaticamente: {e}")
                    continue
                # Se algo da formatação ficou de fora, a aba continua pendente
                lost = has_unsupported_formatting(document) if use_markdown else formatted
                if not lost:
                    document.setModified(False)

    def toggle_bold(self):
        """Alterna o negrito da seleção."""
        current_tab = self.get_current_tab()
        formatador = Formatador(current_tab)
        formatador.toggle_bold()

    def toggle_italic(self):
        """Alterna o itálico da seleção."""
        current_tab = self.get_current_tab()
        formatador = Formatador(current_tab)
        formatador.toggle_italic()

    def toggle_underline(self):
        """Alterna o sublinhado da seleção."""
        current_tab = self.get_current_tab()
        formatador = Formatador(current_tab)
        formatador.toggle_underline()

    def increase_font_size(self):
        """Aumenta a fonte da seleção."""
        current_tab = self.get_current_tab()
        formatador = Formatador(current_tab)
        formatador.increase_font_size()

    def decrease_font_size(self):
        """Diminui a fonte da seleção."""
        current_tab = self.get_current_tab()
        formatador = Formatador(current_tab)
        formatador.decrease_font_size()

    def change_text_color(self):
        """Muda a cor do texto."""
        current_tab = self.get_current_tab()
        formatador = Formatador(current_tab)
        formatador.change_text_color()

    def reset_formatting(self):
        """Remove a formatação do documento."""
        current_tab = self.get_current_tab()
        formatador = Formatador(current_tab)
        formatador.reset_formatting()

    def change_font(self, font_family):
        """Muda a família da fonte."""
        current_tab = self.get_current_tab()
        formatador = Formatador(current_tab)
        formatador.change_font_family(font_family)

    # Métodos de utilidade de texto(Ferramentas)
    def check_spelling(self):
        """Destaca as palavras com possível erro de ortografia."""
        current_tab = self.get_current_tab()
        ferramentas = FerramentasTexto(current_tab)
        ferramentas.check_spelling()

    def search_and_replace(self):
        """Abre o diálogo de pesquisa e substituição."""
        current_tab = self.get_current_tab()
        ferramentas = FerramentasTexto(current_tab)
        ferramentas.search_and_replace()

    def check_for_updates(self):
        """Verifica atualizações e mostra um erro se a verificação falhar."""
        try:
            check_for_updates()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao verificar atualizações: {e}")
