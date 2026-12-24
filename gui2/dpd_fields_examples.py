import flet as ft

from gui2.dpd_fields_classes import DpdTextField
from tools.example_cleaning import clean_example, remove_bold_tags, remove_brackets
from gui2.example_stash_manager import ExampleStashManager
from gui2.flet_functions import (
    highlight_word_in_sentence,
)
from gui2.toolkit import ToolKit
from gui2.ui_utils import compact_button_style, field_border, request_focus, set_error
from tools.clean_sentence import split_pali_sentence_into_words
from tools.cst_source.extractor import find_cst_source_sutta_example
from tools.cst_source.models import CstSourceSuttaExample
from tools.speech_marks import SpeechMarkManager

MAX_SEARCH_RESULTS = 100

book_codes: dict[str, str] = {
    # vinaya
    "VIN1 Pārājika": "vin1",
    "VIN2 Pācittiya": "vin2",
    "VIN3 Mahāvagga": "vin3",
    "VIN4 Cūlavagga": "vin4",
    "VIN5 Parivāra": "vin5",
    # dn
    "DN1 Sīlakkhandhavagga": "dn1",
    "DN2 Mahāvagga": "dn2",
    "DN3 Pāthikavagga": "dn3",
    # mn
    "MN1 Mūlapaṇṇāsa": "mn1",
    "MN2 Majjhimapaṇṇāsa": "mn2",
    "MN3 Uparipaṇṇāsa": "mn3",
    # sn
    "SN1 sagāthāvagga": "sn1",
    "SN2 nidānavagga": "sn2",
    "SN3 khandhavagga": "sn3",
    "SN4 saḷāyatanavagga": "sn4",
    "SN5 mahāvagga": "sn5",
    # an
    "AN1 ekakanipāta": "an1",
    "AN2 dukanipāta": "an2",
    "AN3 tikanipāta": "an3",
    "AN4 catukkanipāta": "an4",
    "AN5 pañcakanipāta": "an5",
    "AN6 chakkanipāta": "an6",
    "AN7 sattakanipāta": "an7",
    "AN8 aṭṭhakanipāta": "an8",
    "AN9 navakanipāta": "an9",
    "AN10 dasakanipāta": "an10",
    "AN11 ekādasakanipāta": "an11",
    # kn
    "1. KP khuddakapāṭha": "kn1",
    "2. DHP dhammapada": "kn2",
    "3. UD udāna": "kn3",
    "4. ITI itivuttaka": "kn4",
    "5. SNP suttanipāta": "kn5",
    "6. VV vimanavatthu": "kn6",
    "7. PV petavatthu": "kn7",
    "8. TH theragāthā": "kn8",
    "9. THI therīgāthā": "kn9",
    "10. APA therāpadāna": "kn10",
    "11. API therīapadāna": "kn11",
    "12. BV buddhavaṃsa": "kn12",
    "13. CP cariyapitaka": "kn13",
    "14. JA jataka": "kn14",
    "15. NIDD1 mahaniddesa": "kn15",
    "16. NIDD2 culaniddesa": "kn16",
    "17. PM patisambhidamagga": "kn17",
    "18. MIL milindapañha": "kn18",
    "19. NP nettippakaraṇa": "kn19",
    "20. PTP peṭakopadesa": "kn20",
    # abhidhamma
    "ABH1 dhammasaṅgaṇī": "abh1",
    "ABH2 vibhaṅga": "abh2",
    "ABH3 dhātukathā": "abh3",
    "ABH4 puggalapaññatti": "abh4",
    "ABH5 kathāvatthu": "abh5",
    "ABH6 yamaka": "abh6",
    "ABH7 paṭṭhāna": "abh7",
    # commentaries
    "KVa dvemātikāpāḷi + kaṅkhāvitaraṇī": "kva",
    "VINa Commentary": "vina",
    "DNa Dīgha Commentary": "dna",
    "MNa Majjhima Commentary": "mna",
    "SNa Saṃyutta Commentary": "sna",
    "ANa Aṅguttara Commentary": "ana",
    "1a. KPa Khuddakapātha Commentary  ": "kn1a",
    "2a. DHPa Dhammapada Commentary": "kn2a",
    "3a. UDa Udāna Commentary": "kn3a",
    "4a. ITIa Itivuttaka Commentary": "kn4a",
    "5a. SNPa Suttanipāta Commentary": "kn5a",
    "6a. VVa Vimānavatthu Commentary": "kn6a",
    "7a. PVa Petavatthu Commentary": "kn7a",
    "8a. THa Theragāthā Commentary": "kn8a",
    "9a. THIa Therigāthā Commentary": "kn9a",
    "10a. APAa Apadāna Commentary": "kn10a",
    "12a. BVa Buddhavaṃsa Commentary": "kn12a",
    "13a. CPa Cariyapitaka Commentary": "kn13a",
    "14a. JAa Jātaka Commentary": "kn14a",
    "15a. NIDD1a Mahāniddesa Commentary": "kn15a",
    "16a. NIDD2a Cūlaniddesa Commentary": "kn16a",
    "17a. PMa Patisambhidhāmagga Commentary": "kn17a",
    "18a. NPa Nettipakarana Commentary": "kn19a",
    "ADha Abhidhamma Commentary": "abha",
    "VISM Visuddhimagga": "vism",
    # ṭīkās
    "DNt Dīgha Ṭīkā": "dnt",
    "MNt Majjhima Ṭīkā": "mnt",
    "SNt Saṃyutta Ṭīkā": "snt",
    "ANt Aṅguttara Ṭīkā": "ant",
    "VISMa Visuddhimagga Ṭīkā": "visma",
    # aññā
    "abhidhānappadīpikā": "ap",
    "abhidhānappadīpikāṭīkā": "apt",
}


class DpdExampleField(ft.Column):
    def __init__(
        self,
        ui,
        field_name,
        dpd_fields,
        toolkit,
        on_focus=None,
        on_change=None,
        on_submit=None,
        on_blur=None,
        simple_mode: bool = False,
    ):
        from gui2.dpd_fields import DpdFields
        from gui2.pass1_add_view import Pass1AddView
        from gui2.pass2_add_view import Pass2AddView

        self.ui: Pass1AddView | Pass2AddView = ui
        self.field_name = field_name
        self.dpd_fields: DpdFields = dpd_fields

        self.toolkit: ToolKit = toolkit

        self.speech_marks_manager: SpeechMarkManager = self.toolkit.speech_marks_manager
        self.speech_marks_dict = self.speech_marks_manager.get_speech_marks()

        self.simple_mode = simple_mode
        self.stash_manager: ExampleStashManager = self.ui.toolkit.example_stash_manager
        super().__init__(
            expand=True,
        )

        self.text_field = DpdTextField(
            name=field_name,
            multiline=True,
            on_focus=self.update_counter,
            on_change=self.clean_text,
            on_submit=on_submit,
            on_blur=on_blur,
        )

        # --- Controls for Toggle Visibility ---
        if not self.simple_mode:
            self.bold_field = ft.TextField(
                "",
                border=field_border(),
                width=240,
                label="bold",
                label_style=ft.TextStyle(color=ft.Colors.GREY_700, size=10),
                expand=True,
                dense=True,
                text_size=12,
                # A single-line field unfocuses itself on Enter before on_submit
                # reaches Python, so the next Tab restarted at the id field.
                # shift_enter submits from a key handler that keeps focus here;
                # max_lines keeps it looking like a one-line box.
                shift_enter=True,
                max_lines=1,
                on_submit=self.click_bold_example,
                on_blur=self._handle_last_control_blur,
            )
            self.counter_field = ft.Text(
                "",
                size=12,
                width=40,
                expand=False,
            )

            self.book_options = [
                ft.dropdown.Option(key=item, text=item) for item in book_codes
            ]

            self.book_dropdown = ft.Dropdown(
                options=self.book_options,
                width=300,
                text_size=14,
                label="book",
                label_style=ft.TextStyle(color=ft.Colors.GREY_700, size=10),
                editable=True,
                enable_filter=True,
                border=field_border(color=ft.Colors.GREY_800),
                on_blur=self._handle_book_blur,
            )

            self.word_to_find_field = ft.TextField(
                "",
                width=300,
                label="word to find",
                label_style=ft.TextStyle(color=ft.Colors.GREY_700, size=10),
                on_submit=self._click_search_dialog_ok,
                border=field_border(),
            )

            # Toggle Button
            self._toggle_tools_button = ft.IconButton(
                icon=ft.Icons.VISIBILITY_OFF_OUTLINED,
                tooltip="Show Tools",
                on_click=self._toggle_tools_visibility,
                icon_color=ft.Colors.BLUE_GREY_300,
            )

            # Search row (initially hidden)
            self._search_row = ft.Row(
                [
                    self.book_dropdown,
                    self.word_to_find_field,
                ],
                spacing=0,
                visible=False,
                wrap=True,
            )

            # Action buttons row (initially hidden)
            self._actions_row = ft.Row(
                [
                    ft.Button(
                        "Add '-",
                        on_click=self.click_clean_example,
                        style=compact_button_style(),
                    ),
                    ft.Button(
                        "[]",
                        on_click=self.click_remove_brackets,
                        style=compact_button_style(),
                    ),
                    ft.Button(
                        "<b>",
                        on_click=self.click_remove_bold_tags,
                        style=compact_button_style(),
                    ),
                    ft.Button(
                        "Delete",
                        on_click=self.click_delete_example,
                        style=compact_button_style(),
                    ),
                    ft.Button(
                        "Swap",
                        on_click=self.click_swap_example,
                        style=compact_button_style(),
                    ),
                    ft.Button(
                        "Stash",
                        on_click=self._click_stash_example,
                        style=compact_button_style(),
                    ),
                    ft.Button(
                        "Reload",
                        on_click=self._click_reload_example,
                        style=compact_button_style(),
                    ),
                    ft.Button(
                        "Last",
                        on_click=self._click_last_example,
                        style=compact_button_style(),
                    ),
                ],
                spacing=0,
                alignment=ft.MainAxisAlignment.START,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                visible=False,
                wrap=True,
            )

        self.controls = []
        # Add toggle button and hidden rows if not in simple mode
        if not self.simple_mode:
            self.controls.append(ft.Row([self._toggle_tools_button]))
            self.controls.append(self._search_row)
            self.controls.append(self._actions_row)

        self.controls.append(
            self.text_field,
        )
        if not self.simple_mode:
            self.controls.append(
                ft.Row([self.bold_field, self.counter_field], spacing=5)
            )

        self.spacing = 0
        self.cst_examples: list[CstSourceSuttaExample] = []
        self.example_index: str = ""

    @property
    def value(self):
        return self.text_field.value

    @property
    def field(self):
        return self.text_field

    @value.setter
    def value(self, value):
        self.text_field.value = value

    @property
    def error_text(self):
        """Gets the error text from the internal text field."""
        return self.text_field.error_text

    @error_text.setter
    def error_text(self, value):
        """Sets the error text on the internal text field and updates it."""
        self.text_field.error_text = value
        self.text_field.update()

    # --- Toggle Visibility Handling ---
    def _toggle_tools_visibility(self, e: ft.ControlEvent):
        """Toggles the visibility of the search and action rows."""
        are_visible = not self._search_row.visible
        self._search_row.visible = are_visible
        self._actions_row.visible = are_visible

        # Update button icon and tooltip
        if are_visible:
            self._toggle_tools_button.icon = ft.Icons.VISIBILITY_OUTLINED
            self._toggle_tools_button.tooltip = "Hide Tools"
            request_focus(self.book_dropdown)
        else:
            self._toggle_tools_button.icon = ft.Icons.VISIBILITY_OFF_OUTLINED
            self._toggle_tools_button.tooltip = "Show Tools"
        self.page.update()

    def _click_search_dialog_ok(self, e: ft.ControlEvent):
        """Handles search submission (e.g., from word_to_find_field on_submit)."""
        self.click_book_and_word(e)

    def _handle_book_blur(self, e: ft.ControlEvent):
        request_focus(self.word_to_find_field)
        self.page.update()

    def collapse_tools(self) -> None:
        """Hides the tools if they are open. Called when another field gets focus."""
        if not self.simple_mode and self._search_row.visible:
            self._toggle_tools_visibility(None)

    def _handle_last_control_blur(self, e: ft.ControlEvent):
        """Adds apostrophes, hyphenations and saves current example.

        Does not hide the tools: hiding them here shifted the layout under the
        click that was moving focus back to the sentence."""

        source, sutta, example = self.get_fields()

        # Save current example to stash
        if example.value:
            self.stash_manager.last_example = (
                source.value or "",
                sutta.value or "",
                example.value,
            )

        # handle hyphenations and apostrophes
        if "'" in example.value or "-" in example.value:
            self._handle_hyphens_and_apostrophes(example.value)

    def _handle_hyphens_and_apostrophes(self, text):
        text_list: list[str] = split_pali_sentence_into_words(text)
        for word in text_list:
            if "-" in word or "'" in word:
                clean_word = word.replace("-", "").replace("'", "")
                if clean_word:
                    self.speech_marks_manager.update_variants(clean_word, word)

    def click_book_and_word(self, e: ft.ControlEvent):
        set_error(self.word_to_find_field, None)
        if self.book_dropdown.value and self.word_to_find_field.value:
            self.cst_examples = find_cst_source_sutta_example(
                book_codes[self.book_dropdown.value],
                self.word_to_find_field.value,
            )
            if self.cst_examples:
                self.choose_example()
            else:
                set_error(self.word_to_find_field, "no example found")
        request_focus(self.word_to_find_field)
        self.page.update()

    def choose_example(self):
        if not self.cst_examples:
            return

        # Limit the number of examples to prevent UI issues
        examples_to_show = self.cst_examples[:MAX_SEARCH_RESULTS]
        example_list = []

        if len(self.cst_examples) > MAX_SEARCH_RESULTS:
            example_list.append(
                ft.Text(
                    f"Showing first {MAX_SEARCH_RESULTS} results — "
                    "refine your search to narrow it down.",
                    size=12,
                    color=ft.Colors.AMBER,
                )
            )

        for counter, i in enumerate(examples_to_show):
            source, sutta, example = i
            example_list.append(
                ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Radio(width=30, value=str(counter)),
                                ft.Text(
                                    source,
                                    selectable=True,
                                    color=ft.Colors.BLUE_200,
                                ),
                                ft.Text(
                                    sutta,
                                    selectable=True,
                                    color=ft.Colors.BLUE_200,
                                ),
                            ]
                        ),
                        ft.Row(
                            [
                                ft.Text("", width=30),
                                ft.Text(
                                    spans=highlight_word_in_sentence(
                                        self.word_to_find_field.value, example
                                    ),
                                    expand=True,
                                    selectable=True,
                                ),
                            ]
                        ),
                    ],
                )
            )

        radio_group = ft.RadioGroup(
            content=ft.Column(
                controls=example_list,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            ),
            on_change=self.update_example_index,
        )

        self.choose_example_dialog = ft.AlertDialog(
            modal=True,
            content=ft.Column(
                controls=[radio_group],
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

    def update_example_index(self, e):
        self.example_index = e.control.value

    def click_choose_example_cancel(self, e: ft.ControlEvent):
        self.choose_example_dialog.open = False
        self.page.update()

    def get_fields(self):
        """Return fields for example 1 or 2"""

        if self.field_name == "example_1":
            i = 1
        else:
            i = 2
        source = self.dpd_fields.get_field(f"source_{i}")
        sutta = self.dpd_fields.get_field(f"sutta_{i}")
        example = self.dpd_fields.get_field(f"example_{i}")

        return source, sutta, example

    def click_choose_example_ok(self, e: ft.ControlEvent):
        if not self.example_index:
            return

        self.choose_example_dialog.open = False
        self.page.update()

        # add back into page
        cst_example = self.cst_examples[int(self.example_index)]
        source, sutta, example = self.get_fields()
        source.value = cst_example.source
        sutta.value = cst_example.sutta
        example.value = clean_example(cst_example.example, self.speech_marks_manager)
        self.page.update()

    def click_bold_example(self, e: ft.ControlEvent):
        bold_word = e.control.value
        if self.value:
            self.value = self.value.replace(bold_word, f"<b>{bold_word}</b>")
        request_focus(self.bold_field)
        self.update()

    def click_clean_example(self, e: ft.ControlEvent):
        if self.value:
            self.value = clean_example(self.value, self.speech_marks_manager)
            self.update()

    def click_remove_brackets(self, e: ft.ControlEvent):
        if self.value:
            self.value = remove_brackets(self.value)
            self.update()

    def click_remove_bold_tags(self, e: ft.ControlEvent):
        if self.value:
            self.value = remove_bold_tags(self.value)
            self.update()

    def click_swap_example(self, e: ft.ControlEvent):
        source_x = ""
        sutta_x = ""
        example_x = ""

        source_1 = self.dpd_fields.get_field("source_1")
        sutta_1 = self.dpd_fields.get_field("sutta_1")
        example_1 = self.dpd_fields.get_field("example_1")

        source_2 = self.dpd_fields.get_field("source_2")
        sutta_2 = self.dpd_fields.get_field("sutta_2")
        example_2 = self.dpd_fields.get_field("example_2")

        source_x = source_1.value
        sutta_x = sutta_1.value
        example_x = example_1.value

        source_1.value = source_2.value
        sutta_1.value = sutta_2.value
        example_1.value = example_2.value

        source_2.value = source_x
        sutta_2.value = sutta_x
        example_2.value = example_x

        self.page.update()

    def click_delete_example(self, e: ft.ControlEvent):
        source, sutta, example = self.get_fields()
        source.value = ""
        sutta.value = ""
        example.value = ""

        self.page.update()

    def _click_stash_example(self, e: ft.ControlEvent):
        """Stashes the current source, sutta, and example values."""
        source, sutta, example = self.get_fields()
        self.stash_manager.stash_shared_example(
            source.value or "", sutta.value or "", example.value or ""
        )
        self.ui.update_message("Stashed current example data")

    def _click_reload_example(self, e: ft.ControlEvent):
        """Reloads stashed data into the source, sutta, and example fields."""
        stashed_data = self.stash_manager.reload_shared_example()
        if stashed_data:
            source_val, sutta_val, example_val = stashed_data
            source, sutta, example = self.get_fields()
            source.value = source_val
            sutta.value = sutta_val
            example.value = example_val
            self.page.update()
            self.ui.update_message("Reloaded stashed example data")
        else:
            self.ui.update_message("No stashed data found")

    def _click_last_example(self, e: ft.ControlEvent):
        """Loads the last saved example from stash."""
        if last_example := self.stash_manager.last_example:
            source, sutta, example = self.get_fields()
            source.value = last_example[0]
            sutta.value = last_example[1]
            example.value = last_example[2]
            self.page.update()

    def clean_text(self, e: ft.ControlEvent):
        self.text_field.value = (
            e.control.value.replace(
                "THA", "itthaṃ sudaṃ āyasmā xxx thero gāthaṃ abhāsitthā'ti."
            )
            .replace("THI", "itthaṃ sudaṃ xxx therī gāthaṃ abhāsitthā'ti.")
            .replace(" ...", "…")
            .replace("...", "…")
            .replace("'nti", "n'ti")
        )
        self.update_counter(e)
        self.page.update()

    def update_counter(self, e: ft.ControlEvent):
        max_length = 300
        if self.text_field.value and getattr(self, "counter_field", None):
            clean_text = self.text_field.value.replace("<b>", "").replace("</b>", "")
            text_len = len(clean_text)
            self.counter_field.value = str(text_len)

            # No border= here: text_field is a DpdTextField, whose
            # before_update() derives the red border from error_text. Setting it
            # by hand as well was dead code — the same value, recomputed.
            if text_len > max_length:
                self.text_field.color = ft.Colors.RED
                self.text_field.error_text = str(text_len - max_length)
            else:
                self.text_field.color = None
                self.text_field.error_text = None

            self.page.update()
