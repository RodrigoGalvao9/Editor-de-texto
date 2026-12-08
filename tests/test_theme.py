from App.switch_theme import apply_theme


def test_theme_works_from_any_directory(qapp, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    qapp.setStyleSheet("")
    apply_theme("dracula")
    assert qapp.styleSheet()
