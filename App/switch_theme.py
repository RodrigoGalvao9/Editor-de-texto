"""Aplicação dos temas visuais (arquivos .qss)."""
# App/style/theme.py

from pathlib import Path

from PySide6.QtWidgets import QApplication


def apply_theme(theme: str):
    """Aplica o tema informado à aplicação, se o arquivo existir."""
    app = QApplication.instance()
    if not app:
        print("Erro: Nenhuma instância de QApplication foi encontrada.")
        return

    # Caminho do arquivo de estilo baseado no nome do tema
    style_path = Path(__file__).parent / "style" / f"{theme}.qss"

    if style_path.exists():
        stylesheet = style_path.read_text(encoding="utf-8")
        app.setStyleSheet(stylesheet)
        print(f"Tema aplicado: {theme}")
    else:
        print(f"Arquivo de tema '{theme}.qss' não encontrado. Nenhuma modificação foi feita.")
