"""Verificação, download e execução de atualizações publicadas no GitHub."""
import hashlib
import os
import platform
import subprocess
import sys
import tempfile
import webbrowser
from pathlib import Path

import requests
from packaging import version
from PySide6.QtWidgets import QApplication, QMessageBox


def get_local_version():
    """Lê a versão gravada no build, ou "0.0.0" se não houver."""
    version_file = Path(__file__).parent / "version.txt"
    if version_file.exists():
        return version_file.read_text().strip()
    return "0.0.0"

REPO = "RodrigoGalvao9/Editor-de-texto"
CHECKSUMS_NAME = "SHA256SUMS"

def get_asset_name():
    """Retorna o nome do executável da release para o sistema atual."""
    system = platform.system().lower()
    if system == "windows":
        return "BlocoDeNotas.exe"
    if system == "linux":
        return "BlocoDeNotas"
    raise RuntimeError("Sistema operacional não suportado")

def notify(message):
    """Mostra o aviso na tela, pois o executável não tem console."""
    print(message)
    if QApplication.instance():
        QMessageBox.warning(None, "Atualização", message)

def get_expected_hash(assets, asset_name):
    """Retorna o SHA-256 publicado na release para o arquivo, ou None se não houver."""
    for asset in assets:
        if asset["name"] == CHECKSUMS_NAME:
            response = requests.get(asset["browser_download_url"], timeout=10)
            response.raise_for_status()
            # Formato do sha256sum: "<hash>  <arquivo>" (ou "<hash> *<arquivo>")
            for line in response.text.splitlines():
                parts = line.split()
                if len(parts) == 2 and parts[1].lstrip("*") == asset_name:
                    return parts[0].lower()
    return None

def check_for_updates(auto_download=True):
    """Compara com a última release e baixa a versão nova, se houver."""
    local_version = get_local_version()
    print(f"Versão atual: {local_version}")

    url = f"https://api.github.com/repos/{REPO}/releases/latest"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        latest_version = str(data["tag_name"]).lstrip("v")
        asset_name = get_asset_name()

        if version.parse(latest_version) > version.parse(local_version):
            print(f"Nova versão disponível: {latest_version}")

            asset_url = None
            for asset in data["assets"]:
                if asset["name"] == asset_name:
                    asset_url = asset["browser_download_url"]
                    break

            expected_hash = None
            if asset_url and auto_download:
                expected_hash = get_expected_hash(data["assets"], asset_name)

            if expected_hash:
                download_and_replace(asset_url, asset_name, expected_hash)
            else:
                webbrowser.open(data["html_url"])
        else:
            print("Você já está usando a versão mais recente.")
    # rede, resposta inesperada ou versão inválida, disco e sistema não suportado
    except (requests.RequestException, ValueError, KeyError, TypeError,
            OSError, RuntimeError, webbrowser.Error) as e:
        print(f"Erro ao verificar atualizações: {e}")

def download_and_replace(url, asset_name, expected_hash):
    """Baixa o executável, confere o SHA-256 e inicia a nova versão."""
    print("Baixando atualização...")
    # Diretório novo e exclusivo, para que o caminho do executável não seja previsível
    local_path = os.path.join(tempfile.mkdtemp(prefix="editor-update-"), asset_name)

    with requests.get(url, stream=True, timeout=30) as r:
        r.raise_for_status()
        digest = hashlib.sha256()
        with open(local_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
                digest.update(chunk)

    if digest.hexdigest() != expected_hash:
        os.remove(local_path)
        notify("Atualização recusada: o arquivo baixado não confere com o publicado. "
               "Nada foi executado.")
        return

    print(f"Atualização baixada para: {local_path}")
    print("Iniciando nova versão...")

    try:
        if platform.system().lower() != "windows":
            os.chmod(local_path, 0o700)
        # Sem "with": o editor encerra sem esperar a nova versão terminar
        subprocess.Popen([local_path])  # pylint: disable=consider-using-with
    except OSError as e:
        # Mantém o editor aberto se a nova versão não iniciar
        notify(f"Erro ao iniciar a nova versão: {e}")
        return

    sys.exit(0)
