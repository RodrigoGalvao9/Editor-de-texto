import pytest
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QFileDialog, QMessageBox

from App.paginaInicial import NotePad


@pytest.fixture
def editor(qtbot, monkeypatch):
    window = NotePad()
    yield window
    # Evita que um diálogo trave o encerramento do teste
    monkeypatch.setattr(window, "ask_save", lambda name: QMessageBox.Discard)
    window.close()


def type_text(editor, text="rascunho"):
    tab = editor.get_current_tab()
    tab.insertPlainText(text)
    return tab


def answer(monkeypatch, editor, button):
    monkeypatch.setattr(editor, "ask_save", lambda name: button)


@pytest.mark.parametrize("button, remaining", [
    (QMessageBox.Cancel, 1),
    (QMessageBox.Discard, 0),
])
def test_close_unsaved_tab_asks_first(editor, monkeypatch, button, remaining):
    type_text(editor)
    answer(monkeypatch, editor, button)
    editor.close_tab()
    assert editor.tab_widget.count() == remaining


def test_cancel_save_dialog_keeps_tab(editor, monkeypatch):
    tab = type_text(editor)
    answer(monkeypatch, editor, QMessageBox.Save)
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **k: ("", ""))
    editor.close_tab()
    assert editor.tab_widget.count() == 1
    assert tab.toPlainText() == "rascunho"


def test_failed_save_keeps_tab(editor, monkeypatch, tmp_path):
    tab = type_text(editor)
    editor.file_paths[tab] = str(tmp_path / "nao-existe" / "a.txt")
    answer(monkeypatch, editor, QMessageBox.Save)
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: None)
    editor.close_tab()
    assert editor.tab_widget.count() == 1


def test_saved_tab_closes_without_asking(editor, monkeypatch, tmp_path):
    tab = type_text(editor)
    editor.file_paths[tab] = str(tmp_path / "a.txt")
    editor.save_file()
    monkeypatch.setattr(editor, "ask_save", lambda name: pytest.fail("não deveria perguntar"))
    editor.close_tab()
    assert editor.tab_widget.count() == 0


def test_window_close_can_be_cancelled(editor, monkeypatch):
    type_text(editor)
    answer(monkeypatch, editor, QMessageBox.Cancel)
    event = QCloseEvent()
    editor.closeEvent(event)
    assert not event.isAccepted()


def test_open_file_keeps_unsaved_text(editor, monkeypatch, tmp_path):
    draft = type_text(editor)
    path = tmp_path / "b.txt"
    path.write_text("do arquivo", encoding="utf-8")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: (str(path), ""))
    editor.open_file()
    assert draft.toPlainText() == "rascunho"
    assert editor.get_current_tab().toPlainText() == "do arquivo"


def test_spell_check_does_not_mark_as_changed(editor):
    tab = editor.get_current_tab()
    tab.setPlainText("palavrra errada")
    editor.check_spelling()
    assert not tab.document().isModified()


def test_spell_check_keeps_formatting(editor):
    tab = type_text(editor, "palavrra")
    tab.selectAll()
    editor.toggle_bold()
    editor.check_spelling()
    assert "**palavrra**" in tab.toMarkdown()
    assert tab.extraSelections()


def test_open_non_utf8_file_shows_error(editor, monkeypatch, tmp_path):
    path = tmp_path / "latin1.txt"
    path.write_bytes("ação".encode("latin-1"))
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: (str(path), ""))
    errors = []
    monkeypatch.setattr(QMessageBox, "critical", lambda *a, **k: errors.append(a))
    editor.open_file()
    assert errors
    assert editor.get_current_tab().toPlainText() == ""
