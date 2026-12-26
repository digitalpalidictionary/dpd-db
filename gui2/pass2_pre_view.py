import re

import flet as ft

from gui2.books import SuttaCentralSegment
from gui2.flet_functions import highlight_terms
from gui2.pass2_exceptions import Pass2ExceptionsFileManager
from gui2.pass2_pre_new_word_manager import Pass2NewWordManager
from gui2.toolkit import ToolKit
from tools.cst_source.models import CstSourceSuttaExample
from gui2.ui_utils import field_border

LABEL_COLOUR = ft.Colors.GREY_500
HIGHLIGHT_COLOUR = ft.Colors.BLUE_200
TEXT_FIELD_LABEL_STYLE = ft.TextStyle(color=LABEL_COLOUR, size=10)


class Pass2PreProcessView(ft.Column):
    def __init__(
        self,
        page: ft.Page,
        toolkit: ToolKit,
    ) -> None:
        from gui2.pass2_pre_controller import Pass2PreController

        super().__init__(
            expand=True,
            controls=[],
            spacing=0,
        )
        self.toolkit: ToolKit = toolkit
        self.controller = Pass2PreController(
            self,
            toolkit,
        )
        self.pass2_exceptions_manager: Pass2ExceptionsFileManager = (
            toolkit.pass2_exceptions_manager
        )
        self.pass2_new_word_manager: Pass2NewWordManager = (
            toolkit.pass2_new_word_manager
        )
        self.exceptions_set: set[str] = toolkit.pass2_exceptions_manager.exceptions_set
        self.selected_sentence_index: int = 0
        self.examples_list: list[SuttaCentralSegment] | list[CstSourceSuttaExample] = []
        self.filtered_examples: list[
            tuple[int, SuttaCentralSegment | CstSourceSuttaExample]
        ] = []
        self.examples_page_size: int = 50
        self.examples_shown: int = 50
        self.search_query: str = ""

        # Define controls
        self.message_field = ft.TextField(
            "",
            expand=True,
            color=ft.Colors.BLUE_200,
            border=field_border(),
            read_only=True,
        )
        self.book_options = [
            ft.dropdown.Option(key=item, text=item)
            for item in self.controller.sutta_central_books_list
        ]
        self.books_dropdown = ft.Dropdown(
            label="Book",
            label_style=TEXT_FIELD_LABEL_STYLE,
            options=self.book_options,
            width=300,
            text_size=14,
            border=field_border(color=HIGHLIGHT_COLOUR),
        )
        self.preprocessed_count_field = ft.TextField(
            "",
            label="Counter",
            label_style=TEXT_FIELD_LABEL_STYLE,
            width=400,
            color=HIGHLIGHT_COLOUR,
            border=field_border(),
            read_only=True,
        )
        self.search_bar = ft.SearchBar(
            bar_hint_text="",
            on_change=self.handle_search,
            width=300,
            autofocus=True,
        )
        self.word_in_text_field = ft.TextField(
            "",
            expand=True,
            label="Word in text",
            label_style=TEXT_FIELD_LABEL_STYLE,
            color=HIGHLIGHT_COLOUR,
            border=field_border(),
        )
        self.headword_lemma_1_field = ft.TextField(
            "",
            width=500,
            label="Headword",
            label_style=TEXT_FIELD_LABEL_STYLE,
            color=HIGHLIGHT_COLOUR,
            border=field_border(),
            expand=True,
        )
        self.headword_pos_field = ft.TextField(
            "",
            width=120,
            label="POS",
            label_style=TEXT_FIELD_LABEL_STYLE,
            color=HIGHLIGHT_COLOUR,
            border=field_border(),
        )
        self.headword_meaning_field = ft.TextField(
            "",
            expand=True,
            label="Meaning",
            label_style=TEXT_FIELD_LABEL_STYLE,
            color=HIGHLIGHT_COLOUR,
            border=field_border(),
        )

        self.exceptions_field = ft.TextField(
            "",
            on_submit=self.add_exception,
            border=field_border(),
            width=300,
            expand=True,
            label="check meaning_1 before adding exceptions!",
            label_style=TEXT_FIELD_LABEL_STYLE,
        )
        self.exceptions_switch = ft.Switch(
            label="exceptions",
            value=True,
            on_change=self.handle_exceptions_toggle,
        )
        self.eng_switch = ft.Switch(
            label="eng",
            value=False,
            on_change=self.handle_eng_toggle,
        )
        self.in_comps_switch = ft.Switch(
            label="in comps",
            value=False,
        )
        self.examples_count_field = ft.TextField(
            "",
            width=60,
            color=HIGHLIGHT_COLOUR,
            border=field_border(),
            read_only=True,
            text_align=ft.TextAlign.RIGHT,
        )

        top_fixed_section_controls = [
            ft.Row(
                wrap=True,
                controls=[
                    self.books_dropdown,
                    ft.Button(
                        "PreProcess Book",
                        on_click=self.handle_book_click,
                    ),
                    self.in_comps_switch,
                    self.preprocessed_count_field,
                    self.search_bar,
                ],
            ),
            ft.Row(
                controls=[
                    self.word_in_text_field,
                ],
                spacing=10,
            ),
            ft.Row(
                controls=[
                    self.headword_lemma_1_field,
                ],
                spacing=10,
            ),
            ft.Row(
                controls=[
                    self.headword_pos_field,
                    self.headword_meaning_field,
                ],
                spacing=10,
            ),
            ft.Divider(),
            ft.Row(
                controls=[
                    ft.Button(
                        "Yes",
                        on_click=self.handle_yes_click,
                    ),
                    ft.Button(
                        "No",
                        on_click=self.handle_no_click,
                    ),
                    ft.Button(
                        "New",
                        on_click=self.handle_new_click,
                    ),
                    ft.Button(
                        "Pass",
                        on_click=self.handle_pass_click,
                    ),
                    self.exceptions_field,
                    self.exceptions_switch,
                    self.eng_switch,
                ],
            ),
            ft.Row(
                controls=[
                    self.message_field,
                    self.examples_count_field,
                ],
                spacing=5,
            ),
        ]

        self.top_fixed_section = ft.Container(
            ft.Column(
                controls=top_fixed_section_controls,
                expand=False,
                spacing=5,
            ),
            padding=ft.Padding(0, 10, 0, 0),
        )

        self.examples_field = ft.Container(
            content=None,
            expand=True,
        )

        self.examples_scrollable_section = ft.Column(
            controls=[self.examples_field],
            expand=True,
            spacing=5,
            scroll=ft.ScrollMode.AUTO,
        )

        self.controls = [
            self.top_fixed_section,
            ft.Divider(),
            self.examples_scrollable_section,
        ]

    def update_message(self, message: str):
        self.message_field.value = message
        self.page.update()

    def update_examples(self, examples_group: ft.RadioGroup | None):
        self.examples_field.content = examples_group
        self.page.update()

    def update_word_in_text(self, word: str):
        self.word_in_text_field.value = word
        self.page.update()

    def update_examples_count(self, count: int):
        self.examples_count_field.value = str(count)
        self.page.update()

    def update_preprocessed_count(self, count: str):
        self.preprocessed_count_field.value = str(count)
        self.page.update()

    def handle_book_click(self, e):
        if self.books_dropdown.value:
            self.update_message("loading...")
            self.controller.load_data()
            self.controller.find_words_with_missing_examples(
                self.books_dropdown.value,
                self.toolkit.paths,
                in_comps=bool(self.in_comps_switch.value),
            )
            self.controller.load_next_word()

    def handle_yes_click(self, e):
        headword = self.controller.current_headword()
        if headword is None:
            return
        if not self._selection_is_visible():
            self.update_message("no example selected")
            return
        headword_id = headword.id
        sentence: SuttaCentralSegment | CstSourceSuttaExample | None = None

        if (
            sentences := self.controller.missing_examples_dict.get(
                self.controller.word_in_text, []
            )
        ) and self.selected_sentence_index < len(sentences):
            sentence = sentences[self.selected_sentence_index]

        if sentence is None:
            return

        message = self.controller.file_manager.update_matched(
            self.controller.current_source_word(), headword_id, sentence
        )
        self.update_message(message)

        self.selected_sentence_index = 0
        self.controller.load_next_headword()

    def handle_no_click(self, e):
        headword = self.controller.current_headword()
        if headword is None:
            return
        message = self.controller.file_manager.update_unmatched(
            self.controller.current_unmatched_key(),
            headword.id,
        )
        self.update_message(message)
        self.selected_sentence_index = 0
        self.controller.load_next_headword()

    def handle_pass_click(self, e):
        self.selected_sentence_index = 0
        self.controller.load_next_headword()

    def handle_new_click(self, e):
        if not self._selection_is_visible():
            self.update_message("no example selected")
            return
        sentence: SuttaCentralSegment | CstSourceSuttaExample | None = None
        if (
            sentences := self.controller.missing_examples_dict.get(
                self.controller.word_in_text, []
            )
        ) and self.selected_sentence_index < len(sentences):
            sentence = sentences[self.selected_sentence_index]

        if sentence is None:
            return

        def on_ok(e: ft.ControlEvent):
            self.new_word_dialog.open = False
            self.page.update()
            comment_val = comment_input.value or ""
            message = self.pass2_new_word_manager.update_new_word(
                self.controller.word_in_text,
                sentence,
                comment=comment_val,
            )
            self.update_message(message)

        comment_input = ft.TextField(
            expand=True, autofocus=True, on_submit=on_ok, border=field_border()
        )

        self.new_word_dialog = ft.AlertDialog(
            modal=True,
            content=ft.Column(
                controls=[
                    ft.Row(
                        [
                            ft.Text(
                                "Whats the meaning of the new word?",
                                size=14,
                                color=ft.Colors.GREY_500,
                            )
                        ]
                    ),
                    ft.Row([comment_input]),
                ],
                tight=True,
                width=500,
            ),
            alignment=ft.Alignment.CENTER,
            title_padding=ft.Padding.all(25),
            actions=[
                ft.TextButton("OK", on_click=on_ok),
            ],
        )

        self.page.show_dialog(self.new_word_dialog)
        self.page.update()

    def make_examples_list(
        self,
        examples_list: list[SuttaCentralSegment] | list[CstSourceSuttaExample],
    ) -> ft.RadioGroup:
        self.examples_list = examples_list
        self.examples_shown = self.examples_page_size
        self.search_query = ""
        self.search_bar.value = ""
        self._filter_examples()
        self.update_examples_count(len(self.filtered_examples))
        return self._build_examples_radio_group()

    def _filter_examples(self) -> None:
        cleaned_word_in_text = self.controller.clean_quotes(
            self.controller.word_in_text
        )

        candidate_exceptions = {
            exc for exc in self.exceptions_set if cleaned_word_in_text in exc
        }

        compiled_exception_regex = None
        if self.exceptions_switch.value and candidate_exceptions:
            pattern_parts = [re.escape(exc_text) for exc_text in candidate_exceptions]
            combined_pattern = r"\b(?:" + "|".join(pattern_parts) + r")\b"
            compiled_exception_regex = re.compile(combined_pattern)

        self.filtered_examples = []
        for counter, example in enumerate(self.examples_list):
            if compiled_exception_regex:
                text_to_search = None
                if isinstance(example, SuttaCentralSegment):
                    text_to_search = example.pali
                elif isinstance(example, CstSourceSuttaExample):
                    text_to_search = example.example
                if text_to_search and compiled_exception_regex.search(text_to_search):
                    continue
            self.filtered_examples.append((counter, example))

        if self.search_query:
            query_filtered = []
            for counter, example in self.filtered_examples:
                if isinstance(example, SuttaCentralSegment):
                    text = f"{example.pali} {example.english}".lower()
                elif isinstance(example, CstSourceSuttaExample):
                    text = f"{example.example} {example.source} {example.sutta}".lower()
                    if self.eng_switch.value:
                        english = self.controller.english_for(example.example)
                        text = f"{text} {english.lower()}"
                else:
                    text = ""
                if self.search_query in text:
                    query_filtered.append((counter, example))
            self.filtered_examples = query_filtered

    def _build_examples_radio_group(self) -> ft.RadioGroup:
        example_controls: list[ft.Control] = []
        visible = self.filtered_examples[: self.examples_shown]

        for counter, example in visible:
            if isinstance(example, SuttaCentralSegment):
                source = example.segment
                sutta = ""
                pali = example.pali
                english = example.english
            elif isinstance(example, CstSourceSuttaExample):
                source = example.source
                sutta = example.sutta
                pali = example.example
                english = (
                    self.controller.english_for(example.example)
                    if self.eng_switch.value
                    else ""
                )

            pali_normalized = pali.lower().replace("ṁ", "ṃ")
            example_controls.append(
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Radio(value=str(counter)),
                                ft.Text(
                                    source,
                                    selectable=True,
                                ),
                                ft.Text(
                                    sutta,
                                    selectable=True,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.START,
                        ),
                        ft.Container(
                            content=ft.Text(
                                spans=highlight_terms(
                                    pali_normalized,
                                    [
                                        (
                                            self.controller.highlight_term_for(
                                                pali_normalized
                                            ),
                                            HIGHLIGHT_COLOUR,
                                        ),
                                        (self.search_query, ft.Colors.AMBER),
                                    ],
                                ),
                                expand=True,
                                selectable=True,
                            ),
                            padding=ft.Padding.only(left=10),
                        ),
                        ft.Container(
                            content=ft.Text(
                                spans=highlight_terms(
                                    english, [(self.search_query, ft.Colors.AMBER)]
                                ),
                                expand=True,
                                color=ft.Colors.GREY_500,
                                selectable=True,
                            ),
                            padding=ft.Padding.only(left=10),
                        ),
                        ft.Divider(),
                    ],
                    spacing=4,
                    expand=True,
                )
            )

        total = len(self.filtered_examples)
        if total > self.examples_shown or self.examples_shown > self.examples_page_size:
            buttons: list[ft.Control] = []
            if self.examples_shown < total:
                buttons.append(
                    ft.TextButton(
                        f"More ({total - self.examples_shown} remaining)",
                        on_click=self._handle_more_click,
                    )
                )
            if self.examples_shown > self.examples_page_size:
                buttons.append(ft.TextButton("Less", on_click=self._handle_less_click))
            example_controls.append(ft.Row(controls=buttons))

        visible_counters = [counter for counter, _ in visible]
        if visible_counters and self.selected_sentence_index not in visible_counters:
            self.selected_sentence_index = visible_counters[0]

        radio_group = ft.RadioGroup(
            value=str(self.selected_sentence_index) if visible_counters else None,
            content=ft.Column(
                controls=example_controls,
                spacing=10,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            ),
            on_change=self.handle_example_selection_change,
        )
        return radio_group

    def _selection_is_visible(self) -> bool:
        """Whether the selected example is on screen, so Yes and New never
        save one a search or filter has hidden."""

        return any(
            counter == self.selected_sentence_index
            for counter, _ in self.filtered_examples[: self.examples_shown]
        )

    def _handle_more_click(self, e) -> None:
        self.examples_shown += self.examples_page_size
        examples_controls = self._build_examples_radio_group()
        self.update_examples(examples_controls)

    def _handle_less_click(self, e) -> None:
        self.examples_shown = self.examples_page_size
        examples_controls = self._build_examples_radio_group()
        self.update_examples(examples_controls)

    def handle_example_selection_change(self, e: ft.ControlEvent):
        selected_example_index_str: str | None = e.control.value
        if selected_example_index_str is not None:
            self.selected_sentence_index = int(selected_example_index_str)

    def handle_search(self, e: ft.ControlEvent) -> None:
        self.search_query = str(e.data or "").lower()
        if not self.examples_list:
            return
        self._filter_examples()
        self.update_examples_count(len(self.filtered_examples))
        self.update_examples(self._build_examples_radio_group())

    def handle_exceptions_toggle(self, e: ft.ControlEvent) -> None:
        """Toggle exception filtering on/off and refresh the examples list."""

        if not self.examples_list:
            return
        self._filter_examples()
        self.update_examples_count(len(self.filtered_examples))
        self.update_examples(self._build_examples_radio_group())

    def handle_eng_toggle(self, e: ft.ControlEvent) -> None:
        """Show or hide the English under each CST example. Re-filters,
        because the search also matches the English while it is shown."""

        if not self.examples_list:
            return
        self._filter_examples()
        self.update_examples_count(len(self.filtered_examples))
        self.update_examples(self._build_examples_radio_group())

    def add_exception(self, e: ft.ControlEvent) -> None:
        """Add an exception to the pass2 exceptions file,
        and update the list of examples."""

        if exception_phrase := self.exceptions_field.value:
            self.pass2_exceptions_manager.update_exceptions(exception_phrase)
            examples_controls = self.make_examples_list(self.examples_list)
            self.update_examples(examples_controls)
            self.exceptions_field.value = ""
            self.update_message(f"{exception_phrase} added to exceptions.")
            self.page.update()

    def clear_all_fields(self):
        """Clear all text fields, input fields, and reset UI components."""
        # Clear text display fields
        self.message_field.value = ""
        self.preprocessed_count_field.value = ""
        self.word_in_text_field.value = ""
        self.headword_lemma_1_field.value = ""
        self.headword_pos_field.value = ""
        self.headword_meaning_field.value = ""

        # Clear input fields
        self.exceptions_field.value = ""
        self.search_bar.value = ""
        self.search_query = ""

        # Reset dropdown
        self.books_dropdown.value = None

        # Clear examples container
        self.examples_field.content = None
        self.examples_count_field.value = ""

        # Reset selected sentence index
        self.selected_sentence_index = 0

        # Update the page to reflect changes
        self.page.update()
