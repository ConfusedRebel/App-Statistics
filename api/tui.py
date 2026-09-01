"""Interfaz visual para resolver ejercicios de estadística aplicada."""

import json
from math import isfinite
from typing import Any

from textual import on
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, ScrollableContainer, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Footer, Header, Input, Label, Select, Static
from textual.widgets import TextArea

from estadistica.auxiliares import ecuacion_garcia, factor_correccion
from estadistica.contrastes import intervalo_varianza
from estadistica.intervalos import (
    intervalo_desvio,
    intervalo_media,
    s_critico,
    x_critico,
)
from estadistica.muestras import muestra
from estadistica.potencia import calculo_beta

from .catalogo import capabilities_for, catalog


class ListDataModal(ModalScreen[list[dict[str, Any]] | None]):
    """Dialog for entering raw observations as JSON or value/frequency pairs."""

    CSS = """
    ListDataModal {
        align: center middle;
        background: $background 80%;
    }

    #list-data-dialog {
        width: 76;
        max-width: 92%;
        height: auto;
        max-height: 90%;
        padding: 1 2;
        background: $surface;
        border: round $accent;
    }

    #list-data-dialog .section-help {
        height: auto;
        margin: 0 0 1 0;
        color: $text-muted;
    }

    #list-format {
        width: 1fr;
        margin-bottom: 1;
    }

    #list-json {
        height: 10;
        margin-bottom: 1;
    }

    #pair-fields {
        height: auto;
        margin-bottom: 1;
    }

    #pair-fields Label {
        height: auto;
        margin-bottom: 1;
        color: $text-muted;
    }

    #pair-inputs {
        height: 3;
    }

    #pair-inputs Input {
        width: 1fr;
        margin-right: 1;
    }

    #pair-inputs Input:last-of-type {
        margin-right: 0;
    }

    #add-pair {
        width: 1fr;
        margin-top: 1;
    }

    #list-preview {
        height: 7;
        min-height: 4;
        margin-bottom: 1;
        padding: 1;
        overflow-y: auto;
        border: round $panel-lighten-1;
        background: $panel;
    }

    #list-error {
        height: auto;
        min-height: 1;
        margin-bottom: 1;
        color: $error;
    }

    #list-dialog-actions {
        height: 3;
        align: right middle;
    }

    #list-dialog-actions Button {
        min-width: 14;
        margin-left: 1;
    }

    .hidden {
        display: none;
    }
    """

    def __init__(self, entries: list[dict[str, Any]] | None = None) -> None:
        super().__init__()
        self._entries = [dict(entry) for entry in (entries or [])]

    def compose(self) -> ComposeResult:
        with Container(id="list-data-dialog"):
            yield Label("Agregar datos en lista", classes="section-title")
            yield Label(
                "Elegí JSON o agregá pares de valor y frecuencia.",
                classes="section-help",
            )
            yield Select(
                [("JSON", "json"), ("Valor y frecuencia", "pairs")],
                value="json",
                allow_blank=False,
                id="list-format",
            )
            yield Label(
                'Ejemplo: [1, 2, 2, 3] o [{"valor": 2, "frecuencia": 2}]',
                id="json-help",
                classes="section-help",
            )
            yield TextArea(
                self._json_text(),
                language="json",
                id="list-json",
                placeholder="Pegá una lista JSON de números.",
            )
            with Vertical(id="pair-fields", classes="hidden"):
                yield Label(
                    "Agregá cada combinación de valor y frecuencia. "
                    "La frecuencia debe ser un entero positivo."
                )
                with Horizontal(id="pair-inputs"):
                    yield Input(placeholder="Valor", id="pair-value")
                    yield Input(
                        value="1",
                        placeholder="Frecuencia",
                        id="pair-frequency",
                    )
                yield Button("Agregar par", id="add-pair", variant="default")
            yield Static(self._preview_text(), id="list-preview", markup=False)
            yield Static("", id="list-error", markup=False)
            with Horizontal(id="list-dialog-actions"):
                yield Button("Cancelar", id="cancel-list-data")
                yield Button(
                    "Guardar lista",
                    id="save-list-data",
                    variant="primary",
                )

    @staticmethod
    def _parse_number(value: Any) -> int | float | None:
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            number = float(value)
        elif isinstance(value, str):
            try:
                number = float(value.strip().replace(",", "."))
            except ValueError:
                return None
        else:
            return None
        if not isfinite(number):
            return None
        return int(number) if number.is_integer() else number

    @classmethod
    def _make_entry(cls, value: Any, frequency: Any = 1) -> dict[str, Any]:
        parsed_value = cls._parse_number(value)
        parsed_frequency = cls._parse_number(frequency)
        if parsed_value is None:
            raise ValueError("el valor debe ser un número")
        if not isinstance(parsed_frequency, int) or parsed_frequency < 1:
            raise ValueError("la frecuencia debe ser un entero positivo")
        return {"valor": parsed_value, "frecuencia": parsed_frequency}

    @classmethod
    def _parse_json(cls, text: str) -> list[dict[str, Any]]:
        try:
            payload = json.loads(text)
        except json.JSONDecodeError as error:
            raise ValueError(f"JSON inválido: {error.msg}") from error

        if isinstance(payload, dict):
            if (
                isinstance(payload.get("valor"), list)
                and isinstance(payload.get("frecuencia"), list)
            ):
                values = payload["valor"]
                frequencies = payload["frecuencia"]
                if len(values) != len(frequencies):
                    raise ValueError(
                        "valor y frecuencia deben tener la misma cantidad de elementos"
                    )
                payload = [
                    {"valor": value, "frecuencia": frequency}
                    for value, frequency in zip(values, frequencies)
                ]
            else:
                payload = payload.get("datos", payload.get("data"))

        if not isinstance(payload, list) or not payload:
            raise ValueError("la lista JSON debe contener al menos un número")

        entries = []
        for index, item in enumerate(payload, start=1):
            if isinstance(item, dict):
                missing = object()
                value = item.get("valor", item.get("value", missing))
                frequency = item.get(
                    "frecuencia",
                    item.get("frequency", 1),
                )
                if value is missing:
                    raise ValueError(f"falta valor en el elemento {index}")
            else:
                value = item
                frequency = 1
            try:
                entries.append(cls._make_entry(value, frequency))
            except ValueError as error:
                raise ValueError(f"elemento {index}: {error}") from error
        return entries

    def _json_text(self) -> str:
        if not self._entries:
            return ""
        return json.dumps(self._entries, ensure_ascii=False, indent=2)

    def _preview_text(self) -> str:
        if not self._entries:
            return "Todavía no hay datos agregados."
        return "\n".join(
            f"{entry['valor']}  ×  frecuencia {entry['frecuencia']}"
            for entry in self._entries
        )

    def _set_error(self, message: str = "") -> None:
        self.query_one("#list-error", Static).update(message)

    def _update_mode(self) -> None:
        mode = self.query_one("#list-format", Select).value
        is_json = mode == "json"
        self.query_one("#json-help", Label).set_class(not is_json, "hidden")
        self.query_one("#list-json", TextArea).set_class(not is_json, "hidden")
        self.query_one("#pair-fields", Vertical).set_class(is_json, "hidden")
        self._set_error()

    def _add_pair(self) -> None:
        value_input = self.query_one("#pair-value", Input)
        frequency_input = self.query_one("#pair-frequency", Input)
        try:
            entry = self._make_entry(value_input.value, frequency_input.value)
        except ValueError as error:
            self._set_error(str(error).capitalize() + ".")
            return
        self._entries.append(entry)
        value_input.value = ""
        frequency_input.value = "1"
        self.query_one("#list-preview", Static).update(self._preview_text())
        self._set_error()
        value_input.focus()

    def _save(self) -> None:
        if self.query_one("#list-format", Select).value == "json":
            try:
                entries = self._parse_json(self.query_one("#list-json", TextArea).text)
            except ValueError as error:
                self._set_error(str(error).capitalize() + ".")
                return
        else:
            entries = self._entries
            if not entries:
                self._set_error("Agregá al menos un par de valor y frecuencia.")
                return
        self.dismiss(entries)

    def on_mount(self) -> None:
        self._update_mode()

    @on(Select.Changed)
    def handle_format_changed(self) -> None:
        self._update_mode()

    @on(Button.Pressed)
    def handle_button(self, event: Button.Pressed) -> None:
        if event.button.id == "add-pair":
            self._add_pair()
        elif event.button.id == "cancel-list-data":
            self.dismiss(None)
        elif event.button.id == "save-list-data":
            self._save()


class CapabilityApp(App[None]):
    """TUI que consulta el catálogo y resuelve un cálculo por vez."""

    TITLE = "Estadística Aplicada"
    SUB_TITLE = "Resolución guiada de ejercicios"
    HORIZONTAL_BREAKPOINTS = [(0, "-compact"), (140, "-wide")]
    BINDINGS = [
        ("ctrl+l", "clear", "Limpiar"),
    ]

    FIELD_LABELS = {
        "media": "Media muestral",
        "desvio": "Desvío estándar",
        "muestra": "Tamaño de muestra",
        "poblacion": "Tamaño de población",
        "desvio_si": "¿Desvío conocido?",
        "error": "Error tolerable",
        "grados_libertad": "Grados de libertad",
        "a": "Parámetro a",
        "b": "Parámetro b",
        "razon": "Razón de varianzas",
        "x_critico": "X crítico",
        "s_critico": "S crítico",
        "alpha": "Alfa (α)",
        "beta": "Beta (β)",
        "unilateral": "Tipo de cola",
        "media_alpha": "Media nula",
        "media_beta": "Media alternativa",
        "desvio_alpha": "Desvío nulo",
        "desvio_beta": "Desvío alternativo",
    }

    FIELD_PLACEHOLDERS = {
        "media": "ej. 65,5",
        "desvio": "ej. 1,2",
        "muestra": "ej. 12",
        "poblacion": "ej. 100",
        "error": "ej. 0,5",
        "grados_libertad": "ej. 11",
        "a": "ej. 1,96",
        "b": "ej. 2,58",
        "razon": "ej. 1,5",
        "x_critico": "ej. 66,2",
        "s_critico": "ej. 1,8",
        "alpha": "ej. 0,05",
        "beta": "ej. 0,10",
        "unilateral": "-1 / 0 / 1",
        "media_alpha": "ej. 65",
        "media_beta": "ej. 67",
        "desvio_alpha": "ej. 1,2",
        "desvio_beta": "ej. 1,5",
    }

    EXAMPLES = {
        # Ejercicio guiado: empresa de envases de vidrio. Como no se informa
        # el tamaño de la población, se trabaja con la aproximación de
        # población grande (poblacion = 0).
        "intervalo_media": {
            ("variables", "media"): "15",
            ("variables", "desvio"): "5",
            ("variables", "muestra"): "42",
            ("variables", "poblacion"): "0",
            ("variables", "desvio_si"): "sí",
            ("hipotesis", "alpha"): "0,01",
            ("hipotesis", "unilateral"): "0",
        },
        "muestra": {
            ("variables", "desvio"): "5",
            ("variables", "desvio_si"): "sí",
            ("variables", "error"): "2",
            ("hipotesis", "alpha"): "0,01",
        },
        "x_critico": {
            ("variables", "media"): "65,5",
            ("variables", "desvio"): "1,2",
            ("variables", "muestra"): "12",
            ("variables", "poblacion"): "0",
            ("variables", "desvio_si"): "no",
            ("hipotesis", "alpha"): "0,01",
            ("hipotesis", "unilateral"): "0",
        },
        "intervalo_desvio": {
            ("variables", "desvio"): "1,2",
            ("variables", "muestra"): "12",
            ("hipotesis", "alpha"): "0,05",
        },
        "s_critico": {
            ("variables", "desvio"): "1,2",
            ("variables", "muestra"): "12",
            ("hipotesis", "alpha"): "0,05",
            ("hipotesis", "unilateral"): "1",
        },
        "intervalo_varianza": {
            ("variables", "grados_libertad"): "11",
            ("hipotesis", "alpha"): "0,05",
        },
        "factor_correccion": {
            ("variables", "poblacion"): "100",
            ("variables", "muestra"): "20",
        },
        "ecuacion_garcia": {
            ("variables", "a"): "1",
            ("variables", "b"): "2,08389",
            ("hipotesis", "alpha"): "0,01",
        },
        "calculo_beta": {
            ("variables", "desvio"): "1,3",
            ("variables", "muestra"): "10",
            ("hipotesis", "x_critico"): "10,8",
            ("hipotesis", "media_beta"): "10,5",
        },
    }

    CSS = """
    Screen {
        layout: vertical;
        background: $background;
    }

    #body {
        height: 1fr;
        layout: horizontal;
        padding: 0 1;
    }

    #variables, #hipotesis, #center {
        width: 1fr;
        background: $surface;
        border: round $panel-lighten-1;
        padding: 1;
    }

    #variables, #center {
        margin-right: 1;
    }

    #center {
        width: 1.25fr;
        border: round $accent;
        background: $panel;
        overflow-y: auto;
    }

    #variables-scroll, #hipotesis-scroll, #result-scroll {
        height: 1fr;
        scrollbar-size: 1 1;
    }

    .input-row {
        height: 3;
    }

    .input-row.field-idle .input-label {
        color: $text-muted;
    }

    .input-row.field-idle {
        opacity: 60%;
    }

    .input-row.field-relevant .input-label {
        text-style: bold;
    }

    .input-label {
        width: 18;
        min-width: 16;
        content-align: left middle;
        color: $text;
    }

    .value-input {
        width: 1fr;
        min-width: 8;
    }

    .section-title {
        text-style: bold;
        color: $accent;
        margin: 0;
    }

    .section-help, #calculation-help {
        color: $text-muted;
        height: auto;
        margin: 0 0 1 0;
    }

    #calculation-select {
        width: 1fr;
        margin-bottom: 1;
    }

    #side-actions {
        height: auto;
        margin-top: 1;
        align: center middle;
    }

    #side-actions Button {
        width: 1fr;
        margin-right: 1;
    }

    #side-actions Button:last-child {
        margin-right: 0;
    }

    #list-data-panel {
        height: auto;
        margin-top: 1;
        padding-top: 1;
        border-top: round $panel-lighten-1;
    }

    #list-data-preview {
        height: 4;
        padding: 0 1;
        overflow-y: auto;
        color: $text-muted;
    }

    #add-list-data {
        width: 1fr;
        margin-top: 1;
    }

    #context {
        height: auto;
        margin-bottom: 1;
        color: $text-muted;
    }

    #solution-output {
        height: 8;
        border: round $accent;
        padding: 1;
        margin-bottom: 1;
        background: $surface;
    }

    #solution-output.ready {
        border: round $success;
    }

    #solution-output.invalid {
        border: round $error;
    }

    #equation-title {
        margin-top: 1;
    }

    #equation-output {
        height: auto;
        min-height: 10;
        border: round $panel-lighten-1;
        padding: 1;
        margin-bottom: 1;
        background: $surface;
    }

    #equation-output.ready {
        border: round $success;
    }

    #details-title {
        margin-top: 1;
    }

    #results-text {
        padding: 0 1;
        color: $text;
    }

    Input.field-ready {
        border: round $success;
        background: $success 20%;
    }

    Input.field-missing, Input.field-invalid {
        border: round $error;
        background: $error 20%;
    }

    .choice-button {
        width: 1fr;
        margin-right: 1;
    }

    .choice-button:last-child {
        margin-right: 0;
    }

    .choice-button.choice-selected {
        text-style: bold;
        background: $accent;
        color: $text;
    }

    .population-infinite {
        width: 10;
    }

    Screen.-compact #body {
        layout: vertical;
        overflow-y: auto;
    }

    Screen.-compact #variables,
    Screen.-compact #center,
    Screen.-compact #hipotesis {
        width: 100%;
        height: auto;
        min-height: 10;
        margin: 0 0 1 0;
    }

    Screen.-compact #variables-scroll,
    Screen.-compact #hipotesis-scroll {
        height: auto;
        max-height: 40;
    }

    Screen.-compact #center {
        min-height: 31;
    }

    Screen.-compact .input-label {
        width: 24;
        min-width: 20;
    }
    """

    def __init__(self, api_url: str | None = None) -> None:
        super().__init__()
        self.api_url = api_url
        self._catalog = catalog()
        self._selected_calculation = self._catalog["calculations"][0]["name"]
        self._active_fields = self._fields_for(self._selected_calculation)
        self._current_fields = self._active_fields
        self._invalid_fields: set[tuple[str, str]] = set()
        self._choice_values: dict[tuple[str, str], bool] = {
            ("variables", "desvio_si"): False,
        }
        self._population_infinite = True
        self._list_data: list[dict[str, Any]] = []

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal(id="body"):
            with Vertical(id="variables"):
                yield Label("Datos del ejercicio", classes="section-title")
                yield Label(
                    "Verde = completo · rojo = falta · gris = no se usa.",
                    classes="section-help",
                )
                with ScrollableContainer(id="variables-scroll"):
                    for item in self._catalog["variables"]:
                        yield self._input_row(item)
                with Horizontal(id="side-actions"):
                    yield Button(
                        "Cargar ejemplo",
                        id="example",
                        variant="primary",
                        tooltip="Carga un ejercicio de ejemplo para el cálculo elegido.",
                    )
                    yield Button(
                        "Limpiar",
                        id="clear",
                        tooltip="Borra todos los campos (Ctrl+L).",
                    )
            with Vertical(id="center"):
                yield Label("¿Qué querés resolver?", classes="section-title")
                yield Select(
                    self._calculation_options(),
                    value=self._selected_calculation,
                    allow_blank=False,
                    id="calculation-select",
                    tooltip="Elegí el tipo de respuesta que necesitás.",
                )
                yield Static("", id="calculation-help", markup=False)
                if self.api_url:
                    context = f"API activa: {self.api_url}"
                else:
                    context = "Cálculo local con el mismo motor de la API."
                yield Label(context, id="context")
                yield Static(
                    "RESULTADO\nElegí un cálculo y completá los datos visibles.",
                    id="solution-output",
                    markup=False,
                )
                yield Label(
                    "Ecuación y justificación",
                    classes="section-title",
                    id="equation-title",
                )
                yield Static(
                    "La ecuación usada aparecerá cuando los datos estén completos.",
                    id="equation-output",
                    markup=False,
                )
                yield Label(
                    "Estado de los datos",
                    classes="section-title",
                    id="details-title",
                )
                with ScrollableContainer(id="result-scroll"):
                    yield Static(
                        "Completá los datos visibles. El resultado se actualiza al escribir.",
                        id="results-text",
                        markup=False,
                    )
            with Vertical(id="hipotesis"):
                yield Label("Hipótesis", classes="section-title")
                yield Label(
                    "Verde = completo · rojo = falta · gris = no se usa.",
                    classes="section-help",
                )
                with ScrollableContainer(id="hipotesis-scroll"):
                    for item in self._catalog["hipotesis"]:
                        yield self._input_row(item)
                with Vertical(id="list-data-panel"):
                    yield Label("Datos en lista", classes="section-title")
                    yield Label(
                        "Agregá observaciones como JSON o por valor y frecuencia.",
                        classes="section-help",
                    )
                    yield Static(
                        "Sin datos cargados.",
                        id="list-data-preview",
                        markup=False,
                    )
                    yield Button(
                        "Agregar datos",
                        id="add-list-data",
                        variant="primary",
                        tooltip="Carga una lista de observaciones.",
                    )
        yield Footer()

    def _calculation_options(self) -> list[tuple[str, str]]:
        return [
            (calculation["description"], calculation["name"])
            for calculation in self._catalog["calculations"]
        ]

    def _calculation_spec(self, name: str) -> dict[str, Any]:
        return next(
            calculation
            for calculation in self._catalog["calculations"]
            if calculation["name"] == name
        )

    def _fields_for(self, name: str) -> dict[str, set[str]]:
        specification = self._calculation_spec(name)
        fields = {"variables": set(), "hipotesis": set()}

        for group in fields:
            fields[group].update(specification["requires"].get(group, []))
            fields[group].update(specification.get("optional", {}).get(group, []))

        for alternative in (
            *specification.get("requires_any", []),
            *specification.get("requires_value_any", []),
        ):
            for group in fields:
                fields[group].update(alternative.get(group, []))

        if specification.get("conditional") == "beta":
            fields["hipotesis"].update({"beta", "media_alpha", "media_beta"})

        return fields

    def _input_row(self, item: dict[str, str]) -> Horizontal:
        name = item["name"]
        group = item["group"]
        label = Label(self.FIELD_LABELS.get(name, name), classes="input-label")
        label.tooltip = item["description"]
        if (group, name) == ("variables", "desvio_si"):
            return Horizontal(
                label,
                Button(
                    "Sí",
                    id="choice-variables-desvio_si-yes",
                    classes="choice-button",
                    tooltip="El desvío poblacional es conocido.",
                ),
                Button(
                    "No",
                    id="choice-variables-desvio_si-no",
                    classes="choice-button choice-selected",
                    tooltip="El desvío poblacional se estima con la muestra.",
                ),
                id=f"row-{group}-{name}",
                classes="input-row",
            )
        if (group, name) == ("variables", "poblacion"):
            return Horizontal(
                label,
                Button(
                    "Infinita",
                    id="choice-variables-poblacion-infinite",
                    classes="choice-button population-infinite choice-selected",
                    tooltip="Usar la aproximación de población infinita.",
                ),
                Input(
                    placeholder=self.FIELD_PLACEHOLDERS.get(name, item["type"]),
                    id=f"input-{group}-{name}",
                    classes="value-input",
                    tooltip="Ingresá un tamaño poblacional positivo.",
                ),
                id=f"row-{group}-{name}",
                classes="input-row",
            )
        return Horizontal(
            label,
            Input(
                placeholder=self.FIELD_PLACEHOLDERS.get(name, item["type"]),
                id=f"input-{group}-{name}",
                classes="value-input",
                tooltip=item["description"],
            ),
            id=f"row-{group}-{name}",
            classes="input-row",
        )

    @staticmethod
    def _is_choice_field(group: str, name: str) -> bool:
        return (group, name) == ("variables", "desvio_si")

    @staticmethod
    def _is_population_field(group: str, name: str) -> bool:
        return (group, name) == ("variables", "poblacion")

    def _update_choice_styles(self) -> None:
        yes_button = self.query_one("#choice-variables-desvio_si-yes", Button)
        no_button = self.query_one("#choice-variables-desvio_si-no", Button)
        known = self._choice_values[("variables", "desvio_si")]
        yes_button.set_class(known, "choice-selected")
        no_button.set_class(not known, "choice-selected")

        population_button = self.query_one(
            "#choice-variables-poblacion-infinite",
            Button,
        )
        population_button.set_class(
            self._population_infinite,
            "choice-selected",
        )

    def _set_field_value(self, group: str, name: str, raw: Any) -> None:
        if self._is_choice_field(group, name):
            value = self._parse_value(str(raw), "boolean")
            self._choice_values[(group, name)] = value is True
            return
        if self._is_population_field(group, name):
            value = self._parse_value(str(raw), "integer")
            self._population_infinite = value == 0
            input_widget = self.query_one(f"#input-{group}-{name}", Input)
            input_widget.value = "" if self._population_infinite else str(raw)
            return
        self.query_one(f"#input-{group}-{name}", Input).value = str(raw)

    @staticmethod
    def _parse_value(raw: str, expected_type: str = "text") -> Any:
        value = raw.strip()
        if not value:
            return None
        normalized = value.replace(",", ".")
        if expected_type == "boolean":
            if value.casefold() in {"true", "sí", "si", "yes"}:
                return True
            if value.casefold() in {"false", "no"}:
                return False
            return None
        if expected_type == "integer":
            try:
                return int(normalized)
            except ValueError:
                return None
        if expected_type == "number":
            try:
                number = float(normalized)
            except ValueError:
                return None
            return number if isfinite(number) else None
        return value

    def _read_group(self, group: str) -> dict[str, Any]:
        values = {}
        for item in self._catalog[group]:
            name = item["name"]
            input_widget = None
            if not self._is_choice_field(group, name):
                input_widget = self.query_one(f"#input-{group}-{name}", Input)
            row = self.query_one(f"#row-{group}-{name}", Horizontal)
            if input_widget is not None:
                for state in ("field-ready", "field-missing", "field-invalid"):
                    input_widget.remove_class(state)
            row.set_class(name in self._current_fields[group], "field-relevant")
            row.set_class(name not in self._current_fields[group], "field-idle")
            if name not in self._current_fields[group]:
                continue
            if self._is_choice_field(group, name):
                values[name] = self._choice_values[(group, name)]
                continue
            if self._is_population_field(group, name) and self._population_infinite:
                values[name] = 0
                input_widget.add_class("field-ready")
                continue
            raw = input_widget.value.strip()
            value = self._parse_value(raw, item["type"])
            if (
                self._is_population_field(group, name)
                and value is not None
                and value <= 0
            ):
                value = None
            if raw and value is None:
                self._invalid_fields.add((group, name))
                input_widget.add_class("field-invalid")
            elif value is None:
                input_widget.add_class("field-missing")
            elif value is not None:
                values[name] = value
                input_widget.add_class("field-ready")
        return values

    def _read_values(self) -> tuple[dict[str, Any], dict[str, Any]]:
        self._invalid_fields.clear()
        self._current_fields = self._fields_to_highlight()
        return self._read_group("variables"), self._read_group("hipotesis")

    def _fields_to_highlight(self) -> dict[str, set[str]]:
        """Returns fields used by the current formula, including conditions."""

        fields = {
            group: set(names) for group, names in self._active_fields.items()
        }
        if self._selected_calculation == "muestra":
            beta_input = self.query_one("#input-hipotesis-beta", Input)
            beta = self._parse_value(beta_input.value, "number")
            if not isinstance(beta, (int, float)) or beta <= 0:
                fields["hipotesis"].difference_update({"media_alpha", "media_beta"})
        return fields

    def _update_calculation_help(self) -> None:
        specification = self._calculation_spec(self._selected_calculation)
        fields = self._fields_to_highlight()
        visible = []
        for group in ("variables", "hipotesis"):
            labels = [
                self.FIELD_LABELS.get(name, name)
                for name in sorted(fields[group])
            ]
            if labels:
                visible.append(f"{group.capitalize()}: {', '.join(labels)}")
        text = f"{specification['description']}\n" + "\n".join(visible)
        if self._selected_calculation in {"muestra", "intervalo_media"}:
            text += (
                "\n\nEjemplo cargable: tardanza de operarios de una "
                "fábrica de envases de vidrio. Presioná «Cargar ejemplo»."
            )
        self.query_one("#calculation-help", Static).update(text)

    @classmethod
    def _field_label(cls, group: str, name: str) -> str:
        return cls.FIELD_LABELS.get(name, f"{group}.{name}")

    @classmethod
    def _format_missing(cls, missing: str) -> str:
        pieces = []
        for alternative in missing.split(" o "):
            group, _, name = alternative.partition(".")
            pieces.append(cls._field_label(group, name))
        return " o ".join(pieces)

    @staticmethod
    def _format_number(value: float | int) -> str:
        if isinstance(value, int) and not isinstance(value, bool):
            return str(value)
        formatted = f"{value:.4f}".rstrip("0").rstrip(".")
        return formatted.replace(".", ",")

    def _format_result(self, name: str, result: Any) -> str:
        if name in {"intervalo_media", "intervalo_desvio", "s_critico"}:
            if isinstance(result, (tuple, list)) and len(result) == 2:
                return (
                    f"Entre {self._format_number(result[0])} y "
                    f"{self._format_number(result[1])}"
                )
            return self._format_number(result)
        if name == "x_critico":
            if isinstance(result, (tuple, list)) and len(result) == 2:
                return (
                    f"Entre {self._format_number(result[0])} y "
                    f"{self._format_number(result[1])}"
                )
            return f"Xc = {self._format_number(result)}"
        if name == "muestra":
            return f"n = {self._format_number(result)} observaciones"
        if name == "intervalo_varianza":
            return (
                f"Entre {self._format_number(result[0])} y "
                f"{self._format_number(result[1])}"
            )
        if name == "factor_correccion":
            return f"Factor = {self._format_number(result)}"
        if name == "ecuacion_garcia":
            return f"n ≈ {self._format_number(result)} observaciones"
        if name == "calculo_beta":
            return f"β = {self._format_number(result)}"
        return str(result)

    def _formula_details(
        self,
        variables: dict[str, Any],
        hipotesis: dict[str, Any],
    ) -> tuple[str, str, str]:
        """Devuelve la fórmula, su sustitución y el criterio de elección."""

        name = self._selected_calculation
        number = self._format_number
        alpha = hipotesis.get("alpha")
        unilateral = hipotesis.get("unilateral", 0)
        if alpha is None:
            tail_alpha = 0.0
            tail_name = "bilateral"
        elif unilateral:
            tail_alpha = alpha
            tail_name = "inferior" if unilateral == -1 else "superior"
        else:
            tail_alpha = alpha / 2
            tail_name = "bilateral"
        probability = number(1 - tail_alpha)

        if name in {"intervalo_media", "x_critico"}:
            sample = variables["muestra"]
            known_deviation = variables["desvio_si"]
            critical = (
                f"z_({probability})"
                if known_deviation
                else f"t_({probability}; {sample - 1})"
            )
            deviation_symbol = "σ" if known_deviation else "s"
            formula = (
                f"IC(μ) = x̄ ± {critical} · {deviation_symbol}/√n"
            )
            population = variables.get("poblacion", 0)
            substituted = (
                f"IC(μ) = {number(variables['media'])} ± {critical} · "
                f"{number(variables['desvio'])}/√{number(sample)}"
            )
            if population > 0:
                formula += " · √((N−n)/N)"
                substituted += (
                    f" · √(({number(population)}−{number(sample)})/"
                    f"{number(population)})"
                )
            if name == "x_critico":
                formula = f"x_c ({tail_name}) = " + formula.split(" = ", 1)[1]
                reason = (
                    "Se usa la misma distribución del intervalo de la media; "
                    f"como el contraste es {tail_name}, se conserva el límite "
                    "correspondiente en lugar del intervalo completo."
                )
            else:
                reason = (
                    "Para la media se usa Z cuando el desvío poblacional es "
                    "conocido y t de Student cuando se estima con la muestra. "
                    "La corrección finita solo se agrega si N es finita."
                )
            return formula, substituted, reason

        if name in {"intervalo_desvio", "s_critico"}:
            sample = variables["muestra"]
            degrees = sample - 1
            lower_probability = number(tail_alpha)
            upper_probability = number(1 - tail_alpha)
            formula = (
                "IC(σ) = [√((n−1)s²/χ²_(1−α/2; n−1)), "
                "√((n−1)s²/χ²_(α/2; n−1))]"
            )
            substituted = (
                f"IC(σ) = [√(({number(sample)}−1)·{number(variables['desvio'])}²/"
                f"χ²_({upper_probability}; {number(degrees)})), "
                f"√(({number(sample)}−1)·{number(variables['desvio'])}²/"
                f"χ²_({lower_probability}; {number(degrees)}))]"
            )
            if name == "s_critico":
                reason = (
                    "Se usa χ² porque la distribución de (n−1)s²/σ² es chi-cuadrado. "
                    f"Para un contraste {tail_name} se informa solo el límite pedido."
                )
            else:
                reason = (
                    "Se usa χ² porque permite estimar la variabilidad poblacional "
                    "a partir del desvío muestral; no corresponde Z o t, que se usan "
                    "para medias."
                )
            return formula, substituted, reason

        if name == "muestra":
            deviation = number(variables["desvio"])
            error = number(variables["error"])
            beta = hipotesis.get("beta", 0)
            if beta > 0:
                media_alpha = number(hipotesis["media_alpha"])
                media_beta = number(hipotesis["media_beta"])
                formula = (
                    "n = ((z_(1−α/2) + z_(1−β)) · σ / "
                    "|μ₁−μ₀|)²"
                )
                substituted = (
                    f"n = ((z_(1−{number(alpha / 2)}) + z_(1−{number(beta)})"
                    f") · {deviation} / |{media_beta}−{media_alpha}|)²"
                )
                reason = (
                    "Se usa la variante de potencia porque β fue indicado: el tamaño "
                    "debe controlar simultáneamente el error de muestreo y la "
                    "probabilidad de detectar la diferencia entre medias."
                )
            elif variables["desvio_si"]:
                formula = "n = (z_(1−α/2) · σ / E)²"
                substituted = (
                    f"n = (z_(1−{number(alpha / 2)}) · {deviation} / "
                    f"{error})²"
                )
                reason = (
                    "Se usa Z porque el desvío poblacional es conocido y el objetivo "
                    "es fijar el error máximo E de la estimación."
                )
            else:
                formula = "n = ceil((t_(1−α/2; n−1) · s / E)²)"
                substituted = (
                    f"n = ceil((t_(1−{number(alpha / 2)}; n−1) · "
                    f"{deviation} / {error})²)"
                )
                reason = (
                    "Se usa t de Student porque el desvío poblacional no es conocido; "
                    "como t depende de n, se resuelve iterativamente."
                )
            if variables.get("poblacion", 0) > 0:
                formula += " y corrección por población finita"
                substituted += f"; N = {number(variables['poblacion'])}"
            return formula, substituted, reason

        if name == "intervalo_varianza":
            degrees = variables["grados_libertad"]
            formula = "ICχ² = [χ²_(α/2; ν), χ²_(1−α/2; ν)]"
            substituted = (
                f"ICχ² = [χ²_({number(alpha / 2)}; {number(degrees)}), "
                f"χ²_({number(1 - alpha / 2)}; {number(degrees)})]"
            )
            reason = (
                "Se usa la distribución chi-cuadrado porque el dato solicitado "
                "es un intervalo de sus cuantiles para ν grados de libertad."
            )
            return formula, substituted, reason

        if name == "factor_correccion":
            formula = "FPC = √((N−n)/N)"
            substituted = (
                f"FPC = √(({number(variables['poblacion'])}−"
                f"{number(variables['muestra'])})/{number(variables['poblacion'])})"
            )
            reason = (
                "Se aplica esta corrección únicamente porque la muestra proviene "
                "de una población finita; no reemplaza el intervalo o contraste."
            )
            return formula, substituted, reason

        if name == "ecuacion_garcia":
            ratio = variables.get("razon")
            if ratio is None:
                ratio = variables["b"] / variables["a"]
            coefficient = (
                f"z_(1−α/2) · ((r^(1/3)+1)/(2(r^(1/3)−1)))"
            )
            formula = "n ≈ 1 + (2/9)(C + √(C²+1))³, C = " + coefficient
            substituted = (
                f"r = {number(ratio)}; C = z_(1−{number(alpha / 2)}) · "
                f"(({number(ratio)}^(1/3)+1)/(2({number(ratio)}^(1/3)−1)))"
            )
            reason = (
                "Se usa la ecuación de García porque el ejercicio pide el tamaño "
                "aproximado asociado a una relación de varianzas; no es un intervalo "
                "de media ni de desvío."
            )
            return formula, substituted, reason

        if name == "calculo_beta":
            critical = hipotesis.get("x_critico", variables.get("x_critico"))
            alternative = hipotesis.get("media_beta", hipotesis.get("desvio_beta"))
            formula = "β = Φ((x_c − μ₁)/(σ/√n))"
            substituted = (
                f"β = Φ(({number(critical)}−{number(alternative)})/"
                f"({number(variables['desvio'])}/√{number(variables['muestra'])}))"
            )
            reason = (
                "Se usa la CDF normal porque β es la probabilidad de no rechazar "
                "la hipótesis bajo un valor alternativo en un contraste unilateral."
            )
            return formula, substituted, reason

        raise ValueError(f"No hay fórmula documentada para {name}")

    def _run_calculation(
        self,
        variables: dict[str, Any],
        hipotesis: dict[str, Any],
    ) -> Any:
        name = self._selected_calculation
        if name == "intervalo_media":
            return intervalo_media(variables, hipotesis)
        if name == "x_critico":
            return x_critico(variables, hipotesis)
        if name == "intervalo_desvio":
            return intervalo_desvio(variables, hipotesis)
        if name == "s_critico":
            return s_critico(variables, hipotesis)
        if name == "muestra":
            return muestra(variables, hipotesis)
        if name == "intervalo_varianza":
            return intervalo_varianza(variables["grados_libertad"], hipotesis["alpha"])
        if name == "factor_correccion":
            return factor_correccion(variables["poblacion"], variables["muestra"])
        if name == "ecuacion_garcia":
            razon = variables.get("razon")
            a = variables.get("a", 1)
            b = variables.get("b", razon if razon is not None else 1)
            return ecuacion_garcia(hipotesis["alpha"], a, b, razon=razon)
        if name == "calculo_beta":
            return calculo_beta(variables, hipotesis)
        raise ValueError(f"Cálculo no reconocido: {name}")

    def _analyze(self) -> None:
        variables, hipotesis = self._read_values()
        self._update_calculation_help()
        capability = capabilities_for(variables, hipotesis)
        selected = next(
            calculation
            for calculation in capability["calculations"]
            if calculation["name"] == self._selected_calculation
        )
        solution_widget = self.query_one("#solution-output", Static)
        equation_widget = self.query_one("#equation-output", Static)
        solution_widget.set_class(False, "ready")
        solution_widget.set_class(False, "invalid")
        equation_widget.set_class(False, "ready")
        solution_widget.tooltip = None
        equation_widget.tooltip = None

        if self._invalid_fields:
            invalid_labels = ", ".join(
                self._field_label(group, name)
                for group, name in sorted(self._invalid_fields)
            )
            solution = (
                "RESULTADO\nDatos incompletos\n\n"
                f"Revisá: {invalid_labels}\n"
                "Usá números válidos en los campos marcados."
            )
            solution_widget.set_class(True, "invalid")
            detail = [
                "Hay datos con formato inválido.",
                "Los campos problemáticos están marcados en rojo.",
            ]
            equation = "La ecuación se mostrará cuando los datos sean válidos."
        elif selected["ready"]:
            try:
                calculated = self._run_calculation(variables, hipotesis)
                formula, substituted, reason = self._formula_details(
                    variables,
                    hipotesis,
                )
                solution = (
                    "RESULTADO\n"
                    f"{selected['description']}\n\n"
                    f"Resp.: {self._format_result(self._selected_calculation, calculated)}"
                )
                if self._selected_calculation == "intervalo_media":
                    solution += (
                        f"\nMedia estimada: x̄ = "
                        f"{self._format_number(variables['media'])}"
                    )
                solution_widget.set_class(True, "ready")
                solution_widget.tooltip = f"Ecuación con tus valores:\n{substituted}"
                equation = (
                    f"ECUACIÓN\n{formula}\n\n"
                    f"CON TUS VALORES\n{substituted}\n\n"
                    f"POR QUÉ\n{reason}"
                )
                equation_widget.tooltip = (
                    f"Cálculo sustituido:\n{substituted}\n\n{reason}"
                )
                equation_widget.set_class(True, "ready")
                detail = [
                    "Todos los datos requeridos están completos.",
                    "El resultado se expresa con hasta cuatro decimales.",
                ]
            except (KeyError, TypeError, ValueError) as error:
                solution = (
                    "RESULTADO\nNo se pudo resolver\n\n"
                    f"Revisá los valores: {error}"
                )
                solution_widget.set_class(True, "invalid")
                detail = ["Los datos están presentes, pero sus valores no son válidos."]
                equation = "No se pudo determinar una ecuación válida para estos valores."
        else:
            missing = [self._format_missing(item) for item in selected["missing"]]
            solution = (
                "RESULTADO\nDatos pendientes\n\n"
                "Completá los campos que faltan:\n"
                + "\n".join(f"• {item}" for item in missing)
            )
            detail = [
                f"Cálculo elegido: {selected['description']}",
                "Solo se tienen en cuenta los datos visibles.",
            ]
            equation = "La ecuación usada aparecerá cuando completes los datos faltantes."

        solution_widget.update(solution)
        equation_widget.update(equation)
        self.query_one("#results-text", Static).update("\n".join(detail))

    @staticmethod
    def _list_preview_text(entries: list[dict[str, Any]]) -> str:
        if not entries:
            return "Sin datos cargados."
        return "\n".join(
            f"{entry['valor']} × {entry['frecuencia']}"
            for entry in entries
        )

    def _open_list_data(self) -> None:
        self.push_screen(
            ListDataModal(self._list_data),
            self._list_data_saved,
        )

    def _list_data_saved(self, entries: list[dict[str, Any]] | None) -> None:
        if entries is None:
            return
        self._list_data = entries
        self.query_one("#list-data-preview", Static).update(
            self._list_preview_text(entries)
        )

    def _set_example(self) -> None:
        self._clear()
        for (group, name), value in self.EXAMPLES[self._selected_calculation].items():
            self._set_field_value(group, name, value)
        self._update_choice_styles()
        self._analyze()

    def _clear(self) -> None:
        for group in ("variables", "hipotesis"):
            for item in self._catalog[group]:
                if self._is_choice_field(group, item["name"]):
                    continue
                if self._is_population_field(group, item["name"]):
                    continue
                self.query_one(
                    f"#input-{group}-{item['name']}",
                    Input,
                ).value = ""
        self._choice_values[("variables", "desvio_si")] = False
        self._population_infinite = True
        self._list_data = []
        self.query_one("#input-variables-poblacion", Input).value = ""
        self._update_choice_styles()
        self.query_one("#list-data-preview", Static).update("Sin datos cargados.")
        self._analyze()

    def on_mount(self) -> None:
        self._update_calculation_help()
        self._analyze()
        self._focus_first_active_input()

    def _focus_first_active_input(self) -> None:
        for group in ("variables", "hipotesis"):
            for item in self._catalog[group]:
                if item["name"] in self._active_fields[group]:
                    if self._is_choice_field(group, item["name"]):
                        self.query_one(
                            "#choice-variables-desvio_si-no",
                            Button,
                        ).focus()
                        return
                    self.query_one(
                        f"#input-{group}-{item['name']}",
                        Input,
                    ).focus()
                    return

    @on(Select.Changed)
    def handle_calculation_changed(self, event: Select.Changed) -> None:
        if event.select.id != "calculation-select":
            return
        if not isinstance(event.value, str):
            return
        self._selected_calculation = event.value
        self._active_fields = self._fields_for(event.value)
        self._update_calculation_help()
        self._analyze()
        self._focus_first_active_input()

    @on(Input.Changed)
    def handle_input_changed(self, event: Input.Changed) -> None:
        if (
            event.input.id == "input-variables-poblacion"
            and event.value.strip()
        ):
            self._population_infinite = False
            self._update_choice_styles()
        self._analyze()

    def action_clear(self) -> None:
        self._clear()

    @on(Button.Pressed)
    def handle_button(self, event: Button.Pressed) -> None:
        if event.button.id == "example":
            self._set_example()
        elif event.button.id == "clear":
            self._clear()
        elif event.button.id == "add-list-data":
            self._open_list_data()
        elif event.button.id == "choice-variables-desvio_si-yes":
            self._choice_values[("variables", "desvio_si")] = True
            self._update_choice_styles()
            self._analyze()
        elif event.button.id == "choice-variables-desvio_si-no":
            self._choice_values[("variables", "desvio_si")] = False
            self._update_choice_styles()
            self._analyze()
        elif event.button.id == "choice-variables-poblacion-infinite":
            self._population_infinite = True
            self.query_one("#input-variables-poblacion", Input).value = ""
            self._update_choice_styles()
            self._analyze()
