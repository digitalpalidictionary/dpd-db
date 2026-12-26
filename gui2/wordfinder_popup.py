# -*- coding: utf-8 -*-
import flet as ft
from gui2.ui_utils import field_border, request_focus

from tools.printer import printer as pr


class WordFinderPopup:
    def __init__(self, toolkit):
        from gui2.toolkit import ToolKit

        self.toolkit: ToolKit = toolkit
        self.page: ft.Page = toolkit.page
        self.wordfinder = toolkit.wordfinder_manager

        # UI elements - adapted from WordFinderWidget
        self.search_field = ft.TextField(
            autofocus=True,
            label="Wordfinder",
            label_style=ft.TextStyle(color=ft.Colors.WHITE, size=10),
            width=500,
            on_submit=self._handle_search,
            border=field_border(),
            bgcolor=ft.Colors.GREY_900,  # Darker field background
        )

        self.search_button = ft.Button(
            content="Search",
            on_click=self._handle_search,
        )

        self.clear_button = ft.Button(
            content="Clear",
            on_click=self._handle_clear,
        )

        self.search_type_dropdown = ft.Dropdown(
            options=[
                ft.dropdown.Option("EXACT"),
                ft.dropdown.Option("STARTS_WITH"),
                ft.dropdown.Option("CONTAINS"),
                ft.dropdown.Option("REGEX"),
            ],
            value="STARTS_WITH",  # Default
            label="Search Type",
            label_style=ft.TextStyle(color=ft.Colors.WHITE, size=10),
            width=300,
            border=field_border(),
        )

        self.results_container = ft.Container(
            content=ft.Column([], scroll=ft.ScrollMode.AUTO),
            visible=False,
            padding=10,
            border_radius=20,
            width=1350,
            height=1000,  # Reduced to ensure it fits within screen bounds
            expand=True,
            expand_loose=True,
            bgcolor=ft.Colors.GREY_900,  # Darker background for results
        )

        self.dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Word Finder", size=14, color=ft.Colors.WHITE),
            bgcolor=ft.Colors.GREY_900,  # Darker background
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                self.search_field,
                                self.search_button,
                                self.clear_button,
                                self.search_type_dropdown,
                            ],
                            wrap=True,
                            spacing=10,
                        ),
                        self.results_container,
                    ],
                ),
                width=1375,  # Same width as main window
                height=1280,  # Full screen height
                bgcolor=ft.Colors.GREY_900,  # Darker background for content
            ),
            actions=[
                ft.TextButton("Close", on_click=self._handle_close),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

    def _handle_search(self, e: ft.ControlEvent) -> None:
        word = (self.search_field.value or "").strip()
        search_type = self.search_type_dropdown.value
        if not word:
            self._show_error("Please enter a word to search.")
            return

        try:
            self.wordfinder.search_for(word, search_type, printer=False)
            results = (
                self.wordfinder.search_results
            )  # Get raw results to format manually
            if results:
                # Create DataTable with headers and data rows
                total_words = sum(freq for book, word, freq in results)
                # Create DataTable with headers and data rows
                data_rows = [
                    ft.DataRow(
                        cells=[
                            ft.DataCell(
                                ft.Text(
                                    book,
                                    color=ft.Colors.WHITE,
                                    selectable=True,
                                )
                            ),
                            ft.DataCell(
                                ft.Text(
                                    word,
                                    color=ft.Colors.WHITE,
                                    selectable=True,
                                ),
                            ),
                            ft.DataCell(
                                ft.Text(
                                    str(freq),
                                    color=ft.Colors.WHITE,
                                    selectable=True,
                                ),
                            ),
                        ],
                    )
                    for book, word, freq in results
                ]

                # Add the total row
                data_rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(
                                ft.Text(
                                    "Total words found:",
                                    color=ft.Colors.WHITE,
                                    weight=ft.FontWeight.BOLD,
                                    selectable=True,
                                )
                            ),
                            ft.DataCell(
                                ft.Text("", selectable=True)
                            ),  # Empty cell for alignment
                            ft.DataCell(
                                ft.Text(
                                    str(total_words),
                                    color=ft.Colors.WHITE,
                                    weight=ft.FontWeight.BOLD,
                                    selectable=True,
                                )
                            ),
                        ],
                    )
                )

                data_table = ft.DataTable(
                    border=ft.Border.all(1, ft.Colors.BLUE_200),
                    border_radius=10,
                    data_row_color={ft.ControlState.HOVERED: ft.Colors.GREY_700},
                    column_spacing=10,
                    columns=[
                        ft.DataColumn(ft.Text("Book", color=ft.Colors.WHITE)),
                        ft.DataColumn(ft.Text("Word", color=ft.Colors.WHITE)),
                        ft.DataColumn(ft.Text("Freq", color=ft.Colors.WHITE)),
                    ],
                    rows=data_rows,  # Use the modified data_rows
                )

                self.results_container.content = ft.Column(
                    [data_table],  # Only data_table here, as total is inside it
                    scroll=ft.ScrollMode.AUTO,
                )
                self.results_container.visible = True
                self.dialog.update()
            else:
                self._show_error("No results found.")
        except Exception as ex:
            pr.red(f"Wordfinder search error in popup: {ex}")
            self._show_error(f"Search error: {str(ex)}")

    def _handle_clear(self, e: ft.ControlEvent | None) -> None:
        self.results_container.visible = False
        self.results_container.content = ft.Column(
            [],
            scroll=ft.ScrollMode.AUTO,
        )
        self.search_field.value = ""
        self.dialog.update()

    def _handle_close(self, e: ft.ControlEvent | None) -> None:
        self.dialog.open = False
        self.page.update()

    def _show_error(self, message: str) -> None:
        self.results_container.content = ft.Column(
            [
                ft.Text(
                    message,
                    color=ft.Colors.RED,
                )
            ],
            scroll=ft.ScrollMode.AUTO,
        )
        self.results_container.visible = True
        self.dialog.update()

    def open_popup(self, lemma: str = "") -> None:
        # show_dialog raises on any dialog still on Flet's stack, and a closed
        # dialog stays there until Flutter reports the dismiss, which did not
        # arrive for this popup in testing. A second Ctrl+F while open
        # just refocuses; after a close the stale entry is dropped first.
        dialogs = self.page._dialogs.controls
        if self.dialog in dialogs:
            if self.dialog.open:
                request_focus(self.search_field)
                return
            dialogs.remove(self.dialog)
        self.search_field.value = lemma
        self.results_container.visible = False
        self.results_container.content = ft.Column(
            [],
            scroll=ft.ScrollMode.AUTO,
        )
        self.page.show_dialog(self.dialog)
        self.page.update()
        request_focus(self.search_field)

    def is_dialog_open(self) -> bool:
        return self.dialog.open

    def close_dialog(self) -> None:
        if self.is_dialog_open():
            self._handle_close(None)
