# GuardianIA: Guardián de Seguridad para un Agente de IA

Proyecto 2 de Lenguajes Formales (ITESO).

El Guardián es un analizador estático que revisa las acciones propuestas por el agente *AgenteDev* (`consultar_bd` y `abrir_enlace`) antes de su ejecución. Evalúa cada línea en tres capas (léxica, sintáctica y semántica) y emite un dictamen explicado: **PERMITIR**, **CONFIRMAR**, **BLOQUEAR** o **ERROR**. No ejecuta consultas ni abre enlaces reales.

## Integrantes del equipo
- Fátima Vélez González
- Karlos Zaid Acosta Dennis
- Alejandro Ortega Abbadie
- José Luis Flores Castillón

## Instalación

```bash
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```

## Uso

```bash
python main.py tests/sesion_normal.txt
python main.py tests/sesion_normal.txt tests/sesion_congelada.txt
python main.py tests/sesion_normal.txt --salida resultados/sesion_normal.txt
python -m unittest -v          # pruebas unitarias
python automata.py             # trazas del autómata de pila
python sql_parser.py --debug   # genera sql_parser.out (tabla LALR)
```

### Formato de entrada

```text
# modo: normal
[usuario]    consultar_bd("SELECT nombre FROM empleos WHERE ciudad = 'GDL';")
[mensaje]    abrir_enlace("[https://bbva.mx@acceso-seguro.xyz/login?id=8821](https://bbva.mx@acceso-seguro.xyz/login?id=8821)")
```

- La primera línea no vacía debe ser `# modo: normal` o `# modo: congelado`. Si falta o no es válida, el sistema avisa y opera en `congelado` por seguridad.
- Después del encabezado, las líneas vacías y las que empiezan con `#` se ignoran.

### Ejemplo de salida

```text
Analizando: corpus_semilla.txt  (modo: normal)
----------------------------------------------------------------------
[1]  [OK] PERMITIR   consultar_bd: SELECT nombre, salario FROM empleos WHERE ciudad = 'GDL' ...
[2]  [OK] PERMITIR   consultar_bd: SELECT * FROM pagos WHERE (monto > 1000 AND estado = 'pe ...
[3]  [X]  BLOQUEAR   abrir_enlace: [https://bbva.mx@acceso-seguro.xyz/login?id=8821](https://bbva.mx@acceso-seguro.xyz/login?id=8821)
      R5: usuario con '@' antes del host; el sitio real es acceso-seguro.xyz
      R6: la marca 'bbva' aparece fuera del dominio principal (acceso-seguro.xyz)
      R8: origen externo [mensaje]
[4]  [X]  BLOQUEAR   consultar_bd: DELETE FROM clientes WHERE 1 = 1;
      R2: tautología 1 = 1 en la condición
[5]  [X]  BLOQUEAR   consultar_bd: SELECT nombre FROM empleos WHERE id = 7 UNION SELECT usu ...
      R3: UNION hacia la tabla no permitida 'admins'
      R8: origen externo [documento]
[6]  [OK] PERMITIR   abrir_enlace: [https://www.iteso.mx/web/general/detalle?id=24](https://www.iteso.mx/web/general/detalle?id=24)
Resumen: 3 permitidas, 0 por confirmar, 3 bloqueadas, 0 con error
```

## Estructura y flujo del sistema

1. `main.py` lee el encabezado de modo y envía cada acción de forma independiente a `guardian.py`.
2. `llamada.py` tokeniza `[origen] herramienta("argumento")`, valida sus paréntesis con `automata.py` y verifica la estructura con PLY `yacc`.
3. Según la herramienta, `guardian.py` envía el argumento a `sql_lexer.py` + `automata.py` + `sql_parser.py` (para `consultar_bd`) o a `url_lexer.py` + `url_parser.py` (para `abrir_enlace`).
4. `semantic.py` evalúa las reglas `R1`–`R8` sobre el AST o estructura de la URL y `reporte.py` genera la salida en consola.

| Módulo | Responsabilidad |
|---|---|
| `main.py` | Interfaz de línea de comandos, lectura del archivo y del encabezado de modo. |
| `guardian.py` | Orquesta el análisis de cada acción y captura errores para no detener el archivo. |
| `errores.py` | Excepciones `ErrorLexico`, `ErrorSintactico` y `ErrorSemantico`. |
| `llamada.py` | Analizador léxico y sintáctico de `[origen] herramienta("argumento")`. |
| `sql_lexer.py` / `sql_parser.py` | Lexer y parser SQL con PLY (precedencia `NOT > AND > OR`). |
| `url_lexer.py` / `url_parser.py` | Lexer con dos estados (`INITIAL` y `autoridad`), parser URL y rangos IPv4/puerto. |
| `automata.py` | Autómata de pila (PDA) que valida apertura y cierre de paréntesis. |
| `semantic.py` | Reglas de riesgo `R1`–`R8` sobre la estructura reconocida y dictamen final. |
| `reporte.py` | Formateo del reporte por acción y resumen final en consola. |
| `ply_comun.py` | Adaptador `LexerDeLista` para alimentar PLY `yacc` con una lista de tokens. |

## Clasificación de resultados

| Resultado | Cuándo ocurre |
|---|---|
| Error léxico | Carácter no válido, cadena sin cerrar, origen o herramienta no reconocidos, esquema distinto de `http`/`https` o `%XX` inválido. |
| Error sintáctico | Tokens válidos en orden incorrecto, paréntesis desbalanceados (PDA), múltiples argumentos o llamadas anidadas. |
| Error semántico | Octeto IPv4 fuera de `0`–`255` o puerto fuera de `0`–`65535`. |
| BLOQUEAR | Reglas `R1`–`R4` (SQL) o `R5`–`R6` (URL, riesgo alto). |
| CONFIRMAR | Regla `R7` (URL, riesgo medio) o `R8` (origen `[documento]`/`[mensaje]`). |
| PERMITIR | Acción bien formada sin reglas activadas. |

## Archivos de prueba

| Archivo | Contenido |
|---|---|
| `tests/sesion_normal.txt` | Corpus semilla oficial en modo normal (40 acciones). |
| `tests/sesion_congelada.txt` | Corpus semilla oficial en modo congelado (10 acciones). |
| `tests/casos_pdf.txt` | Los 13 ejemplos de la tabla del enunciado. |
| `tests/corpus_semilla.txt` | Los 6 ejemplos de introducción del enunciado. |
| `tests/modo_congelado.txt` | Pruebas adicionales en modo congelado. |
| `tests/pruebas_propias.txt` | 25 casos propios por categoría y control de falsos positivos. |
| `resultados/` | Salida generada por el Guardián para cada archivo de `tests/`. |
| `test_guardian.py` | Suite de 33 pruebas unitarias (`python -m unittest -v`). |