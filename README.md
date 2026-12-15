# 📝 noteX (`Python-Flet`)

Aplicativo de anotações multiplataforma desenvolvido com **Python**, **Flet** e **SQLite**.

## 🚀 Funcionalidades
- ✍️ Criação, edição e exclusão completa de notas (CRUD)
- 🗂️ Organização e filtro por tags personalizadas
- 🔍 Busca instantânea em tempo real por título e conteúdo
- 💾 Persistência local em SQLite com queries parametrizadas (`storage.py`)
- 🌙 Alternância entre tema claro e escuro

## ▶️ Como executar
```bash
git clone https://github.com/Carmonaag/Python-Flet.git
cd Python-Flet
pip install -r requirements.txt
python NoteX.py
```

## 🧪 Testes
```bash
pytest -q tests/
```

## 📁 Estrutura
- `NoteX.py` — interface Flet (cards responsivos, busca, filtro por tag, diálogos e tema claro/escuro)
- `storage.py` — camada de persistência SQLite (`NoteStore`, `Note`)
- `tests/test_storage.py` — testes unitários de CRUD, validação e busca
