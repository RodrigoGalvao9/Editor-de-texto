import os
from PySide6.QtWidgets import QApplication
from App.paginaInicial import NotePad
import App.update_utils as update_utils
import sys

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
