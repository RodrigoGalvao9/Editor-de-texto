"""Ponto de entrada do editor de texto."""
import os
import sys

from PySide6.QtWidgets import QApplication

from App import update_utils
from App.paginaInicial import NotePad

if __name__ == "__main__":
    app = QApplication(sys.argv)
    dev_mode = os.getenv("DEV_MODE", "True").lower() == "false"

    if dev_mode:
        print("Modo de desenvolvimento ativado. Logs serão exibidos no terminal.")
    else:
        update_utils.check_for_updates()

    main_window = NotePad()
    main_window.show()
    sys.exit(app.exec())
