"""noteX — Aplicativo multiplataforma de anotações em Flet com persistência SQLite."""

from __future__ import annotations

import flet as ft

from storage import Note, NoteStore

Colors = getattr(ft, "Colors", getattr(ft, "colors", None))
Icons = getattr(ft, "Icons", getattr(ft, "icons", None))


def main(page: ft.Page) -> None:
    page.title = "noteX — Minhas Notas"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 20

    store = NoteStore("notex.db")
    if not store.list_notes():
        store.create_note(
            title="Bem-vindo ao noteX",
            content="Crie, edite, filtre por tag e pesquise suas notas com persistência em SQLite.",
            tag="Geral",
        )

    search_field = ft.TextField(
        label="Buscar notas",
        prefix_icon=Icons.SEARCH if Icons else None,
        expand=True,
    )
    tag_filter = ft.Dropdown(
        label="Tag",
        value="Todas",
        width=180,
        options=[ft.dropdown.Option("Todas")],
    )
    notes_grid = ft.ResponsiveRow(columns=12, spacing=12, run_spacing=12)
    status_text = ft.Text("", size=12, color=Colors.GREY_400 if Colors else None)

    def refresh_tags() -> None:
        tags = ["Todas", *store.list_tags()]
        current = tag_filter.value if tag_filter.value in tags else "Todas"
        tag_filter.options = [ft.dropdown.Option(t) for t in tags]
        tag_filter.value = current

    def open_note_dialog(note: Note | None = None) -> None:
        title_input = ft.TextField(
            label="Título",
            value=note.title if note else "",
            autofocus=True,
        )
        tag_input = ft.TextField(
            label="Tag",
            value=note.tag if note else "Geral",
        )
        content_input = ft.TextField(
            label="Conteúdo",
            value=note.content if note else "",
            multiline=True,
            min_lines=4,
            max_lines=8,
        )
        error_label = ft.Text("", color=Colors.RED_400 if Colors else None)

        def close_dialog(_=None) -> None:
            dialog.open = False
            page.update()

        def save_note(_=None) -> None:
            try:
                if note is None:
                    store.create_note(
                        title=title_input.value or "",
                        content=content_input.value or "",
                        tag=tag_input.value or "Geral",
                    )
                else:
                    store.update_note(
                        note_id=note.id,
                        title=title_input.value or "",
                        content=content_input.value or "",
                        tag=tag_input.value or "Geral",
                    )
                dialog.open = False
                render_notes()
            except ValueError as exc:
                error_label.value = str(exc)
                page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar Nota" if note else "Nova Nota"),
            content=ft.Column(
                tight=True,
                width=420,
                controls=[title_input, tag_input, content_input, error_label],
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=close_dialog),
                ft.ElevatedButton("Salvar", on_click=save_note),
            ],
        )
        page.overlay.append(dialog)
        dialog.open = True
        page.update()

    def delete_note(note_id: int) -> None:
        store.delete_note(note_id)
        render_notes()

    def build_note_card(note: Note) -> ft.Container:
        return ft.Container(
            col={"xs": 12, "sm": 6, "md": 4},
            bgcolor=Colors.INDIGO_700 if Colors else "#3949AB",
            padding=16,
            border_radius=12,
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Container(
                                padding=ft.padding.symmetric(horizontal=8, vertical=2),
                                border_radius=8,
                                bgcolor=Colors.INDIGO_900 if Colors else "#1A237E",
                                content=ft.Text(note.tag, size=11),
                            ),
                            ft.Row(
                                spacing=0,
                                controls=[
                                    ft.IconButton(
                                        icon=Icons.EDIT if Icons else "edit",
                                        tooltip="Editar",
                                        on_click=lambda _, n=note: open_note_dialog(n),
                                    ),
                                    ft.IconButton(
                                        icon=Icons.DELETE if Icons else "delete",
                                        tooltip="Excluir",
                                        on_click=lambda _, nid=note.id: delete_note(nid),
                                    ),
                                ],
                            ),
                        ],
                    ),
                    ft.Text(
                        value=note.title,
                        weight=ft.FontWeight.BOLD,
                        size=18,
                        max_lines=2,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                    ft.Text(
                        value=note.content or "(Sem conteúdo)",
                        size=13,
                        max_lines=4,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                    ft.Text(value=f"Atualizada: {note.updated_at}", size=11),
                ],
            ),
        )

    def render_notes(_=None) -> None:
        refresh_tags()
        notes = store.search_notes(
            query=search_field.value or "",
            tag=tag_filter.value,
        )
        notes_grid.controls = [build_note_card(n) for n in notes]
        status_text.value = f"{len(notes)} nota(s) exibida(s)"
        page.update()

    def toggle_theme(_) -> None:
        page.theme_mode = (
            ft.ThemeMode.LIGHT
            if page.theme_mode == ft.ThemeMode.DARK
            else ft.ThemeMode.DARK
        )
        page.update()

    search_field.on_change = render_notes
    tag_filter.on_change = render_notes

    header = ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        controls=[
            ft.Text("noteX", size=34, weight=ft.FontWeight.BOLD),
            ft.IconButton(
                icon=Icons.BRIGHTNESS_6 if Icons else "brightness_6",
                tooltip="Alternar tema claro/escuro",
                on_click=toggle_theme,
            ),
        ],
    )

    filters_row = ft.Row(controls=[search_field, tag_filter])

    page.floating_action_button = ft.FloatingActionButton(
        icon=Icons.ADD if Icons else "add",
        shape=ft.CircleBorder(),
        tooltip="Adicionar uma nota",
        bgcolor=Colors.INDIGO if Colors else "#3F51B5",
        on_click=lambda _: open_note_dialog(None),
    )

    page.add(
        ft.Column(
            expand=True,
            spacing=16,
            controls=[
                header,
                filters_row,
                status_text,
                ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, controls=[notes_grid]),
            ],
        )
    )
    render_notes()


if __name__ == "__main__":
    ft.app(target=main)
