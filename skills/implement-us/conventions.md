# Convenciones — implement-us

Reglas comunes que cumplen **todos los archivos de fase** y el orquestador (`skill.md`). Si una fase las contradice, vale este archivo.

---

## 1. Instrucción contra ejemplo

Un agente no distingue solo entre lo que debe ejecutar y lo que es ilustración. Por eso:

- **Todo paso es una instrucción en lenguaje natural, en segunda persona imperativa** ("Ejecutá", "Verificá", "Escribí"), con el comando o la acción exacta. Un bloque de código nunca va suelto: lo precede la orden que lo justifica.
- **Un paso marcado con 🔴 es obligatorio y mecánico**: ejecuta un comando y no se avanza hasta que termine bien (precondiciones, tracking, validaciones, aprobación). Un paso sin marca es trabajo del agente (leer, decidir, escribir) y se hace igual, **en el orden en que aparece**.
- **Un ejemplo se presenta como ejemplo** ("Ejemplo:", "Formato:"). No se ponen implementaciones completas de código dentro de una fase: lo que se implementa sale del plan y de las guías del perfil.
- **Nada depende de la conversación.** El agente puede estar en una sesión nueva: todo lo que necesita sale de los artefactos (`artifacts.md`).
- Se escribe en voseo, sin estimaciones de tiempo (PRIN-001).

---

## 2. Esqueleto de un archivo de fase

```markdown
# Fase N: {Nombre}

**Objetivo:** {una frase}

> **📌 Instrucción de ejecución:** Seguir este archivo de arriba a abajo, en el orden en que aparecen los pasos. No saltar ni reordenar.

**Principios** (opcional: las reglas propias de la fase)

## Paso 1 🔴 — Verificar precondiciones      # comandos de validate-setup.py y artefactos previos
## Paso 2 🔴 — Iniciar tracking              # tracker_cli.py start-phase N "Nombre"
## Paso 3… — {pasos de trabajo}
## Paso k 🔴 — STOP — Presentar y obtener aprobación
## ✅ Checklist de Salida
## Paso n 🔴 — Cerrar tracking               # tracker_cli.py end-phase N

**Fase anterior:** …   **Siguiente fase:** …
```

Excepciones: la Fase 0 inicia el tracking después de crearlo (`init`), y la Fase 3 aprueba por componente dentro de su ciclo (ver §3). La Fase 9 cierra además la US con `tracker_cli.py end`.

---

## 3. Aprobación

El usuario decide con **tres respuestas**, y solo con ellas:

| Respuesta | Efecto |
|-----------|--------|
| **[aprobar]** | La fase avanza (a la tarea siguiente en la Fase 3). |
| **[ajustar {indicación}]** | El agente aplica lo indicado, vuelve a validar y presenta de nuevo. |
| **[rechazar]** | El agente pregunta el motivo y vuelve al paso o fase que corresponda. |

Cualquier otra respuesta (un "ok", un "dale", una duda) **no se interpreta como aprobación**: el agente pregunta cuál de las tres opciones corresponde. Solo **[aprobar]** avanza.

**Cuántas aprobaciones hay:** una por fase, al final, antes de cerrar el tracking. Excepciones: la **Fase 0** no tiene aprobación (el usuario decide perfil, BDD y umbrales dentro del paso, y un 🚫 STOP detiene lo que falte) y la **Fase 3** aprueba **por componente**.

| Fase | Qué aprueba el usuario |
|------|------------------------|
| 0 | — (sin aprobación) |
| 1 | Escenarios BDD |
| 2 | Plan de implementación |
| 3 | Cada componente |
| 4 | Tests unitarios (caja blanca) |
| 5 | Tests de integración |
| 6 | Escenarios BDD ejecutados y verificaciones manuales |
| 7 | Resultado de calidad |
| 8 | Documentación |
| 9 | Reporte final |

El paso de aprobación se presenta con el encabezado `🚫 STOP` y termina con las tres respuestas. El agente espera: no sigue por su cuenta mientras no haya **[aprobar]**.

---

## 4. Excepciones de calidad

Un umbral no se relaja para que pase una fase. Si el usuario decide que una métrica no aplica a un componente, lo dice con sus palabras:

`[aceptar excepción {métrica}: {motivo}]`

El agente no propone ni concede excepciones por su cuenta. La excepción se registra con `validate-setup.py --quality {US_ID} --accept {métrica}="{motivo}"`, cubre solo esa métrica y queda en `quality.json` y en el reporte final.

---

## 5. Verificación mecánica

Lo que se puede comprobar con un comando no se comprueba "a ojo". Cada fase valida con `validate-setup.py` (`--context`, `--feature`, `--plan`, `--edges`, `--bdd-results`, `--quality`, `--docs`, `--report`) y los artefactos que genera o consume están en `artifacts.md`. Un comando que falla detiene la fase.

---

## 6. Cuando algo falla

1. Leé el mensaje completo del error; no asumas la causa.
2. Ubicá la fase donde está el origen (puede ser una anterior): el diagnóstico de cada fase dice a cuál volver.
3. Corregí en esa fase y repetí desde sus validaciones, no solo el paso que falló.
4. Tras **2 intentos** fallidos, informá al usuario y no sigas por tu cuenta.

Un checklist de salida incompleto impide cerrar la fase. Un ítem no se marca sin haberlo verificado.

---

## 7. Cierre y retorno

Al terminar, la fase cierra su tracking, informa **una línea** de resultado y **devuelve el control al orquestador** (`skill.md`). La fase no decide cuál es la siguiente: eso lo resuelve el orquestador según `phases` del contexto.

---

**Referenciado por:** `skill.md` y todos los archivos de fase.
