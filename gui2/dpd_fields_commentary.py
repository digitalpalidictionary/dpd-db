import flet as ft

from db.models import BoldDefinition
from gui2.dpd_fields_classes import DpdTextField
from gui2.dpd_fields_functions import clean_lemma_1
from tools.example_cleaning import clean_commentary
from gui2.example_stash_manager import ExampleStashManager
from gui2.flet_functions import process_bold_tags
from gui2.toolkit import ToolKit
from gui2.ui_utils import compact_button_style, field_border, request_focus, set_error
from tools.bold_definitions_search import BoldDefinitionsSearchManager
from tools.clean_sentence import split_pali_sentence_into_words
from tools.speech_marks import SpeechMarkManager

MAX_SEARCH_RESULTS = 100


class DpdCommentaryField(ft.Column):
    def __init__(
        self,
        ui,
        field_name,
        dpd_fields,
        toolkit: ToolKit,
        on_focus=None,
        on_change=None,
        on_submit=None,
        on_blur=None,
    ):
        super().__init__(
            width=1200,
            expand=True,
        )

        from gui2.dpd_fields import DpdFields
        from gui2.pass1_add_view import Pass1AddView
        from gui2.pass2_add_view import Pass2AddView

        self.ui: Pass2AddView | Pass1AddView = ui
        self.field_name = field_name
        self.dpd_fields: DpdFields = dpd_fields
        self.toolkit: ToolKit = toolkit
        self.speech_marks_manager: SpeechMarkManager = self.toolkit.speech_marks_manager
        self.speech_marks_dict = self.speech_marks_manager.get_speech_marks()
        self.stash_manager = ExampleStashManager(
            self.toolkit, self.toolkit.paths.commentary_stash_json_path
        )

        self._external_on_blur = on_blur
        self.commentary_field = DpdTextField(
            name=field_name,
            multiline=True,
            on_focus=on_focus,
            on_change=self.clean_text,
            on_submit=on_submit,
            on_blur=self._handle_field_blur,
        )

        # --- Controls for Toggle Visibility ---
        self.search_field_1 = ft.TextField(
            "",
            border=field_border(),
            width=200,
            on_focus=self._search_field_1_focus,
            on_submit=self.click_commentary_search,
            label="search for",
            label_style=ft.TextStyle(color=ft.Colors.GREY_700, size=10),
        )
        self.search_field_2 = ft.TextField(
            "",
            border=field_border(),
            width=200,
            on_submit=self.click_commentary_search,
            hint_text="which contains",
            hint_style=ft.TextStyle(color=ft.Colors.GREY_700, size=10),
        )

        # Toggle Button
        self._toggle_tools_button = ft.IconButton(
            icon=ft.Icons.VISIBILITY_OFF_OUTLINED,
            tooltip="Show Search Tools",
            on_click=self._toggle_tools_visibility,
            icon_color=ft.Colors.BLUE_GREY_300,
        )

        # Search row (initially hidden)
        self._search_row = ft.Row(
            [
                self.search_field_1,
                self.search_field_2,
                ft.Button(
                    "Clear",
                    on_click=self.click_commentary_clear,
                    style=compact_button_style(),
                ),
                ft.Button(
                    "Last",
                    on_click=self._click_last_commentary,
                    on_blur=self._handle_last_control_blur,
                    style=compact_button_style(),
                ),
            ],
            spacing=0,
            visible=False,  # Initially hidden
            wrap=True,
        )

        self.controls = [
            self.commentary_field,
        ]
        self.controls.append(
            ft.Row([self._toggle_tools_button])
        )  # Add toggle button row
        self.controls.append(self._search_row)  # Add hidden search row
        self.spacing = 0  # Keep spacing tight
        self.commentary_list: list[BoldDefinition] = []
        self.commentary_list_index: str = ""

    @property
    def value(self):
        return self.commentary_field.value

    @property
    def field(self):
        return self.commentary_field

    @value.setter
    def value(self, value):
        self.commentary_field.value = value

    @property
    def error_text(self):
        """Gets the error text from the internal commentary field."""
        return self.commentary_field.error_text

    @error_text.setter
    def error_text(self, value):
        """Sets the error text on the internal commentary field and updates it."""
        self.commentary_field.error_text = value
        self.commentary_field.update()  # Important: Update the specific field

    # --- Toggle Visibility Handling ---

    def _toggle_tools_visibility(self, e: ft.ControlEvent):
        """Toggles the visibility of the search row."""

        invisible = not self._search_row.visible  # Check current state
        self._search_row.visible = invisible

        # Update button icon and tooltip
        if invisible:
            self._toggle_tools_button.icon = ft.Icons.VISIBILITY_OUTLINED
            self._toggle_tools_button.tooltip = "Hide Search Tools"
            request_focus(self.search_field_1)
        else:
            self._toggle_tools_button.icon = ft.Icons.VISIBILITY_OFF_OUTLINED
            self._toggle_tools_button.tooltip = "Show Search Tools"

            request_focus(self.commentary_field)

        self.page.update()

    def _handle_last_control_blur(self, e: ft.ControlEvent):
        """Hides the tools if they are visible when the last control loses focus."""
        if self._search_row.visible:
            self._toggle_tools_visibility(None)

        # handle hyphenations and apostrophes
        if self.commentary_field.value and (
            "'" in self.commentary_field.value or "-" in self.commentary_field.value
        ):
            self.handle_hyphens_and_apostrophes(self.commentary_field.value)

    def handle_hyphens_and_apostrophes(self, text):
        text_list: list[str] = split_pali_sentence_into_words(text)
        for word in text_list:
            if "-" in word or "'" in word:
                clean_word = word.replace("-", "").replace("'", "")
                if clean_word:
                    self.speech_marks_manager.update_variants(clean_word, word)

    def _search_field_1_focus(self, e: ft.ControlEvent) -> None:
        """Auto-fill search_field_1 with cleaned lemma_1[:-1] on first focus."""
        if (
            not self.dpd_fields.flags.commentary_search_done
            and not self.search_field_1.value
        ):
            lemma_1 = self.dpd_fields.get_field("lemma_1").value
            if lemma_1:
                lemma_clean = clean_lemma_1(lemma_1)[:-1]
                self.search_field_1.value = lemma_clean
                self.dpd_fields.flags.commentary_search_done = True
                self.page.update()

    def click_commentary_search(self, e: ft.ControlEvent):
        if (
            not self.search_field_1.value
            and not self.dpd_fields.flags.commentary_search_done
        ):
            lemma_1 = self.dpd_fields.get_field("lemma_1").value
            if lemma_1:
                lemma_clean = clean_lemma_1(lemma_1)[:-1]
                self.search_field_1.value = lemma_clean
                self.dpd_fields.flags.commentary_search_done = True

        set_error(self.search_field_1, None)

        commentary_searcher = BoldDefinitionsSearchManager()
        if (
            self.search_field_1.value is not None
            and self.search_field_2.value is not None
        ):
            self.commentary_list = commentary_searcher.search(
                self.search_field_1.value,
                self.search_field_2.value,
                limit=MAX_SEARCH_RESULTS + 1,
            )
            self.commentary_truncated = len(self.commentary_list) > MAX_SEARCH_RESULTS
            self.commentary_list = self.commentary_list[:MAX_SEARCH_RESULTS]

            if self.commentary_list:
                self.choose_commentary()
            else:
                set_error(self.search_field_1, "not found")
                if self.commentary_field.value == "":
                    self.commentary_field.value = "-"
                    request_focus(self.commentary_field)
                else:
                    request_focus(self.search_field_1)
                self.page.update()

    def choose_commentary(self):
        if not self.commentary_list:
            return

        self.checked_items = []
        example_list = []

        if getattr(self, "commentary_truncated", False):
            example_list.append(
                ft.Text(
                    f"Showing first {MAX_SEARCH_RESULTS} results — "
                    "refine your search to narrow it down.",
                    size=12,
                    color=ft.Colors.AMBER,
                )
            )

        for counter, i in enumerate(self.commentary_list):
            example_list.append(
                ft.Column(
                    [
                        ft.Row(
                            controls=[
                                ft.Checkbox(
                                    width=30,
                                    value=False,
                                    data=counter,
                                    on_change=self.update_checked_items,
                                ),
                                ft.Text(f"{counter + 1!s}"),
                            ],
                        ),
                        ft.Row(
                            [
                                ft.Text(
                                    "",
                                    spans=process_bold_tags(
                                        f"({i.ref_code.strip()}) {i.commentary.strip()}"
                                    ),
                                    expand=True,
                                    selectable=True,
                                )
                            ]
                        ),
                        ft.Row(
                            [
                                ft.Text(
                                    f"{i.nikaya}, {i.book}, {i.title}, {i.subhead}",
                                    size=10,
                                    color=ft.Colors.GREY_500,
                                    selectable=True,
                                )
                            ]
                        ),
                    ]
                )
            )

        self.choose_example_dialog = ft.AlertDialog(
            modal=True,
            content=ft.Column(
                controls=example_list,
                expand=True,
                scroll=ft.ScrollMode.AUTO,
            ),
            alignment=ft.Alignment.CENTER,
            title_padding=ft.Padding.all(25),
            actions=[
                ft.TextButton("OK", on_click=self.click_choose_example_ok),
                ft.TextButton("Cancel", on_click=self.click_choose_example_cancel),
            ],
        )

        self.page.show_dialog(self.choose_example_dialog)
        self.page.update()

    def update_checked_items(self, e):
        """Track checked/unchecked items"""
        checkbox_value = e.control.value
        item_index = e.control.data
        if checkbox_value and item_index not in self.checked_items:
            self.checked_items.append(item_index)
        elif not checkbox_value and item_index in self.checked_items:
            self.checked_items.remove(item_index)

    def click_choose_example_cancel(self, e: ft.ControlEvent):
        self.choose_example_dialog.open = False
        self.commentary_field.value = "-"
        request_focus(self.commentary_field)
        self.page.update()

    def click_choose_example_ok(self, e: ft.ControlEvent):
        self.choose_example_dialog.open = False
        self.page.update()

        commentary_list_reduced: list[BoldDefinition] = [
            self.commentary_list[i] for i in self.checked_items
        ]

        commentary_compiled = "\n".join(
            [f"({i.ref_code}) {i.commentary}" for i in commentary_list_reduced]
        )
        commentary_clean = clean_commentary(
            commentary_compiled,
            self.speech_marks_manager,
        )

        self.commentary_field.value = commentary_clean
        request_focus(self.commentary_field)
        self.page.update()

    def click_commentary_clear(self, e: ft.ControlEvent):
        self.commentary_field.value = ""
        self.page.update()

    def _handle_field_blur(self, e: ft.ControlEvent):
        """Save the current commentary value on blur, then run any external on_blur."""
        if self.commentary_field.value:
            self.stash_manager.last_commentary = self.commentary_field.value
        if self._external_on_blur:
            self._external_on_blur(e)

    def _click_last_commentary(self, e: ft.ControlEvent):
        """Restore the last saved commentary value."""
        if last_commentary := self.stash_manager.last_commentary:
            self.commentary_field.value = last_commentary
            self.page.update()

    def clean_text(self, e: ft.ControlEvent):
        self.commentary_field.value = (
            e.control.value.replace(
                " ...",
                "…",
            )
            .replace(
                "...",
                "…",
            )
            .replace(
                " …",
                "…",
            )
        )
        self.page.update()
