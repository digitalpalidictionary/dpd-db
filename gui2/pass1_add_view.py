import json

import flet as ft
from rich import print

from gui2.database_manager import DatabaseManager
from gui2.dpd_fields import DpdFields
from gui2.dpd_fields_lists import PASS1_FIELDS
from gui2.mixins import PopUpMixin
from gui2.pass1_auto_controller import Pass1AutoController
from gui2.toolkit import ToolKit
from gui2.ui_utils import field_border, page_of
from tools.server_mode import is_headless_server
from tools.speech_marks import SpeechMarkManager

LABEL_WIDTH = 250
BUTTON_WIDTH = 250
LABEL_COLOUR = ft.Colors.GREY_500
HIGHLIGHT_COLOUR = ft.Colors.BLUE_200
TEXT_FIELD_LABEL_STYLE = ft.TextStyle(color=LABEL_COLOUR, size=10)


class Pass1AddView(ft.Column, PopUpMixin):
    def __init__(
        self,
        page: ft.Page,
        toolkit: ToolKit,
        pass1_auto_controller: Pass1AutoController,
    ) -> None:
        # Main column: expands, does NOT scroll
        super().__init__(
            expand=True,
            controls=[],
            spacing=5,
        )
        from gui2.pass1_add_controller import Pass1AddController
        from gui2.test_manager import GuiTestManager

        PopUpMixin.__init__(self)
        self.toolkit: ToolKit = toolkit

        self.db: DatabaseManager = self.toolkit.db_manager
        self.controller = Pass1AddController(self, self.toolkit, pass1_auto_controller)
        self.dpd_fields: DpdFields
        self.speech_marks_manager: SpeechMarkManager = self.toolkit.speech_marks_manager
        self.history_manager = self.toolkit.history_manager
        self.history_manager.register_refresh_callback(self._update_history_dropdown)
        self.speech_marks_dict = self.speech_marks_manager.get_speech_marks()
        self.test_manager: GuiTestManager = self.toolkit.test_manager

        # --- Top Section Controls ---
        self.message_field = ft.TextField(
            # color=HIGHLIGHT_COLOUR,
            expand=True,
            border=field_border(),
            text_style=ft.TextStyle(color=ft.Colors.BLUE_200),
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
            width=300,
            text_size=14,
            border=field_border(color=HIGHLIGHT_COLOUR),
        )
        self.word_in_text = ft.TextField(
            label="Word in text",
            label_style=TEXT_FIELD_LABEL_STYLE,
            width=LABEL_WIDTH,
            color=HIGHLIGHT_COLOUR,
            expand=True,
            border=field_border(),
        )
        self.remaining_to_process = ft.TextField(
            label="Remaining",
            label_style=TEXT_FIELD_LABEL_STYLE,
            width=150,
            color=HIGHLIGHT_COLOUR,
            border=field_border(),
        )
        self._history_dropdown = ft.Dropdown(
            hint_text="History",
            hint_style=ft.TextStyle(color=ft.Colors.BLUE_200),
            options=[],
            width=250,
            border=field_border(),
            text_size=14,
            on_select=self._handle_history_selection,
        )

        self.clone_from_field = ft.TextField(
            label="Clone from ID or Lemma",
            label_style=TEXT_FIELD_LABEL_STYLE,
            width=LABEL_WIDTH,
            expand=True,
            border=field_border(),
            on_submit=self._click_clone_headword,
        )
        self.clone_button = ft.Button(
            "Clone",
            tooltip="Copy the fields of an existing entry into the empty fields of this form. Type its ID or lemma first. Examples and the ID are not copied.",
            on_click=self._click_clone_headword,
            width=BUTTON_WIDTH,
        )

        # A contributor's saves go to a separate file, so a refresh shows nothing new.
        refresh_db_button: list[ft.Control] = (
            []
            if is_headless_server()
            else [
                ft.Button(
                    "Refresh DB",
                    tooltip="Reload the database after it changed outside this form, such as after a pull or rebuild.",
                    width=BUTTON_WIDTH,
                    on_click=self.handle_refresh_db_click,
                )
            ]
        )

        # Create the top section Column
        self.top_section = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        wrap=True,
                        controls=[
                            self.books_dropdown,
                            ft.Button(
                                "Process Book",
                                tooltip="Load the words of the chosen book and show the first one.",
                                width=BUTTON_WIDTH,
                                on_click=self.handle_process_book_click,
                            ),
                            *refresh_db_button,
                            ft.Button(
                                "Clear All",
                                tooltip="Empty the form. The word stays in the book's list.",
                                width=BUTTON_WIDTH,
                                on_click=self.clear_all_fields,
                            ),
                            self._history_dropdown,
                        ],
                    ),
                    ft.Row(
                        controls=[
                            self.word_in_text,
                            self.remaining_to_process,
                            self.clone_from_field,
                            self.clone_button,
                        ],
                    ),
                    ft.Row(
                        controls=[self.message_field],
                    ),
                    ft.Divider(height=10, color=HIGHLIGHT_COLOUR),
                ],
                spacing=10,
            ),
            border_radius=20,
            padding=ft.Padding(0, 10, 0, 0),
        )

        # Initialize middle section
        self.middle_section = self._build_middle_section()

        # Define Add to DB button as an instance variable
        self.add_to_db_button = ft.Button(
            "Add to DB",
            tooltip="Show a preview. After you confirm, save the entry and load the next word.",
            on_click=self.handle_add_to_db_click,
            width=BUTTON_WIDTH,
        )

        # Define Test button
        self.test_button = ft.Button(
            "Test",
            tooltip="Check the form for mistakes. If all checks pass, the Add to DB button turns green.",
            on_click=self._click_run_tests,
            width=BUTTON_WIDTH,
        )

        self.bottom_section = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        [
                            self.test_button,
                            self.add_to_db_button,
                            ft.Button(
                                "Pass",
                                tooltip="Skip this word and load the next one. The word stays in the list for later.",
                                on_click=self.handle_pass_click,
                                width=BUTTON_WIDTH,
                            ),
                            ft.Button(
                                "Delete",
                                tooltip="Remove this word from the list without saving it, then load the next word.",
                                on_click=self.handle_delete_click,
                                width=BUTTON_WIDTH,
                            ),
                            ft.Button(
                                "Stash",
                                tooltip="Save the whole form and the word in the text, to bring back later with Unstash.",
                                on_click=self._click_stash,
                                width=BUTTON_WIDTH,
                            ),
                        ],
                        wrap=True,
                    ),
                    ft.Row(
                        [
                            ft.Button(
                                "Sandhi OK",
                                tooltip="Mark this word as a correct sandhi form, so it is not flagged again.",
                                on_click=self.handle_sandhi_ok_click,
                                width=BUTTON_WIDTH,
                            ),
                            ft.Button(
                                "Add to Sandhi",
                                tooltip="Save how this word splits into its parts. A box asks you to type the split.",
                                on_click=self.handle_add_to_sandhi_click,
                                width=BUTTON_WIDTH,
                            ),
                            ft.Button(
                                "Add to Variants",
                                tooltip="Save this word as a variant of a main reading. A box asks you to type the main reading.",
                                on_click=self.handle_add_to_variants_click,
                                width=BUTTON_WIDTH,
                            ),
                            ft.Button(
                                "Add to Spelling",
                                tooltip="Save this word as a spelling mistake. A box asks you to type the correct spelling.",
                                on_click=self.handle_add_to_spelling_mistakes_click,
                                width=BUTTON_WIDTH,
                            ),
                            ft.Button(
                                "Unstash",
                                tooltip="Empty the form, then bring back the form and the word in the text saved by Stash.",
                                on_click=self._click_unstash,
                                width=BUTTON_WIDTH,
                            ),
                        ],
                        wrap=True,
                    ),
                ],
                spacing=10,
            ),
            padding=ft.Padding.all(10),
        )

        # --- Set Main View Controls ---
        self.controls = [
            self.top_section,
            self.middle_section,
            self.bottom_section,
        ]

        # Populate history dropdown initially
        self._update_history_dropdown(page)

    def load_database(self) -> None:
        self.controller.db.make_inflections_lists()

    def update_message(self, message: str):
        self.message_field.value = message
        self.page.update()

    def update_remaining(self, count: int):
        self.remaining_to_process.value = str(count)
        self.page.update()

    def handle_process_book_click(self, e: ft.ControlEvent) -> None:
        if self.books_dropdown.value:
            self.controller.process_book(self.books_dropdown.value)

    def handle_refresh_db_click(self, e: ft.ControlEvent) -> None:
        self.db.new_db_session()
        self.db.mark_corpus_stale()
        self.update_message("Database refreshed")

    def handle_add_to_db_click(self, e: ft.ControlEvent | None) -> None:
        self.controller.make_dpd_headword_and_add_to_db()

    def handle_add_to_sandhi_click(self, e: ft.ControlEvent) -> None:
        current_word = self.word_in_text.value
        if not current_word:
            self.update_message("No word selected.")
            return

        self.show_popup(
            page=self.page,
            prompt_message="Enter construction",
            initial_value=self.word_in_text.value or "",
            on_submit=self.process_sandhi_popup_result,
        )

    def handle_sandhi_ok_click(self, e: ft.ControlEvent):
        current_word = self.word_in_text.value
        if current_word:
            self.toolkit.sandhi_files_manager.add_sandhi_to_checked_csv(current_word)
            self.update_message(f"{current_word} added to sandhi checked")

    def handle_add_to_variants_click(self, e: ft.ControlEvent):
        current_word = self.word_in_text.value
        if not current_word:
            self.update_message("No word selected.")
            return

        self.show_popup(
            page=self.page,
            prompt_message=f"Enter main reading for {current_word}",
            initial_value=self.word_in_text.value or "",
            on_submit=self.process_variant_popup_result,
        )

    def handle_add_to_spelling_mistakes_click(self, e: ft.ControlEvent):
        current_word = self.word_in_text.value
        if not current_word:
            self.update_message("No word selected.")
            return

        self.show_popup(
            page=self.page,
            prompt_message=f"Enter correct spelling for {current_word}",
            initial_value=self.word_in_text.value or "",
            on_submit=self.process_spelling_popup_result,
        )

    def handle_pass_click(self, e: ft.ControlEvent) -> None:
        self.clear_all_fields()
        # For pass, we just want to load the next item without removing current from JSON
        # So we need to get next item from the current iterator state
        is_next_item = self.controller.get_next_item()
        if is_next_item:
            self.controller.load_into_gui()
        else:
            self.clear_all_fields()

    def handle_delete_click(self, e: ft.ControlEvent) -> None:
        print(self.dpd_fields)
        if self.word_in_text.value:
            self.controller.remove_word_and_save_json()
            self.clear_all_fields()
            is_next_item = self.controller.get_next_item()
            if is_next_item:
                self.controller.load_into_gui()
            else:
                self.clear_all_fields()
        else:
            self.update_message("No word_in_text.")

    def _build_middle_section(self) -> ft.Column:
        """Build and return the middle section with DpdFields."""
        self.dpd_fields = DpdFields(
            self,
            self.db,
            self.toolkit,
            simple_examples=True,
        )
        middle_section = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            controls=[],
            spacing=5,
        )

        # Use the imported list
        visible_fields = PASS1_FIELDS

        self.dpd_fields.add_to_ui(
            middle_section, visible_fields=visible_fields, include_add_fields=True
        )
        return middle_section

    def clear_all_fields(self, e: ft.ControlEvent | None = None) -> None:
        """Clear all fields by rebuilding the middle section."""
        # Rebuild middle section
        self.middle_section = self._build_middle_section()

        # Update view controls with new middle section
        self.controls = [self.top_section, self.middle_section, self.bottom_section]

        # Clear word_in_text separately
        self.word_in_text.value = ""
        self.word_in_text.error = None
        self.clone_from_field.value = ""

        self.update_message("")
        self.page.update()

    def process_sandhi_popup_result(self, breakup_value: str | None) -> None:
        """Handles the result after the sandhi popup closes."""

        if breakup_value is not None and self.word_in_text.value:
            self.controller.update_sandhi_corrections(
                self.word_in_text.value, breakup_value
            )
            self.update_message(f"Sandhi added for {self.word_in_text.value}")
        else:
            self.update_message("Sandhi input cancelled.")

    def process_variant_popup_result(self, main_reading: str | None) -> None:
        """Handles the result after the variant popup closes."""

        if main_reading is not None and self.word_in_text.value:
            self.controller.variants.update_and_save(
                self.word_in_text.value, main_reading
            )
            self.update_message(f"Variant added for {self.word_in_text.value}")
        else:
            self.update_message("Variant input cancelled.")

    def process_spelling_popup_result(self, correct_spelling: str | None) -> None:
        """Handles the result after the spelling popup closes."""

        if correct_spelling is not None and self.word_in_text.value:
            self.controller.spelling_mistakes.update_and_save(
                self.word_in_text.value, correct_spelling
            )
            self.update_message(
                f"Spelling correction added for {self.word_in_text.value}"
            )
        else:
            self.update_message("Spelling input cancelled.")

    def _click_run_tests(self, e: ft.ControlEvent | None) -> None:
        """Run tests on current field values. Exactly like Pass2AddView."""

        # Get the lemma_1 field and its value first
        lemma_1_field = self.dpd_fields.get_field("lemma_1")
        lemma_1_value = lemma_1_field.value if lemma_1_field else None

        # Check if lemma_1 has a value
        if lemma_1_value and str(lemma_1_value).strip():
            # lemma_1 has a value, proceed to get headword and run tests
            headword = self.dpd_fields.get_current_headword()
            if headword:
                self.dpd_fields.clear_messages()
                self.test_manager.run_all_tests(self, headword)
                # Change button text color based on test results
                if hasattr(self.test_manager, "passed") and self.test_manager.passed:
                    self.add_to_db_button.color = ft.Colors.GREEN
                else:
                    self.add_to_db_button.color = None  # Reset to default text color
            else:
                self.update_message("Error creating headword")
                self.add_to_db_button.color = None  # Reset to default text color
        else:
            # No lemma_1 value, open the test file instead
            self.update_message("Opening tests TSV...")
            self.test_manager.open_test_file(self)
            self.add_to_db_button.color = None  # Reset to default text color
        self.page.update()

    async def test_and_add_to_db(self) -> None:
        """Ctrl+S: run the tests, then add to db only if they all pass."""
        # A run that never reaches the tests would otherwise leave the last
        # word's result in place, and save this word untested.
        self.test_manager.passed = False
        self._click_run_tests(None)
        if self.test_manager.passed:
            self.handle_add_to_db_click(None)

    def _update_history_dropdown(self, page: ft.Page | None = None) -> None:
        """Populates the history dropdown with the latest history.

        `page` is only passed by the constructor call, which runs before the
        view is mounted and so cannot reach `self.page`.
        """
        history_items = self.history_manager.get_history()
        if self._history_dropdown.options is not None:
            self._history_dropdown.options.clear()
            for item in history_items:
                self._history_dropdown.options.append(
                    ft.dropdown.Option(
                        key=str(item.get("id")),  # Key must be string for Dropdown
                        text=f"{item.get('id')}: {item.get('lemma_1', 'N/A')}",
                    )
                )
        target = page or page_of(self)
        if target is not None:
            target.update()

    def _handle_history_selection(self, e: ft.ControlEvent) -> None:
        """Loads the selected headword from history."""
        selected_id_str = e.control.value
        if selected_id_str:
            try:
                selected_id = int(selected_id_str)
                headword = self.db.get_headword_by_id(selected_id)
                if headword:
                    # The suggestions belong to the word in the text, not to
                    # this headword, so a stray copy would land on the wrong entry.
                    # Not clear_fields(): its flags.reset() would let the blur
                    # helpers overwrite the saved stem, pattern and lemma_2.
                    self.dpd_fields.update_add_fields(
                        {config.name: "" for config in self.dpd_fields.field_configs}
                    )
                    # Load into fields
                    for field_name, ui_field in self.dpd_fields.fields.items():
                        if hasattr(headword, field_name):
                            ui_field.value = getattr(headword, field_name)
                    self.clone_from_field.value = ""
                    self.update_message(f"loaded {headword.lemma_clean} from history")
                else:
                    self.update_message(
                        f"History item ID {selected_id} not found in DB"
                    )
            except ValueError:
                self.update_message("Invalid history item ID selected")
            finally:
                self._history_dropdown.value = None  # Reset dropdown selection
                self.page.update()

    def _click_stash(self, e: ft.ControlEvent) -> None:
        """Save all field values and the word in the text to the stash file."""
        values = self.dpd_fields.get_current_values()
        if not values.get("lemma_1"):
            self.update_message("Nothing to stash")
            return

        # get_current_values fills an empty id with the next free one. Stashed,
        # that id would make a new word look like an existing one on unstash.
        if not self.dpd_fields.fields["id"].value:
            values["id"] = ""
        values["word_in_text"] = self.word_in_text.value or ""
        stash_path = self.toolkit.paths.pass1_stash_json_path
        try:
            stash_path.parent.mkdir(parents=True, exist_ok=True)
            with open(stash_path, "w", encoding="utf-8") as f:
                json.dump(values, f, indent=4, ensure_ascii=False)
        except (OSError, TypeError, ValueError) as ex:
            self.update_message(f"Stash failed: {ex}")
            return

        self.update_message(f"Stashed: {values['lemma_1']}")

    def _click_unstash(self, e: ft.ControlEvent) -> None:
        """Restore the field values and the word in the text from the stash."""
        stash_path = self.toolkit.paths.pass1_stash_json_path
        if not stash_path.exists():
            self.update_message("No stash found")
            return

        try:
            with open(stash_path, "r", encoding="utf-8") as f:
                values = json.load(f)
        except (json.JSONDecodeError, OSError) as ex:
            self.update_message(f"Failed to read stash: {ex}")
            return

        if not isinstance(values, dict) or not values:
            self.update_message("Stash is empty or invalid")
            return

        self.clear_all_fields()
        for name, value in values.items():
            if name in self.dpd_fields.fields:
                self.dpd_fields.fields[name].value = value
        self.word_in_text.value = values.get("word_in_text", "")

        self.update_message(f"Unstashed: {values.get('lemma_1', '')}")
        self.page.update()

    def _click_clone_headword(self, e: ft.ControlEvent) -> None:
        """Fetches a headword and adds its data to empty fields in the current view,
        only for fields relevant to Pass1AddView, excluding example fields."""
        id_or_lemma = (self.clone_from_field.value or "").strip()

        if not id_or_lemma:
            self.update_message("Enter an ID or Lemma to clone from.")
            return

        headword_to_clone = self.db.get_headword_by_id_or_lemma(id_or_lemma)

        if not headword_to_clone:
            self.update_message(f"Headword '{id_or_lemma}' not found for cloning.")
            return

        cloned_count = 0
        for field_name, ui_field in self.dpd_fields.fields.items():
            # Skip the 'id' field
            if field_name == "id":
                continue
            # Skip example fields
            if field_name.startswith("example"):
                continue

            # Explicitly check if the field_name is in PASS1_FIELDS
            if field_name in PASS1_FIELDS:
                # Special handling for meaning_1 field
                if field_name == "meaning_2":
                    if not ui_field.value:
                        if headword_to_clone.meaning_1:
                            ui_field.value = headword_to_clone.meaning_1
                            cloned_count += 1
                        elif headword_to_clone.meaning_2:
                            ui_field.value = headword_to_clone.meaning_2
                            cloned_count += 1

                # Standard handling for other fields
                elif hasattr(headword_to_clone, field_name):
                    if not ui_field.value:
                        db_value = getattr(headword_to_clone, field_name)
                        if db_value is not None:
                            ui_field.value = db_value
                            cloned_count += 1

        self.update_message(
            f"Cloned {cloned_count} fields from {headword_to_clone.lemma_1}."
        )
        self.page.update()
