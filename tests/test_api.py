import json
import threading
import unittest
from urllib.request import Request, urlopen

from api.catalogo import capabilities_for, catalog
from api.server import create_server
from estadistica.intervalos import intervalo_media
from estadistica.muestras import muestra


class CapabilitiesTest(unittest.TestCase):
    def test_catalog_lists_inputs_and_calculations(self):
        result = catalog()

        self.assertIn("media", {item["name"] for item in result["variables"]})
        self.assertIn(
            "intervalo_media",
            {item["name"] for item in result["calculations"]},
        )

    def test_intervalo_media_is_ready_with_required_inputs(self):
        result = capabilities_for(
            {
                "media": 10,
                "desvio": 2,
                "muestra": 20,
                "desvio_si": True,
                "error": 0.5,
            },
            {"alpha": 0.05},
        )

        self.assertIn("intervalo_media", result["calculable"])
        self.assertIn("muestra", result["calculable"])

    def test_missing_inputs_are_reported(self):
        result = capabilities_for({"media": 10}, {"alpha": 0.05})
        intervalo = next(
            item
            for item in result["calculations"]
            if item["name"] == "intervalo_media"
        )

        self.assertFalse(intervalo["ready"])
        self.assertIn("variables.desvio", intervalo["missing"])

    def test_beta_sample_size_requires_alternative_means(self):
        result = capabilities_for(
            {"desvio": 2, "desvio_si": True, "error": 0.5},
            {"alpha": 0.05, "beta": 0.1},
        )
        sample_size = next(
            item for item in result["calculations"] if item["name"] == "muestra"
        )

        self.assertFalse(sample_size["ready"])
        self.assertIn("hipotesis.media_alpha", sample_size["missing"])

    def test_glass_container_delay_exercise(self):
        sample_size = muestra(
            {"desvio": 5, "desvio_si": True, "error": 2},
            {"alpha": 0.01},
        )
        self.assertEqual(sample_size, 42)

        interval = intervalo_media(
            {
                "media": 15,
                "desvio": 5,
                "muestra": sample_size,
                "desvio_si": True,
                "poblacion": 0,
            },
            {"alpha": 0.01},
        )
        self.assertAlmostEqual(interval[0], 13.0127045477, places=9)
        self.assertAlmostEqual(interval[1], 16.9872954523, places=9)

    def test_http_endpoints_return_json(self):
        server = create_server(port=0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base_url = f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(f"{base_url}/variables") as response:
                catalog_response = json.load(response)
            self.assertIn("variables", catalog_response)

            request = Request(
                f"{base_url}/capabilities",
                data=json.dumps(
                    {
                        "variables": {
                            "media": 10,
                            "desvio": 2,
                            "muestra": 20,
                            "desvio_si": True,
                            "error": 0.5,
                        },
                        "hipotesis": {"alpha": 0.05},
                    }
                ).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(request) as response:
                capabilities_response = json.load(response)
            self.assertIn("intervalo_media", capabilities_response["calculable"])
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
