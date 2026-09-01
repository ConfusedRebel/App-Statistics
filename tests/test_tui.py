import unittest

from textual.widgets import Input, Select, TextArea

from api.tui import CapabilityApp, ListDataModal


class TUITest(unittest.IsolatedAsyncioTestCase):
    async def test_choice_fields_have_expected_defaults_and_exclusivity(self):
        async with CapabilityApp().run_test() as pilot:
            app = pilot.app

            self.assertFalse(app._choice_values[("variables", "desvio_si")])
            self.assertTrue(app._population_infinite)

            await pilot.click("#choice-variables-desvio_si-yes")
            self.assertTrue(app._choice_values[("variables", "desvio_si")])

            app.query_one("#input-variables-poblacion").value = "100"
            await pilot.pause()
            self.assertFalse(app._population_infinite)

            await pilot.click("#choice-variables-poblacion-infinite")
            self.assertTrue(app._population_infinite)
            self.assertEqual(
                app.query_one("#input-variables-poblacion").value,
                "",
            )

    async def test_list_data_accepts_json_and_value_frequency_pairs(self):
        async with CapabilityApp().run_test(size=(100, 40)) as pilot:
            app = pilot.app

            app.push_screen(ListDataModal(), app._list_data_saved)
            await pilot.pause()
            modal = app.screen
            modal.query_one("#list-json", TextArea).text = (
                '[{"valor": 4, "frecuencia": 3}]'
            )
            await pilot.click("#save-list-data")
            await pilot.pause()
            self.assertEqual(
                app._list_data,
                [{"valor": 4, "frecuencia": 3}],
            )

            app.push_screen(ListDataModal(app._list_data), app._list_data_saved)
            await pilot.pause()
            modal = app.screen
            modal.query_one("#list-format", Select).value = "pairs"
            await pilot.pause()
            modal.query_one("#pair-value", Input).value = "7"
            modal.query_one("#pair-frequency", Input).value = "2"
            await pilot.click("#add-pair")
            await pilot.click("#save-list-data")
            await pilot.pause()
            self.assertEqual(
                app._list_data,
                [
                    {"valor": 4, "frecuencia": 3},
                    {"valor": 7, "frecuencia": 2},
                ],
            )


class ListDataParsingTest(unittest.TestCase):
    def test_parse_json_supports_raw_values_and_parallel_lists(self):
        self.assertEqual(
            ListDataModal._parse_json("[1, 2, 2]"),
            [
                {"valor": 1, "frecuencia": 1},
                {"valor": 2, "frecuencia": 1},
                {"valor": 2, "frecuencia": 1},
            ],
        )
        self.assertEqual(
            ListDataModal._parse_json(
                '{"valor": [1, 2], "frecuencia": [3, 4]}'
            ),
            [
                {"valor": 1, "frecuencia": 3},
                {"valor": 2, "frecuencia": 4},
            ],
        )


if __name__ == "__main__":
    unittest.main()
