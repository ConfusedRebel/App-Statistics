import unittest

from api.tui import CapabilityApp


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


if __name__ == "__main__":
    unittest.main()
