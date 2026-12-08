"""Detecção de formatação para decidir como salvar um documento."""
from PySide6.QtGui import QFont, QTextFormat

MARKDOWN_EXTENSIONS = (".md", ".markdown")


def is_markdown_path(path):
    """Indica se o caminho tem extensão de Markdown."""
    return path.lower().endswith(MARKDOWN_EXTENSIONS)


def _fragments(document):
    block = document.begin()
    while block.isValid():
        iterator = block.begin()
        while not iterator.atEnd():
            yield block, iterator.fragment().charFormat()
            iterator += 1
        block = block.next()


def _has_unsupported(block, char_format):
    # Links e código já trazem cor ou fonte próprias, que o Markdown sabe representar
    block_format = block.blockFormat()
    if (char_format.isAnchor() or char_format.fontFixedPitch()
            or block_format.hasProperty(QTextFormat.BlockCodeFence)
            or block_format.hasProperty(QTextFormat.BlockCodeLanguage)):
        return False
    return any(char_format.hasProperty(prop) for prop in
               (QTextFormat.ForegroundBrush, QTextFormat.FontFamilies, QTextFormat.FontPointSize))


def has_unsupported_formatting(document):
    """Cores, fontes e tamanhos não existem em Markdown."""
    return any(_has_unsupported(block, fmt) for block, fmt in _fragments(document))


def has_formatting(document):
    """Indica se salvar como texto puro perderia alguma formatação."""
    return any(
        fmt.fontWeight() > QFont.Normal or fmt.fontItalic() or fmt.fontUnderline()
        or _has_unsupported(block, fmt)
        for block, fmt in _fragments(document)
    )
