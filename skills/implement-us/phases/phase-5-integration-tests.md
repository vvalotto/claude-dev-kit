# Fase 5: Tests de Integración

**Objetivo:** Verificar que los módulos y paquetes del proyecto **se usan correctamente entre sí**: que lo que el llamador supone del colaborador es lo que el colaborador hace realmente.

> **📌 Instrucción de ejecución:** Seguir este archivo de arriba a abajo, en el orden en que aparecen los pasos. No saltar ni reordenar.

**Principios**

- Un test unitario sustituye al colaborador por un doble, así que pasa aunque el colaborador real tenga otra firma, otro tipo de retorno o lance otra excepción. La integración detecta ese desvío de contrato: llama al colaborador **real**.
- La unidad de diseño es la **arista de dependencia** `A → B` (el módulo A usa al módulo B). Cada arista entre módulos propios necesita su test.
- Los módulos propios se integran **reales**. Solo se sustituye el **borde externo**: red, servicios de terceros, reloj, azar. La base de datos usa una base de prueba; el filesystem, `tmp_path`.
- Que el `import` exista y respete la dirección de dependencias es un chequeo **estático** (Fase 3 y guía de diseño), no esta fase.

---

## Paso 1 🔴 — Verificar precondiciones

```bash
python .claude/scripts/validate-setup.py --plan {US_ID} --criteria {M} --complete
pytest tests/unit/ -q
ls docs/plans/{US_ID}-test-design.md
```

Si alguno falla, **no avances**: volvé a la Fase 3 o a la Fase 4 según corresponda. (`{M}` es la cantidad de criterios de aceptación de la HU.)

---

## Paso 2 🔴 — Iniciar tracking

```bash
python .claude/tracking/tracker_cli.py start-phase 5 "Tests de Integración"
```

---

## Paso 3 — Cargar el contexto de testing

Leé:

1. `docs/plans/{US_ID}-context.md`: `profile`.
2. El perfil `.claude/skills/implement-us/customizations/{profile}.json`:
   - `test_framework_config`: markers, fixtures requeridas y, si existe, `test_structure.integration_tests` (ruta y naming);
   - si el perfil no define `integration_tests`, las rutas de integración son las entradas de `test_files` en `component_structure` que empiezan por `tests/integration/`.
3. La guía de diseño (`design_guide`): reglas de dirección de dependencias y sus comandos de verificación.
4. `docs/plans/{US_ID}-test-design.md`: los casos marcados `pasa a Fase 5` en la Fase 4.

---

## Paso 4 🔴 — Obtener las aristas de dependencia

```bash
python .claude/scripts/validate-setup.py --edges {US_ID}
```

Lee los archivos Python que lista el plan y muestra:

- las **aristas propias** (`app/servicio.py → app/repositorio.py`): dependencias entre módulos del proyecto, de la US o ya existentes;
- los **bordes externos** por archivo (terceros y módulos con efectos: `requests`, `sqlite3`, `time`, `os`…).

Revisá cada arista contra las reglas de dependencia de la guía de diseño (sus comandos de verificación). Una arista prohibida es un **defecto de implementación**: reabrí la tarea (`- [ ] T{n}`) y volvé a la Fase 3. Si el script informa un archivo listado que no existe, también.

---

## Paso 5 — Diseñar los casos de integración

Agregá la sección `## Integración` a `docs/plans/{US_ID}-test-design.md` con **una fila por arista propia**:

| Arista | Camino feliz: qué se verifica | Falla del contrato | Bordes sustituidos | AC |
|---|---|---|---|---|
| `app/servicio.py` → `app/repositorio.py` | firma, tipos de entrada y salida, efecto observable | excepción que B declara en su contrato y A debe manejar | reloj | AC1 |

- **Mínimo por arista:** un caso feliz y un caso de falla. La falla es una excepción declarada en el contrato de B, o una salida inválida o vacía de B. Si ninguna aplica, escribí `n/a — {motivo}`.
- **Casos `pasa a Fase 5`** de la Fase 4: agregalos como filas. Si el caso ejercita un borde externo y no una arista propia, usá `{origen} → borde:{nombre}` y verificá que el origen maneja la falla del borde.
- **Cobertura de componentes:** todo componente que el perfil ubica en integración (routers, repositorios con DB, vistas con `qtbot`) aparece en al menos una fila.

---

## Paso 6 — Escribir los tests

Escribilos en las rutas que el perfil declara (Paso 3), usando `.claude/templates/testing/test-integration.py.tpl`: una clase por arista.

- Los módulos propios, **reales**; sin dobles entre ellos.
- Bordes externos: base de prueba para la DB, `tmp_path` para archivos, doble para red, terceros y reloj.
- Qt: modo offscreen (`QT_QPA_PLATFORM=offscreen`); esperá señales con `qtbot.waitSignal`, nunca con `sleep`.
- Cada test es independiente de los demás: sus fixtures crean y **limpian** lo que usan (base, archivos, hilos).
- Determinísticos: sin orden implícito, sin dependencia de la hora ni de la red real.
- Marcador `@pytest.mark.integration` (y los que el perfil defina).
- Aserciones sobre resultados y efectos observables del contrato, no sobre atributos privados.

---

## Paso 7 🔴 — Ejecutar

```bash
pytest tests/integration/ -q
pytest -q
```

Corré **dos veces seguidas**: el resultado debe ser idéntico. Un test que cambia entre corridas es inestable y se corrige antes de seguir. No se corre en paralelo cuando hay base de datos compartida. No hay umbral de cobertura en esta fase: la cobertura la mide la Fase 4.

---

## Paso 8 🔴 — Comprobar la tabla

```bash
python .claude/scripts/validate-setup.py --edges {US_ID} --check
```

Falla si alguna arista propia no tiene fila en `## Integración`. Corregí la tabla y volvé a ejecutarlo.

---

## Paso 9 🔴 — STOP — Presentar y obtener aprobación

Presentá al usuario:

- la sección `## Integración` completa;
- el resultado de `pytest` (cantidad de tests de integración y de la suite);
- las aristas con `n/a` y las que el Paso 4 marcó como prohibidas, si hay.

Pedí una de estas tres respuestas (vocabulario común, ver `conventions.md`):

- **[aprobar]** — se avanza.
- **[ajustar {indicación}]** — modificá, repetí los Pasos 7 y 8, y volvé a presentar.
- **[rechazar]** — preguntá el motivo y volvé al Paso 5, o a la Fase 3 si el problema está en la implementación.

Cualquier otra respuesta no se interpreta: preguntá cuál de las tres opciones corresponde. Solo **[aprobar]** avanza.

---

## ✅ Checklist de Salida

- [ ] `validate-setup.py --edges {US_ID} --check` pasó sin errores.
- [ ] `pytest tests/integration/ -q` y `pytest -q` pasan, y dos corridas seguidas dan el mismo resultado.
- [ ] Cada arista propia tiene un caso feliz y uno de falla (o `n/a` con motivo).
- [ ] Ningún test de integración sustituye un módulo propio por un doble.
- [ ] El usuario respondió **[aprobar]**.

Si algún ítem queda sin marcar, no cierres la fase.

---

## 🚫 Si un test falla — Protocolo de recuperación

1. Leé el output completo del error; no asumas la causa.
2. Identificá dónde está el problema:
   - **Contrato roto entre módulos** (el llamador espera otra cosa que lo que el colaborador hace): decidí cuál de los dos tiene razón según el contrato del plan. Si es el código, reabrí la tarea (`- [ ] T{n}`) y volvé a la Fase 3; si es el contrato, volvé a la Fase 2.
   - **Test mal escrito** (fixture que no limpia, borde mal sustituido): corregilo en esta fase.
3. Volvé a ejecutar el Paso 7. No avances hasta que todo pase.
4. Si tras 2 intentos de corrección sigue fallando, informá al usuario antes de continuar.

---

## Paso 10 🔴 — Cerrar tracking

```bash
python .claude/tracking/tracker_cli.py end-phase 5
```

Informá en una línea: `✅ Fase 5 completa: {N} aristas, {K} tests de integración`. Devolvé el control al orquestador (`skill.md`), que decide la próxima fase.

---

**Fase anterior:** [Fase 4: Tests Unitarios](./phase-4-unit-tests.md)
**Siguiente fase:** [Fase 6: Validación BDD](./phase-6-bdd-validation.md)
