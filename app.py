from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, Button, Input, Label
from textual.containers import Horizontal, Vertical
from textual import on

import funciones as f
import planteo_hipotesis as ph


class CalculadoraEstadistica(App):

    CSS = """
    Input {
        width: 16;
        height: 3;
        text-align: center;
    }

    .valor {
        width: 16;
        height: 3;
    }

    .valor Input {
        text-style: bold;
    }

    /* Fuente más chica */
    Input {
        padding: 0 1;
    }

    Label {
        width: 18;
        content-align: center middle;
    }

    Button {
        width: 18;
    }

    Horizontal {
        height: auto;
        margin: 1 0;
    }

    Vertical {
        width: 1fr;
        padding: 1;
    }
    """

    variables = {
        "media": 0,
        "desvio": 0,
        "muestra": 0,
        "poblacion": 0,
        "x_critico": 0,
        "s_critico": 0,
        "error": 0,
        "desvio_si": True,
    }

    hipotesis = {
        "unilateral": 1,
        "alpha": 0,
        "media_alpha": 0,
        "desvio_alpha": 0,
        "beta": 0,
        "media_beta": 0,
        "desvio_beta": 0,
    }

    BINDINGS = [("d", "toggle_dark", "Toggle dark mode")]

    def action_toggle_dark(self) -> None:
        self.theme = "textual-dark" if self.theme == "textual-light" else "textual-light"

    def fila_horizontal(self, nombre, valor=0):
        nombre = str(nombre)

        return Horizontal(
            Label(nombre),
            Input(value=str(valor), id=f"input_{nombre}", classes="valor"),
            Button(f"Calcular {nombre}", id=f"btn_{nombre}", variant="success"),
        )

    def compose(self) -> ComposeResult:
        yield Header()
        yield Footer()

        yield Horizontal(
            Vertical(
                *[self.fila_horizontal(nombre, valor) for nombre, valor in self.variables.items()]
            ),
            Vertical(
                *[self.fila_horizontal(nombre, valor) for nombre, valor in self.hipotesis.items()]
            ),
        )

    def convertir_valor(self, texto: str):
        texto = texto.strip()

        if texto.lower() == "true":
            return True
        if texto.lower() == "false":
            return False

        try:
            if "." in texto:
                return float(texto)
            return int(texto)
        except ValueError:
            return texto

    def leer_inputs(self) -> None:
        for nombre in self.variables:
            input_widget = self.query_one(f"#input_{nombre}", Input)
            self.variables[nombre] = self.convertir_valor(input_widget.value)

        for nombre in self.hipotesis:
            input_widget = self.query_one(f"#input_{nombre}", Input)
            self.hipotesis[nombre] = self.convertir_valor(input_widget.value)

    def actualizar_input(self, nombre: str, valor) -> None:
        input_widget = self.query_one(f"#input_{nombre}", Input)
        input_widget.value = str(valor)

    def ejecutar_funcion(self, nombre: str) -> None:
        self.leer_inputs()

        try:
            if nombre in self.variables:
                funcion = getattr(f, nombre, None)

                if callable(funcion):
                    resultado = funcion(self.variables, self.hipotesis)
                    self.variables[nombre] = resultado
                    self.actualizar_input(nombre, resultado)
                else:
                    self.notify(f"No existe la función f.{nombre}()")

            elif nombre in self.hipotesis:
                funcion = getattr(ph, nombre, None)

                if callable(funcion):
                    resultado = funcion(self.variables, self.hipotesis)
                    self.hipotesis[nombre] = resultado
                    self.actualizar_input(nombre, resultado)
                else:
                    self.notify(f"No existe la función ph.{nombre}()")

            else:
                self.notify(f"No existe '{nombre}'")

        except Exception as e:
            self.notify(f"Error al ejecutar {nombre}: {e}")

    @on(Button.Pressed)
    def manejar_boton(self, event: Button.Pressed) -> None:
        if event.button.id and event.button.id.startswith("btn_"):
            nombre = event.button.id.replace("btn_", "")
            self.ejecutar_funcion(nombre)


if __name__ == "__main__":
    app = CalculadoraEstadistica()
    app.run()
