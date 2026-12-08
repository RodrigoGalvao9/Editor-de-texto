import pytest
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QFileDialog, QMessageBox

from App.paginaInicial import NotePad


@pytest.fixture
def editor(qtbot, monkeypatch):
    window = NotePad()
    yield window
    monkeypatch.setattr(window, "ask_save", lambda name: QMessageBox.Discard)
    window.close()


def bold_tab(editor, path):
    tab = editor.get_current_tab()
    tab.insertPlainText("importante")
    tab.selectAll()
    editor.toggle_bold()
    editor.file_paths[tab] = str(path)
    return tab


def answer(monkeypatch, editor, button):
    monkeypatch.setattr(editor, "ask_markdown", lambda *a, **k: button)


def no_question(monkeypatch, editor):
    monkeypatch.setattr(editor, "ask_markdown", lambda *a, **k: pytest.fail("não deveria perguntar"))


def test_formatted_txt_is_saved_as_markdown(editor, monkeypatch, tmp_path):
    tab = bold_tab(editor, tmp_path / "nota.txt")
    answer(monkeypatch, editor, QMessageBox.Yes)
    assert editor.save_file()
    assert "**importante**" in (tmp_path / "nota.md").read_text(encoding="utf-8")
    assert editor.file_paths[tab] == str(tmp_path / "nota.md")
    assert not (tmp_path / "nota.txt").exists()


def test_user_can_keep_plain_text(editor, monkeypatch, tmp_path):
    bold_tab(editor, tmp_path / "nota.txt")
    answer(monkeypatch, editor, QMessageBox.No)
    assert editor.save_file()
    assert (tmp_path / "nota.txt").read_text(encoding="utf-8") == "importante"


def test_cancel_writes_nothing(editor, monkeypatch, tmp_path):
    tab = bold_tab(editor, tmp_path / "nota.txt")
    answer(monkeypatch, editor, QMessageBox.Cancel)
    assert not editor.save_file()
    assert list(tmp_path.iterdir()) == []
    assert tab.document().isModified()


def test_existing_md_is_not_overwritten_without_consent(editor, monkeypatch, tmp_path):
    (tmp_path / "nota.md").write_text("antigo", encoding="utf-8")
    bold_tab(editor, tmp_path / "nota.txt")
    answer(monkeypatch, editor, QMessageBox.Yes)
    monkeypatch.setattr(editor, "confirm_overwrite", lambda path: False)
    assert not editor.save_file()
    assert (tmp_path / "nota.md").read_text(encoding="utf-8") == "antigo"


def test_markdown_round_trip_does_not_ask(editor, monkeypatch, tmp_path):
    path = tmp_path / "doc.md"
    path.write_text("# Titulo\n\n**forte** [link](http://a.com) `cod`\n\n```\nx = 1\n```\n", encoding="utf-8")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: (str(path), ""))
    no_question(monkeypatch, editor)
    editor.open_file()
    assert editor.save_file()
    saved = path.read_text(encoding="utf-8")
    for piece in ("# Titulo", "**forte**", "[link](http://a.com)", "`cod`", "x = 1"):
        assert piece in saved


def test_autosave_does_not_touch_unchanged_markdown(editor, monkeypatch, tmp_path):
    path = tmp_path / "doc.md"
    original = "linha um\nlinha dois\n"
    path.write_text(original, encoding="utf-8")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: (str(path), ""))
    editor.open_file()
    editor.auto_save()
    assert path.read_text(encoding="utf-8") == original


def test_autosave_keeps_formatted_txt_pending(editor, monkeypatch, tmp_path):
    tab = bold_tab(editor, tmp_path / "nota.txt")
    no_question(monkeypatch, editor)
    editor.auto_save()
    assert (tmp_path / "nota.txt").read_text(encoding="utf-8") == "importante"
    assert tab.document().isModified()


def test_color_in_markdown_file_warns(editor, monkeypatch, tmp_path):
    tab = editor.get_current_tab()
    tab.setTextColor(QColor("red"))
    tab.insertPlainText("cor")
    editor.file_paths[tab] = str(tmp_path / "c.md")
    asked = []
    monkeypatch.setattr(editor, "ask_markdown",
                        lambda target, unsupported, allow_plain: asked.append(unsupported) or QMessageBox.Yes)
    assert editor.save_file()
    assert asked == [True]
