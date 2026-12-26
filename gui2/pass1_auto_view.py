import flet as ft

from gui2.pass1_auto_controller import Pass1AutoController
from gui2.toolkit import ToolKit
from gui2.ui_utils import field_border

LABEL_WIDTH = 250
COLUMN_WIDTH: int = 700
BUTTON_WIDTH = 250
LABEL_COLOUR = ft.Colors.GREY_500
HIGHLIGHT_COLOUR = ft.Colors.BLUE_200
TEXT_FIELD_LABEL_STYLE = ft.TextStyle(color=LABEL_COLOUR, size=10)


class Pass1AutoView(ft.Column):
    def __init__(
        self,
        page: ft.Page,
        toolkit: ToolKit,
    ) -> None:
        super().__init__(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            controls=[],
            spacing=5,
        )
        self.toolkit: ToolKit = toolkit
        self.controller = Pass1AutoController(
            self,
            toolkit,
        )

        # Define controls
        self.message_field = ft.Text(
            "",
            expand=True,
            color=ft.Colors.BLUE_200,
            selectable=True,
            max_lines=1,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
        self.book_options = [
            ft.dropdown.Option(key=item, text=item)
            for item in self.controller.pass1_books_list
        ]
        self.books_dropdown = ft.Dropdown(
            label="Book",
            label_style=TEXT_FIELD_LABEL_STYLE,
            autofocus=True,
            options=self.book_options,
            width=220,
            text_size=14,
            border=field_border(color=ft.Colors.BLUE_200),
        )
        self.ai_model_dropdown = ft.Dropdown(
            label="AI Model",
            label_style=TEXT_FIELD_LABEL_STYLE,
            autofocus=True,
            options=self._build_model_options(),
            width=220,
            text_size=14,
            border=field_border(color=ft.Colors.BLUE_200),
            menu_width=700,
        )
        self.auto_processed_count_field = ft.TextField(
            "",
            label="Counter",
            label_style=TEXT_FIELD_LABEL_STYLE,
            width=200,
            color=HIGHLIGHT_COLOUR,
            border=field_border(),
        )
        self.gd_switch = ft.Switch(
            label="GD",
            value=True,
            on_change=self.handle_gd_toggle,
        )
        self.word_in_text_field = ft.TextField(
            "",
            expand=True,
            label="Word in text",
            label_style=TEXT_FIELD_LABEL_STYLE,
            color=HIGHLIGHT_COLOUR,
            border=field_border(),
        )
        self.ai_results_field = ft.TextField(
            "",
            width=COLUMN_WIDTH,
            multiline=True,
            expand=True,
            label="Results",
            label_style=TEXT_FIELD_LABEL_STYLE,
            color=HIGHLIGHT_COLOUR,
            border=field_border(),
        )

        self.text_input_field = ft.TextField(
            multiline=True,
            min_lines=10,
            max_lines=20,
            label="Paste Pāḷi text here",
            label_style=TEXT_FIELD_LABEL_STYLE,
            border=field_border(),
            expand=True,
        )
        self.text_dialog = ft.AlertDialog(
            title=ft.Text("Process Text"),
            content=ft.Container(
                content=self.text_input_field,
                width=600,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=self.handle_text_cancel),
                ft.Button("Process", on_click=self.handle_text_submit),
            ],
        )

        self.controls.extend(
            [
                ft.Container(
                    ft.Column(
                        controls=[
                            ft.Row(
                                wrap=True,
                                controls=[
                                    self.books_dropdown,
                                    self.ai_model_dropdown,
                                    ft.IconButton(
                                        icon=ft.Icons.REFRESH,
                                        tooltip="Reload AI models",
                                        on_click=self._on_reload_models,
                                    ),
                                    ft.Button(
                                        "Unknown",
                                        on_click=self.handle_unknown_click,
                                    ),
                                    ft.Button(
                                        "Whole Book",
                                        on_click=self.handle_book_click,
                                    ),
                                    ft.Button(
                                        "Process Text",
                                        on_click=self.handle_text_button_click,
                                    ),
                                    ft.Button(
                                        "Stop",
                                        on_click=self.handle_stop_click,
                                    ),
                                    ft.Button(
                                        "Clear",
                                        on_click=self.handle_clear_click,
                                    ),
                                    self.gd_switch,
                                ],
                            ),
                            ft.Row(
                                controls=[
                                    self.word_in_text_field,
                                    self.auto_processed_count_field,
                                ],
                            ),
                            ft.Row(
                                controls=[
                                    self.message_field,
                                ],
                            ),
                            ft.Divider(),
                            ft.Row(
                                controls=[
                                    self.ai_results_field,
                                ]
                            ),
                        ]
                    ),
                    border_radius=20,
                    padding=ft.Padding(0, 10, 0, 0),
                )
            ]
        )

    def _build_model_options(self) -> list[ft.dropdown.Option]:
        return [
            ft.dropdown.Option(
                key=f"{provider}|{model_name}", text=f"{provider}: {model_name}"
            )
            for provider, model_name, _delay, _timeout in self.toolkit.ai_manager.DEFAULT_MODELS
        ]

    def _on_reload_models(self, e) -> None:
        self.toolkit.ai_manager.reload_models()
        self.ai_model_dropdown.options = self._build_model_options()
        self.ai_model_dropdown.update()

    async def handle_book_click(self, e):
        if self.books_dropdown.value:
            await self.controller.auto_process_book(self.books_dropdown.value)

    async def handle_unknown_click(self, e):
        if self.books_dropdown.value:
            await self.controller.auto_process_book(
                self.books_dropdown.value, unknown_only=True
            )

    def handle_text_button_click(self, e):
        self.text_input_field.value = ""
        self.page.show_dialog(self.text_dialog)
        self.page.update()

    def handle_text_cancel(self, e):
        self.page.pop_dialog()
        self.page.update()

    async def handle_text_submit(self, e):
        text = self.text_input_field.value
        self.page.pop_dialog()
        self.page.update()
        if text and text.strip():
            await self.controller.auto_process_text(text.strip())

    def handle_stop_click(self, e):
        self.controller.stop_flag = True
        if self.controller._run_in_progress:
            self.update_message("stopping...")

    def handle_clear_click(self, e):
        self.clear_all_fields()

    def handle_gd_toggle(self, e):
        self.controller.gd_toggle = self.gd_switch.value

    def update_message(self, message: str):
        self.message_field.value = message
        self.page.update()

    def update_ai_results(self, results: str):
        self.ai_results_field.value = results
        self.page.update()

    def update_word_in_text(self, word: str):
        self.word_in_text_field.value = word
        self.page.update()

    def update_auto_processed_count(self, count: str):
        self.auto_processed_count_field.value = str(count)
        self.page.update()

    def clear_all_fields(self):
        self.message_field.value = ""
        self.auto_processed_count_field.value = ""
        self.books_dropdown.value = ""
        self.ai_results_field.value = ""
        self.word_in_text_field.value = ""
        self.page.update()
