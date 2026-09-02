# Estadística Aplicada

Funciones de apoyo para ejercicios de estimación, tamaño de muestra,
potencia y contrastes. El código reutilizable está en estadistica/; los
programas ejecutables y ejemplos están separados en scripts/ y ejemplos/.

## Instalación

Requisitos:

- Python 3.10 o superior.
- Conexión a Internet para descargar las dependencias.

Desde la raíz del repositorio, ejecutá el instalador según tu sistema:

### Windows

En PowerShell o en el símbolo del sistema:

    py scripts/install.py

### macOS y Linux

    python3 scripts/install.py

El instalador crea el entorno virtual `.venv`, instala NumPy, SciPy y
Textual, y verifica que la aplicación pueda iniciarse. Después, activá el
entorno:

    # Windows PowerShell
    .\.venv\Scripts\Activate.ps1

    # Windows CMD
    .venv\Scripts\activate.bat

    # macOS y Linux
    source .venv/bin/activate

## Uso

Con el entorno virtual activado, ejecutá desde la raíz del repositorio:

    python -m ejemplos.final
    python -m ejemplos.ejercicios
    python -m scripts.contraste

Las funciones reciben los diccionarios variables e hipotesis usados en
los apuntes. Por ejemplo:

    from estadistica.intervalos import intervalo_media

    variables = {
        "media": 65.5,
        "desvio": 1.2,
        "muestra": 12,
        "poblacion": 0,
        "desvio_si": False,
    }
    hipotesis = {"alpha": 0.05, "unilateral": 0}
    print(intervalo_media(variables, hipotesis))

Los módulos se pueden importar sin ejecutar ejemplos ni pedir datos por
consola.

## API y TUI

La API y la interfaz visual comparten el mismo catálogo de variables.

Desde la raíz, el comando principal abre la TUI y deja la API HTTP activa en
segundo plano:

    ./scripts/start_api.sh

También se puede iniciar directamente con Python:

    python -m api

La TUI muestra los datos del ejercicio y las hipótesis en columnas separadas.
Primero se elige qué resolver; entonces solo aparecen las entradas relevantes
para ese cálculo. El resultado resuelto se presenta en el panel central, con
el formato de respuesta usado en la guía de problemas. Los valores se
actualizan automáticamente al escribir. También se puede ejecutar cada modo
por separado:

En el panel inferior derecho, **Agregar datos** permite cargar una lista de
observaciones como JSON (`[1, 2, 2, 3]` o pares `valor`/`frecuencia`) o agregar
los pares manualmente.

    python -m api --api-only
    python -m api --tui-only

El ejercicio de la tardanza de los operarios de la fábrica de envases de
vidrio está disponible con el botón **Cargar ejemplo**. En **Tamaño de
muestra** carga σ = 5 minutos, E = 2 minutos y confianza del 99%; el resultado
es n = 42. En **Intervalo de confianza para la media** carga x̄ = 15 minutos y
n = 42; la estimación al 99% es el intervalo [13,0127; 16,9873] minutos.

También puede ejecutarse como ejemplo de consola:

    python -m ejemplos.tardanza

Cuando se inicia mediante `scripts/start_api.sh` desde una terminal
interactiva, el launcher espera Enter al finalizar para que la ventana no se
cierre inmediatamente.

Endpoints:

    curl http://127.0.0.1:8000/variables
    curl -X POST http://127.0.0.1:8000/capabilities \
      -H 'Content-Type: application/json' \
      -d '{
        "variables": {
          "media": 65.5,
          "desvio": 1.2,
          "muestra": 12,
          "desvio_si": false
        },
        "hipotesis": {"alpha": 0.05}
      }'

GET /variables devuelve el catálogo completo. POST /capabilities devuelve
calculable con los cálculos listos y calculations con los datos faltantes
para cada cálculo. Los valores se consideran ingresados cuando la clave está
presente y su valor no es null.
