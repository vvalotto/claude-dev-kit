# Fase 4: Tests Unitarios — verificación y caja blanca

**Objetivo:** Completar los tests unitarios con el análisis estructural (caja blanca) del código ya implementado, y verificar la cobertura de ramas contra el umbral del proyecto. Los tests de caja negra ya existen: se escribieron en la Fase 3, antes del código.

> **📌 Instrucción de ejecución:** Seguir este archivo de arriba a abajo, en el orden en que aparecen los pasos. No saltar ni reordenar.

**Principios**

- Un test unitario prueba una función o método **de forma aislada**: toda colaboración externa (repositorio, servicio, cliente, sesión de DB, widget, reloj, archivo) se reemplaza por un doble. Sin base de datos, red ni loop de eventos reales.
- Si un caso necesita algo real (DB, red, app Flask o Qt, `qtbot`), **no es de esta fase**: anotalo en la tabla como `pasa a Fase 5` y seguí.
- La caja blanca **completa** a la caja negra: agrega los casos que las particiones no alcanzaron. No la reemplaza ni la modifica.

---

## Paso 1 🔴 — Verificar precondiciones

```bash
python .claude/scripts/validate-setup.py --plan {US_ID} --criteria {M} --complete
pytest tests/unit/ -q
ls docs/plans/{US_ID}-test-design.md
```

Si alguno falla, **no avances**: volvé a la Fase 3. (`{M}` es la cantidad de criterios de aceptación de la HU.)

---

## Paso 2 🔴 — Iniciar tracking

```bash
python .claude/tracking/tracker_cli.py start-phase 4 "Tests Unitarios"
```

---

## Paso 3 — Cargar el contexto de testing

Leé:

1. `docs/plans/{US_ID}-context.md`: `profile`, `thresholds`.
2. El perfil `.claude/skills/implement-us/customizations/{profile}.json`: `test_framework_config` (estructura, markers, fixtures; en perfiles BC-first también `unit_coverage_scope` y `trivial_pieces`) y `component_structure` para las rutas de tests.
3. `docs/plans/{US_ID}-test-design.md`: los casos de caja negra diseñados en la Fase 3.
4. `pyproject.toml`: `[tool.coverage.report]` → `fail_under` (umbral del proyecto) y `[tool.coverage.run]` → `branch`. Si `branch` no está en `true`, **no avances**: la medición de ramas es obligatoria. Preguntale al usuario si lo agregás.

---

## Paso 4 🔴 — Medir cobertura de ramas

```bash
pytest tests/unit/ -q --cov={rutas del código de la US} --cov-branch --cov-report=term-missing
```

`{rutas del código de la US}` son los directorios de los archivos que el plan lista y que tienen test unitario (en perfiles BC-first, `unit_coverage_scope`). Las capas que solo se cubren con integración (routers, repositorios con DB) no cuentan en esta fase. El umbral `fail_under` lo aplica el propio pytest, tomado de `pyproject.toml`; no lo copies a otro lado.

Anotá, por archivo, las **líneas y saltos de rama sin cubrir** que informa `term-missing`.

---

## Paso 5 — Diseñar los casos de caja blanca

Para cada método o función **no trivial** de cada tarea con contrato (los triviales ya quedaron marcados `trivial` en la Fase 3; los `trivial_pieces` del perfil tampoco llevan test unitario):

1. Leé el cuerpo y enumerá: ramas (`if`/`elif`/`else`), condiciones compuestas (cada operando de un `and`/`or`), ciclos (0, 1 y N iteraciones), `try`/`except` y cada `raise`.
2. Marcá cuáles ejerce ya un test existente (caja negra) y cuáles no, apoyándote en el reporte del Paso 4.
3. Para cada camino sin ejercer, agregá un caso a la sección `### Caja blanca` de la tarea en `docs/plans/{US_ID}-test-design.md`:

| Método | Camino / rama | Entrada que lo ejerce | Resultado esperado | Dobles |
|---|---|---|---|---|
| `Clase.metodo` | `except RepoError` | repo doble que lanza `RepoError` | lanza `ServicioNoDisponible` | repo |

4. **Rama inalcanzable** (código defensivo que ninguna entrada válida del contrato puede ejercer): no inventes un test artificial. Anotala como `inalcanzable — {motivo}` y avisale al usuario en el Paso 8: es señal de código muerto o de una partición que faltó. No uses `# pragma: no cover` sin aprobación explícita.
5. Si el camino solo se puede ejercer con algo real, anotalo `pasa a Fase 5` e indicá la arista `A → B` (o `A → borde:{nombre}` si es un recurso externo). La Fase 5 lo toma como fila de su tabla.

---

## Paso 6 — Escribir los tests de caja blanca

Escribilos en el mismo archivo de test del componente, siguiendo el layout del perfil (`tests/unit/…`), con las mismas reglas de la Fase 3:

- un test por camino; `pytest.mark.parametrize` con `ids` que nombren el camino (`"repo_caido"`, `"lista_vacia"`);
- un comportamiento por test, con estructura preparar, ejecutar, verificar;
- dobles en las fronteras (`unittest.mock` o `monkeypatch`);
- aserciones sobre el resultado o sobre interacciones que forman parte del contrato; nunca sobre atributos privados ni sobre el orden de llamadas internas.

**No modifiques los tests de caja negra** para que pasen. Si un test de la Fase 3 resulta incorrecto, informalo al usuario antes de tocarlo.

---

## Paso 7 🔴 — Ejecutar y cerrar la cobertura

```bash
pytest tests/unit/ -q --cov={rutas del código de la US} --cov-branch --cov-report=term-missing
```

Repetí los Pasos 5 y 6 hasta que:

- todos los tests pasen;
- se alcance el `fail_under` del proyecto;
- toda rama alcanzable esté ejercida (quedan sin cubrir solo las marcadas `inalcanzable` o `pasa a Fase 5`).

---

## Paso 8 🔴 — STOP — Presentar y obtener aprobación

Presentá al usuario:

- la tabla completa de `docs/plans/{US_ID}-test-design.md`: por método, caja negra (particiones y límites) y caja blanca;
- el resultado de `pytest` (cantidad de tests) y la cobertura de líneas y ramas contra el umbral;
- las ramas `inalcanzable` y los casos `pasa a Fase 5`, si hay.

Pedí una de estas tres respuestas (vocabulario común, ver `conventions.md`):

- **[aprobar]** — se avanza.
- **[ajustar {indicación}]** — modificá, repetí el Paso 7 y volvé a presentar.
- **[rechazar]** — preguntá el motivo y volvé al Paso 5, o a la Fase 3 si el problema está en la implementación.

Cualquier otra respuesta no se interpreta: preguntá cuál de las tres opciones corresponde. Solo **[aprobar]** avanza.

---

## ✅ Checklist de Salida

- [ ] `pytest tests/unit/ -q` pasa completo.
- [ ] La cobertura alcanza el `fail_under` de `pyproject.toml`, medida con ramas.
- [ ] Toda rama alcanzable está ejercida; las demás están anotadas en `docs/plans/{US_ID}-test-design.md`.
- [ ] Cada método no trivial tiene su fila de caja negra y, si corresponde, de caja blanca.
- [ ] Ningún test unitario usa DB, red ni loop de eventos reales.
- [ ] El usuario respondió **[aprobar]**.

Si algún ítem queda sin marcar, no cierres la fase.

---

## 🚫 Si un test falla — Protocolo de recuperación

1. Leé el output completo del error; no asumas la causa.
2. Identificá dónde está el problema:
   - **Implementación** (el test es correcto): reabrí la tarea marcando `- [ ] T{n}` en el plan, volvé a la Fase 3, corregí y regresá acá.
   - **Test de caja blanca** (mal escrito, fixture incorrecto): corregilo en esta fase.
   - **Test de caja negra**: informá al usuario antes de modificarlo; si el contrato es ambiguo, volvé a la Fase 2.
3. Volvé a ejecutar el Paso 7. No avances hasta que todo pase.
4. Si tras 2 intentos de corrección sigue fallando, informá al usuario antes de continuar.

---

## Paso 9 🔴 — Cerrar tracking

```bash
python .claude/tracking/tracker_cli.py end-phase 4
```

Informá en una línea: `✅ Fase 4 completa: {N} tests, cobertura de ramas {X}%`. Devolvé el control al orquestador (`skill.md`), que decide la próxima fase.

---

**Fase anterior:** [Fase 3: Implementación Guiada por Tareas](./phase-3-implementation.md)
**Siguiente fase:** [Fase 5: Tests de Integración](./phase-5-integration-tests.md)
