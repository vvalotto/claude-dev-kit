"""
Tests de scripts/validate-setup.py — modos --tools, --context, --feature, --plan (con --complete), --edges,
--bdd-results, --quality, --docs y --report.

Cubre: parse_frontmatter, validate_context_data, run_context_check,
_profile_test_plugins y run_tools_check.
"""
import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parent.parent / "scripts" / "validate-setup.py"
spec = importlib.util.spec_from_file_location("validate_setup", SCRIPT)
vs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vs)

CONTEXT = """---
us_id: "US-042"
us_title: "Alta: de producto"
us_points: 3
us_priority: "Alta"
us_file: "docs/plans/US-042-us.md"
hu_source: "Jira PROJ-123"
hu_type: "nueva funcionalidad"
bdd: true
phases: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
profile: "generic-python"
architecture_pattern: "generic"
architecture_doc: "none"
architecture_match: unknown
project_context: false
codeguard: false   # comentario
---
# Contexto
"""


@pytest.fixture
def project(tmp_path):
    """Proyecto mínimo con perfil, config y archivo de HU."""
    profiles = tmp_path / ".claude" / "skills" / "implement-us" / "customizations"
    profiles.mkdir(parents=True)
    (profiles / "generic-python.json").write_text(json.dumps({
        "dependencies": {"required": [
            "pytest>=7.0.0", "pytest-cov>=4.0.0", "pytest-qt>=4.2.0  # UI", "pytest-bdd>=6.0.0", "PyQt6>=6.4.0"]}
    }))
    (tmp_path / ".claude" / "config.json").write_text(json.dumps({"profile": "generic-python"}))
    plans = tmp_path / "docs" / "plans"
    plans.mkdir(parents=True)
    (plans / "US-042-us.md").write_text("# US")
    (plans / "US-042-context.md").write_text(CONTEXT)
    return tmp_path


class TestParseFrontmatter:
    def test_tipos_y_comentarios(self):
        data = vs.parse_frontmatter(CONTEXT)
        assert data["us_points"] == 3
        assert data["bdd"] is True
        assert data["phases"] == list(range(10))
        assert data["codeguard"] is False
        assert data["architecture_match"] == "unknown"

    def test_titulo_con_dos_puntos(self):
        assert vs.parse_frontmatter(CONTEXT)["us_title"] == "Alta: de producto"

    def test_sin_encabezado(self):
        with pytest.raises(ValueError):
            vs.parse_frontmatter("# solo texto")

    def test_encabezado_sin_cerrar(self):
        with pytest.raises(ValueError):
            vs.parse_frontmatter('---\nus_id: "US-1"\n')


class TestContextCheck:
    def test_contexto_valido(self, project):
        assert vs.run_context_check(project, "US-042") == 0

    def test_archivo_inexistente(self, project):
        assert vs.run_context_check(project, "US-999") == 1

    def test_falta_clave(self, project):
        path = project / "docs" / "plans" / "US-042-context.md"
        path.write_text(CONTEXT.replace('hu_source: "Jira PROJ-123"\n', ""))
        assert vs.run_context_check(project, "US-042") == 1

    def test_bdd_false_con_fases_de_bdd(self, project):
        data = vs.parse_frontmatter(CONTEXT)
        data["bdd"] = False
        problems = vs.validate_context_data(data, "US-042", project)
        assert any("bdd es false" in p for p in problems)

    def test_bdd_true_sin_fases_de_bdd(self, project):
        data = vs.parse_frontmatter(CONTEXT)
        data["phases"] = [0, 2, 3, 4, 5, 7, 8, 9]
        problems = vs.validate_context_data(data, "US-042", project)
        assert any("bdd es true" in p for p in problems)

    def test_perfil_inexistente(self, project):
        data = vs.parse_frontmatter(CONTEXT)
        data["profile"] = "no-existe"
        problems = vs.validate_context_data(data, "US-042", project)
        assert any("no existe en customizations" in p for p in problems)

    def test_us_id_distinto(self, project):
        problems = vs.validate_context_data(vs.parse_frontmatter(CONTEXT), "US-001", project)
        assert any("no coincide" in p for p in problems)

    def test_puntos_booleano_no_es_entero(self, project):
        data = vs.parse_frontmatter(CONTEXT)
        data["us_points"] = True
        assert any("entero" in p for p in vs.validate_context_data(data, "US-042", project))


class TestToolsCheck:
    def test_plugins_del_perfil_excluyen_nucleo_y_bdd(self, project):
        profile = project / ".claude/skills/implement-us/customizations/generic-python.json"
        assert vs._profile_test_plugins(profile) == ["pytest-qt"]

    def test_falta_herramienta_devuelve_error(self, project, monkeypatch):
        monkeypatch.setattr(vs.importlib.util, "find_spec", lambda name: None)
        assert vs.run_tools_check(project) == 1

    def test_todo_instalado(self, project, monkeypatch):
        monkeypatch.setattr(vs.importlib.util, "find_spec", lambda name: object())
        monkeypatch.setattr(vs, "_dist_installed", lambda name: True)
        assert vs.run_tools_check(project, include_bdd=True) == 0

    def test_plugin_del_perfil_faltante(self, project, monkeypatch):
        monkeypatch.setattr(vs.importlib.util, "find_spec", lambda name: object())
        monkeypatch.setattr(vs, "_dist_installed", lambda name: False)
        assert vs.run_tools_check(project) == 1

    def test_bdd_solo_si_se_pide(self, project, monkeypatch):
        monkeypatch.setattr(vs, "_dist_installed", lambda name: True)
        monkeypatch.setattr(vs.importlib.util, "find_spec",
                            lambda name: None if name == "pytest_bdd" else object())
        assert vs.run_tools_check(project, include_bdd=False) == 0
        assert vs.run_tools_check(project, include_bdd=True) == 1

    def test_codeguard_configurado_pero_no_instalado(self, project, monkeypatch):
        monkeypatch.setattr(vs.importlib.util, "find_spec", lambda name: object())
        monkeypatch.setattr(vs, "_dist_installed", lambda name: True)
        monkeypatch.setattr(vs.shutil, "which", lambda name: None)
        (project / "pyproject.toml").write_text("[tool.codeguard]\nmin_pylint_score = 8.0\n")
        assert vs.run_tools_check(project) == 1

    def test_deteccion_de_codeguard_se_informa(self, project, monkeypatch, capsys):
        monkeypatch.setattr(vs.importlib.util, "find_spec", lambda name: object())
        monkeypatch.setattr(vs, "_dist_installed", lambda name: True)
        monkeypatch.setattr(vs.shutil, "which", lambda name: "/usr/bin/" + name)
        vs.run_tools_check(project)
        assert "CODEGUARD: detectado" in capsys.readouterr().out


GOOD_FEATURE = """Feature: Alta de producto (US-042)
  Como operador
  Quiero dar de alta productos
  Para tenerlos disponibles

  Background:
    Given que la aplicación está iniciada

  Scenario: AC1 — Alta exitosa
    When el usuario completa el formulario
    And confirma
    Then el producto aparece en el listado

  Scenario: AC2 — Alta con nombre vacío
    Given que el nombre está vacío
    When el usuario confirma
    Then se muestra un error
"""


class TestValidateFeatureText:
    def test_valido(self):
        problems, n_sc, n_ac = vs.validate_feature_text(GOOD_FEATURE, criteria=2)
        assert problems == []
        assert (n_sc, n_ac) == (2, 2)

    def test_language_y_keywords_en_espanol(self):
        text = "# language: es\nFeature: X\n  Scenario: AC1 — a\n    Dado que algo\n    Cuando algo\n    Entonces algo\n"
        problems, _, _ = vs.validate_feature_text(text)
        joined = "\n".join(problems)
        assert "# language" in joined
        assert "Dado" in joined and "Cuando" in joined and "Entonces" in joined

    def test_tags_prohibidos(self):
        text = "@US-42\n" + GOOD_FEATURE
        problems, _, _ = vs.validate_feature_text(text, criteria=2)
        assert any("tags" in p for p in problems)

    def test_nombre_sin_ac(self):
        text = GOOD_FEATURE.replace("AC1 — Alta exitosa", "Alta exitosa")
        problems, _, _ = vs.validate_feature_text(text)
        assert any("ACn" in p for p in problems)

    def test_paso_faltante_sin_given_propio_ok_con_background(self):
        text = GOOD_FEATURE.replace("    Then el producto aparece en el listado\n", "")
        problems, _, _ = vs.validate_feature_text(text, criteria=2)
        assert any("falta Then" in p for p in problems)

    def test_sin_given_y_sin_background(self):
        text = "Feature: X\n  Scenario: AC1 — a\n    When algo\n    Then algo\n"
        problems, _, _ = vs.validate_feature_text(text)
        assert any("falta Given" in p for p in problems)

    def test_and_hereda_el_tipo_anterior(self):
        text = "Feature: X\n  Scenario: AC1 — a\n    Given a\n    And b\n    When c\n    Then d\n    And e\n"
        problems, _, _ = vs.validate_feature_text(text, criteria=1)
        assert problems == []

    def test_criterio_sin_escenario(self):
        problems, _, _ = vs.validate_feature_text(GOOD_FEATURE, criteria=3)
        assert any("AC3" in p for p in problems)

    def test_hueco_sin_criteria(self):
        text = GOOD_FEATURE.replace("AC1 —", "AC3 —")
        problems, _, _ = vs.validate_feature_text(text)
        assert any("AC1" in p for p in problems)

    def test_criterio_inexistente(self):
        problems, _, _ = vs.validate_feature_text(GOOD_FEATURE, criteria=1)
        assert any("inexistentes" in p and "AC2" in p for p in problems)

    def test_sin_feature_ni_escenarios(self):
        problems, _, _ = vs.validate_feature_text("")
        assert len(problems) == 2


class TestRunFeatureCheck:
    def _write(self, project, name, text=GOOD_FEATURE):
        features = project / "tests" / "features"
        features.mkdir(parents=True, exist_ok=True)
        (features / name).write_text(text, encoding="utf-8")

    def test_valido(self, project, capsys):
        self._write(project, "US-042-alta-de-producto.feature")
        assert vs.run_feature_check(project, "US-042", 2) == 0
        assert "2 escenario(s) para 2 criterio(s)" in capsys.readouterr().out

    def test_no_existe(self, project):
        assert vs.run_feature_check(project, "US-042") == 1

    def test_hay_mas_de_uno(self, project):
        self._write(project, "US-042-a.feature")
        self._write(project, "US-042-b.feature")
        assert vs.run_feature_check(project, "US-042") == 1

    def test_invalido(self, project):
        self._write(project, "US-042-a.feature", "Feature: X\n")
        assert vs.run_feature_check(project, "US-042") == 1


GOOD_PLAN = """# Plan de Implementación: US-042 - Alta de producto

<!-- Template {US_ID} comentario ignorado -->

## Trazabilidad

| Criterio | Descripción | Tareas |
|---|---|---|
| AC1 | Alta exitosa | T1, T2 |
| AC2 | Nombre vacío | T2 |

## Tareas

- [ ] T1 — ProductoModelo (modelo)
  - `app/modelo.py`: dataclass inmutable
  - Contrato:
    - `ProductoModelo.crear(nombre: str) -> ProductoModelo` — lanza `ValidacionError` si el nombre está vacío
  - Cubre: AC1
- [x] T2 — ProductoControlador (controlador)
  - `app/controlador.py`: mediador
  - Contrato:
    - `ProductoControlador.alta(nombre: str) -> None`
    - `ProductoControlador.listar() -> list[str]`
  - Cubre: AC1, AC2
"""


class TestValidatePlanText:
    def test_valido(self):
        problems, n_tasks, n_ac = vs.validate_plan_text(GOOD_PLAN, criteria=2)
        assert problems == []
        assert (n_tasks, n_ac) == (2, 2)

    def test_placeholders(self):
        problems, _, _ = vs.validate_plan_text(GOOD_PLAN.replace("ProductoModelo", "{COMPONENT_1_NAME}"), 2)
        assert any("{COMPONENT_1_NAME}" in p for p in problems)

    @pytest.mark.parametrize("ruta", ["/reservas/{id}", "/reservas/{reserva_id}/cancelar",
                                      "/api/v1/{recurso}/{id:int}", "/archivos/{ruta:path}"])
    def test_parametro_de_ruta_web_no_es_placeholder(self, ruta):
        text = GOOD_PLAN.replace("    - `ProductoControlador.listar() -> list[str]`",
                                 f"    - `GET {ruta}` — 200, o 404 si no existe\n    - `{ruta}`")
        assert vs.validate_plan_text(text, 2)[0] == []

    @pytest.mark.parametrize("resto", ["`{ruta/archivo.py}`", "`src/{bc}/api.py`", "`GET /reservas/{US_ID}`",
                                       "{responsabilidad principal}", "`/{Nombre del recurso}`", "`{a}/{b}`"])
    def test_placeholder_parecido_a_una_ruta_se_detecta(self, resto):
        problems, _, _ = vs.validate_plan_text(GOOD_PLAN + f"\n{resto}\n", 2)
        assert any("placeholders" in p for p in problems)

    def test_comentarios_html_ignorados(self):
        problems, _, _ = vs.validate_plan_text(GOOD_PLAN, 2)
        assert not any("US_ID" in p for p in problems)

    def test_sin_tareas(self):
        problems, n, _ = vs.validate_plan_text("# Plan\n", 1)
        assert n == 0 and any("ninguna tarea" in p for p in problems)

    def test_numeracion_no_consecutiva(self):
        problems, _, _ = vs.validate_plan_text(GOOD_PLAN.replace("T2 —", "T3 —"), 2)
        assert any("consecutiva" in p for p in problems)

    def test_checkbox_sin_formato(self):
        problems, _, _ = vs.validate_plan_text(GOOD_PLAN + "- [ ] Otra cosa\n", 2)
        assert any("formato" in p for p in problems)

    def test_tarea_sin_cubre(self):
        text = GOOD_PLAN.replace("  - Cubre: AC1\n- [x]", "- [x]")
        problems, _, _ = vs.validate_plan_text(text, 2)
        assert any("T1" in p and "Cubre" in p for p in problems)

    def test_criterio_sin_tarea(self):
        problems, _, _ = vs.validate_plan_text(GOOD_PLAN, criteria=3)
        assert any("AC3" in p for p in problems)

    def test_criterio_inexistente(self):
        problems, _, _ = vs.validate_plan_text(GOOD_PLAN, criteria=1)
        assert any("inexistentes" in p and "AC2" in p for p in problems)

    def test_sin_criteria_no_exige_cobertura(self):
        problems, _, _ = vs.validate_plan_text(GOOD_PLAN)
        assert problems == []


class TestRunPlanCheck:
    def test_valido(self, project, capsys):
        (project / "docs" / "plans" / "US-042-plan.md").write_text(GOOD_PLAN, encoding="utf-8")
        assert vs.run_plan_check(project, "US-042", 2) == 0
        assert "2 tarea(s) para 2 criterio(s)" in capsys.readouterr().out

    def test_no_existe(self, project):
        assert vs.run_plan_check(project, "US-042") == 1

    def test_invalido(self, project):
        (project / "docs" / "plans" / "US-042-plan.md").write_text("# Plan\n", encoding="utf-8")
        assert vs.run_plan_check(project, "US-042") == 1


class TestPlanComplete:
    def _project_with_files(self, project, files=("app/modelo.py", "app/controlador.py")):
        for rel in files:
            path = project / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# ok")
        return project

    def test_tarea_sin_completar(self, project):
        self._project_with_files(project)
        problems = vs.validate_plan_complete(GOOD_PLAN, project)
        assert problems == ["T1: tarea sin completar"]

    def test_todo_completo(self, project):
        self._project_with_files(project)
        problems = vs.validate_plan_complete(GOOD_PLAN.replace("- [ ] T1", "- [x] T1"), project)
        assert problems == []

    def test_archivo_inexistente(self, project):
        self._project_with_files(project, files=("app/modelo.py",))
        problems = vs.validate_plan_complete(GOOD_PLAN.replace("- [ ] T1", "- [x] T1"), project)
        assert problems == ["T2: no existe el archivo app/controlador.py"]

    def test_subitems_sin_ruta_se_ignoran(self, project):
        text = "- [x] T1 — Integración\n  - registrar en el contenedor\n  - Cubre: AC1\n"
        assert vs.validate_plan_complete(text, project) == []

    def test_comentarios_html_ignorados(self, project):
        text = "<!-- - [ ] T9 — x -->\n- [x] T1 — Integración\n  - Cubre: AC1\n"
        assert vs.validate_plan_complete(text, project) == []

    def test_run_complete_ok(self, project, capsys):
        self._project_with_files(project)
        plan = GOOD_PLAN.replace("- [ ] T1", "- [x] T1")
        (project / "docs" / "plans" / "US-042-plan.md").write_text(plan, encoding="utf-8")
        assert vs.run_plan_check(project, "US-042", 2, complete=True) == 0
        assert "todas implementadas" in capsys.readouterr().out

    def test_run_complete_falla(self, project):
        self._project_with_files(project)
        (project / "docs" / "plans" / "US-042-plan.md").write_text(GOOD_PLAN, encoding="utf-8")
        assert vs.run_plan_check(project, "US-042", 2, complete=True) == 1
        assert vs.run_plan_check(project, "US-042", 2) == 0


class TestPlanContrato:
    def test_sin_contrato(self):
        text = GOOD_PLAN.replace("  - Contrato:\n    - `ProductoControlador.alta(nombre: str) -> None`\n"
                                 "    - `ProductoControlador.listar() -> list[str]`\n", "")
        problems, _, _ = vs.validate_plan_text(text, 2)
        assert any("T2" in p and "falta 'Contrato:'" in p for p in problems)

    def test_contrato_vacio(self):
        text = GOOD_PLAN.replace("    - `ProductoModelo.crear(nombre: str) -> ProductoModelo` — lanza `ValidacionError` si el nombre está vacío\n", "")
        problems, _, _ = vs.validate_plan_text(text, 2)
        assert any("T1" in p and "vacío" in p for p in problems)

    def test_ninguno_con_motivo(self):
        text = GOOD_PLAN.replace("  - Contrato:\n    - `ProductoControlador.alta(nombre: str) -> None`\n"
                                 "    - `ProductoControlador.listar() -> list[str]`\n",
                                 "  - Contrato: ninguno — solo cableado\n")
        problems, _, _ = vs.validate_plan_text(text, 2)
        assert problems == []

    def test_ninguno_sin_motivo(self):
        text = GOOD_PLAN.replace("  - Contrato:\n    - `ProductoControlador.alta(nombre: str) -> None`\n"
                                 "    - `ProductoControlador.listar() -> list[str]`\n",
                                 "  - Contrato: ninguno\n")
        problems, _, _ = vs.validate_plan_text(text, 2)
        assert any("T2" in p and "ninguno" in p for p in problems)

    def test_contrato_en_linea_sin_ninguno(self):
        text = GOOD_PLAN.replace("  - Contrato:\n    - `ProductoControlador.alta(nombre: str) -> None`\n"
                                 "    - `ProductoControlador.listar() -> list[str]`\n",
                                 "  - Contrato: alta y listar\n")
        problems, _, _ = vs.validate_plan_text(text, 2)
        assert any("T2" in p and "subitems" in p for p in problems)

    def test_complete_ignora_firmas_del_contrato(self, project):
        for rel in ("app/modelo.py", "app/controlador.py"):
            (project / rel).parent.mkdir(parents=True, exist_ok=True)
            (project / rel).write_text("# ok")
        plan = GOOD_PLAN.replace("- [ ] T1", "- [x] T1")
        assert vs.validate_plan_complete(plan, project) == []


class TestEdges:
    PLAN = """## Tareas

- [x] T1 — Modelo (modelo)
  - `app/modelo.py`: dataclass
  - Contrato: ninguno — sin API
  - Cubre: AC1
- [x] T2 — Servicio (service)
  - `app/servicio.py`: lógica
  - Contrato:
    - `Servicio.alta() -> None`
  - Cubre: AC1
- [x] T3 — Controlador (controlador)
  - `app/controlador.py`: mediador
  - Contrato: ninguno — sin API
  - Cubre: AC1
"""

    def _build(self, project):
        app = project / "app"
        app.mkdir()
        (app / "__init__.py").write_text("")
        (app / "modelo.py").write_text("import json\nimport time\n")
        (app / "servicio.py").write_text("from app.modelo import Modelo\nimport requests\n")
        (app / "controlador.py").write_text("from . import servicio\nfrom app.servicio import Servicio\nimport os\n")
        (project / "docs" / "plans" / "US-042-plan.md").write_text(self.PLAN, encoding="utf-8")

    def test_plan_python_files_ignora_contrato(self):
        assert vs.plan_python_files(self.PLAN) == ["app/modelo.py", "app/servicio.py", "app/controlador.py"]

    def test_aristas_y_bordes(self, project):
        self._build(project)
        files = vs.plan_python_files(self.PLAN)
        edges, borders, missing = vs.collect_edges(project, files)
        assert missing == []
        assert ("app/servicio.py", "app/modelo.py") in edges
        assert ("app/controlador.py", "app/servicio.py") in edges
        assert len(edges) == 2  # sin duplicados (import relativo + absoluto al mismo archivo)
        assert borders["app/modelo.py"] == ["time"]
        assert borders["app/servicio.py"] == ["requests"]
        assert borders["app/controlador.py"] == ["os"]

    def test_archivo_inexistente(self, project):
        self._build(project)
        (project / "app" / "modelo.py").unlink()
        _, _, missing = vs.collect_edges(project, vs.plan_python_files(self.PLAN))
        assert missing == ["app/modelo.py"]

    def test_layout_src(self, project):
        src = project / "src" / "bc"
        src.mkdir(parents=True)
        (src / "a.py").write_text("from bc.b import Cosa\n")
        (src / "b.py").write_text("")
        edges, _, _ = vs.collect_edges(project, ["src/bc/a.py", "src/bc/b.py"])
        assert edges == [("src/bc/a.py", "src/bc/b.py")]

    def test_seccion_integracion(self):
        text = "## T1 — A\nx\n## Integración\n| `a.py` → `b.py` | ok |\n## T2 — B\ny\n"
        assert "a.py" in vs.integration_section(text)
        assert "T2" not in vs.integration_section(text)
        assert vs.integration_section("## T1\n") == ""

    def test_aristas_faltantes(self):
        section = "| `app/servicio.py` → `app/modelo.py` | feliz |\n"
        edges = [("app/servicio.py", "app/modelo.py"), ("app/controlador.py", "app/servicio.py")]
        assert vs.missing_edges(edges, section) == [("app/controlador.py", "app/servicio.py")]

    def test_run_sin_check(self, project):
        self._build(project)
        assert vs.run_edges_check(project, "US-042") == 0

    def test_run_check_falla_sin_diseno(self, project):
        self._build(project)
        assert vs.run_edges_check(project, "US-042", check=True) == 1

    def test_run_check_ok_y_falla(self, project):
        self._build(project)
        design = project / "docs" / "plans" / "US-042-test-design.md"
        design.write_text("## Integración\n| `app/servicio.py` → `app/modelo.py` | x |\n", encoding="utf-8")
        assert vs.run_edges_check(project, "US-042", check=True) == 1
        design.write_text(
            "## Integración\n| `app/servicio.py` → `app/modelo.py` | x |\n"
            "| `app/controlador.py` → `app/servicio.py` | y |\n", encoding="utf-8")
        assert vs.run_edges_check(project, "US-042", check=True) == 0

    def test_run_sin_plan(self, project):
        assert vs.run_edges_check(project, "US-099") == 1


FEATURE_BDD = """Feature: Demo
  Scenario: AC1 — Alta exitosa
    Given un sistema
    When se da de alta "x"
    Then queda registrado

  Scenario: AC2 — Nombre vacío rechazado
    Given un sistema
    When se da de alta ""
    Then se rechaza
"""


def _junit(*cases):
    body = ""
    for name, status in cases:
        inner = {"ok": "", "fail": "<failure message='x'/>", "skip": "<skipped/>", "err": "<error message='x'/>"}[status]
        body += f'<testcase classname="tests.step_defs.t" name="{name}">{inner}</testcase>'
    return f'<?xml version="1.0"?><testsuites><testsuite name="pytest">{body}</testsuite></testsuites>'


class TestBddResults:
    def test_todo_ok(self):
        xml = _junit(("test_ac1__alta_exitosa", "ok"), ("test_ac2__nombre_vacío_rechazado", "ok"))
        problems, n, passed = vs.validate_bdd_results(FEATURE_BDD, xml, criteria=2)
        assert problems == [] and (n, passed) == (2, 2)

    def test_escenario_no_ejecutado(self):
        problems, _, _ = vs.validate_bdd_results(FEATURE_BDD, _junit(("test_ac1__alta_exitosa", "ok")), 2)
        assert any("AC2" in p and "registra 0" in p for p in problems)
        assert any("criterios sin escenario pasando" in p and "AC2" in p for p in problems)

    def test_fallido_y_saltado(self):
        xml = _junit(("test_ac1__alta_exitosa", "fail"), ("test_ac2__nombre_vacío_rechazado", "skip"))
        problems, _, passed = vs.validate_bdd_results(FEATURE_BDD, xml, 2)
        assert passed == 0
        assert any(p.startswith("escenario fallido") for p in problems)
        assert any(p.startswith("escenario saltado") for p in problems)

    def test_error_cuenta_como_fallo(self):
        xml = _junit(("test_ac1__alta_exitosa", "err"), ("test_ac2__x", "ok"))
        problems, _, _ = vs.validate_bdd_results(FEATURE_BDD, xml, 2)
        assert any(p.startswith("escenario fallido") for p in problems)

    def test_ignora_tests_que_no_son_ac(self):
        xml = _junit(("test_ac1__a", "ok"), ("test_ac2__b", "ok"), ("test_otro", "fail"))
        problems, _, _ = vs.validate_bdd_results(FEATURE_BDD, xml, 2)
        assert problems == []

    def test_dos_escenarios_mismo_criterio(self):
        feature = FEATURE_BDD + "\n  Scenario: AC2 — Otro caso\n    Given a\n    When b\n    Then c\n"
        xml = _junit(("test_ac1__a", "ok"), ("test_ac2__b", "ok"))
        problems, _, _ = vs.validate_bdd_results(feature, xml, 2)
        assert any("AC2" in p and "declara 2" in p for p in problems)

    def test_xml_invalido(self):
        problems, _, _ = vs.validate_bdd_results(FEATURE_BDD, "no es xml", 2)
        assert any("XML" in p for p in problems)

    def test_run_ok_y_errores(self, project, capsys):
        features = project / "tests" / "features"
        features.mkdir(parents=True)
        (features / "US-042-demo.feature").write_text(FEATURE_BDD, encoding="utf-8")
        assert vs.run_bdd_check(project, "US-042", 2) == 1  # sin JUnit
        reports = project / "reports"
        reports.mkdir()
        (reports / "bdd-results.xml").write_text(
            _junit(("test_ac1__a", "ok"), ("test_ac2__b", "ok")), encoding="utf-8")
        assert vs.run_bdd_check(project, "US-042", 2) == 0
        assert "2 de 2" in capsys.readouterr().out

    def test_run_sin_feature(self, project):
        assert vs.run_bdd_check(project, "US-099", 1) == 1


class TestCli:
    """Humo de la línea de comandos: los tests anteriores no pasan por main()."""

    def _run(self, project, *args):
        import subprocess
        import sys
        return subprocess.run([sys.executable, str(SCRIPT), "--target", str(project), "--no-color", *args],
                              capture_output=True, text=True)

    def test_parser_sin_conflictos(self, project):
        assert self._run(project, "--help").returncode == 0

    def test_bdd_results_cli(self, project):
        features = project / "tests" / "features"
        features.mkdir(parents=True)
        (features / "US-042-demo.feature").write_text(FEATURE_BDD, encoding="utf-8")
        (project / "reports").mkdir()
        (project / "reports" / "bdd-results.xml").write_text(
            _junit(("test_ac1__a", "ok"), ("test_ac2__b", "ok")), encoding="utf-8")
        result = self._run(project, "--bdd-results", "US-042", "--criteria", "2")
        assert result.returncode == 0, result.stdout + result.stderr

    def test_edges_cli(self, project):
        result = self._run(project, "--edges", "US-099")
        assert result.returncode == 1

    def test_plan_complete_cli(self, project):
        (project / "docs" / "plans" / "US-042-plan.md").write_text(GOOD_PLAN, encoding="utf-8")
        assert self._run(project, "--plan", "US-042", "--criteria", "2").returncode == 0
        assert self._run(project, "--plan", "US-042", "--criteria", "2", "--complete").returncode == 1


class TestManual:
    def test_feature_criterio_manual_no_exige_escenario(self):
        text = FEATURE_BDD  # cubre AC1 y AC2
        problems, _, _ = vs.validate_feature_text(text, criteria=3)
        assert any("AC3" in p for p in problems)
        problems, _, _ = vs.validate_feature_text(text, criteria=3, manual=[3])
        assert problems == []

    def test_bdd_criterio_manual_no_exige_escenario_pasando(self):
        xml = _junit(("test_ac1__a", "ok"), ("test_ac2__b", "ok"))
        problems, _, _ = vs.validate_bdd_results(FEATURE_BDD, xml, criteria=3)
        assert any("AC3" in p for p in problems)
        problems, _, _ = vs.validate_bdd_results(FEATURE_BDD, xml, criteria=3, manual=[3])
        assert problems == []

    def test_cli_manual(self, project):
        features = project / "tests" / "features"
        features.mkdir(parents=True)
        (features / "US-042-demo.feature").write_text(FEATURE_BDD, encoding="utf-8")
        import subprocess
        import sys
        base = [sys.executable, str(SCRIPT), "--target", str(project), "--no-color", "--feature", "US-042", "--criteria", "3"]
        assert subprocess.run(base, capture_output=True, text=True).returncode == 1
        assert subprocess.run(base + ["--manual", "3"], capture_output=True, text=True).returncode == 0


# --- Puerta de calidad (Fase 7) ---------------------------------------------

PYPROJECT_METRICS = """[tool.pylint.main]
fail-under = 8.0

[tool.coverage.report]
fail_under = 90

[tool.claude-dev-kit.quality-gates]
cc_max = 10
mi_min = 20
"""

PYPROJECT_CODEGUARD = """[tool.codeguard]
min_pylint_score = 8.0
max_cyclomatic_complexity = 10

[tool.coverage.report]
fail_under = 90
"""

CONTEXT_CODEGUARD = CONTEXT.replace("codeguard: false", "codeguard: true")


def _cov(**files):
    return {"files": {
        name: {"summary": {"covered_lines": c, "num_statements": n, "covered_branches": cb, "num_branches": nb}}
        for name, (c, n, cb, nb) in files.items()}}


class TestQualityParsers:
    def test_load_toml_minimo_y_tomllib_coinciden(self):
        parsed = vs.load_toml(PYPROJECT_METRICS)
        assert parsed["tool"]["pylint"]["main"]["fail-under"] == 8.0
        assert parsed["tool"]["claude-dev-kit"]["quality-gates"]["cc_max"] == 10

    def test_lector_minimo_sin_tomllib(self, monkeypatch):
        monkeypatch.setattr(vs, "tomllib", None)
        parsed = vs.load_toml(PYPROJECT_METRICS + 'name = "x" # comentario\n')
        assert parsed["tool"]["coverage"]["report"]["fail_under"] == 90
        assert parsed["tool"]["pylint"]["main"]["fail-under"] == 8.0
        assert parsed["tool"]["claude-dev-kit"]["quality-gates"]["name"] == "x"

    def test_umbrales_metricas_completos(self):
        thresholds, problems = vs.read_quality_thresholds(vs.load_toml(PYPROJECT_METRICS), False)
        assert problems == []
        assert thresholds == {"pylint_min": 8.0, "cc_max": 10, "mi_min": 20, "coverage_min": 90}

    def test_umbrales_faltantes(self):
        _, problems = vs.read_quality_thresholds({}, False)
        assert len(problems) == 3

    def test_umbrales_codeguard_no_exigen_cc_ni_pylint_propios(self):
        thresholds, problems = vs.read_quality_thresholds(vs.load_toml(PYPROJECT_CODEGUARD), True)
        assert problems == []
        assert thresholds["pylint_min"] == 8.0 and thresholds["cc_max"] == 10 and thresholds["mi_min"] is None

    def test_mi_es_opcional(self):
        text = PYPROJECT_METRICS.replace("mi_min = 20\n", "")
        thresholds, problems = vs.read_quality_thresholds(vs.load_toml(text), False)
        assert problems == [] and thresholds["mi_min"] is None

    def test_nota_pylint(self):
        assert vs.parse_pylint_score("Your code has been rated at 9.37/10 (previous run: 8.00/10)") == 9.37
        assert vs.parse_pylint_score("sin nota") is None

    def test_radon_cc(self):
        data = {"a.py": [{"name": "f", "complexity": 3}, {"name": "g", "complexity": 12}], "b.py": []}
        maximum, average, detail = vs.parse_radon_cc(data)
        assert (maximum, average) == (12, 7.5)
        assert detail[0] == "a.py:g CC=12"

    def test_radon_cc_vacio(self):
        assert vs.parse_radon_cc({}) == (0, 0.0, [])

    def test_radon_mi(self):
        assert vs.parse_radon_mi({"a.py": {"mi": 80.0, "rank": "A"}, "b.py": {"mi": 60.0, "rank": "A"}}) == 70.0
        assert vs.parse_radon_mi({}) is None

    def test_cobertura_combina_lineas_y_ramas(self):
        cov = _cov(**{"app/a.py": (8, 10, 2, 4), "app/b.py": (10, 10, 0, 0), "otro.py": (0, 50, 0, 0)})
        percent, absent = vs.coverage_for_files(cov, ["app/a.py", "app/b.py"])
        assert percent == round(100 * 20 / 24, 2) and absent == []

    def test_cobertura_archivo_sin_datos(self):
        percent, absent = vs.coverage_for_files(_cov(**{"app/a.py": (1, 1, 0, 0)}), ["app/a.py", "app/x.py"])
        assert percent == 100.0 and absent == ["app/x.py"]

    def test_cobertura_ninguno_con_datos(self):
        assert vs.coverage_for_files({"files": {}}, ["app/x.py"]) == (None, ["app/x.py"])


def _cg(check, severity, message, file="a.py", line=None):
    return {"check": check, "severity": severity, "message": message, "file": file, "line": line}


class TestCodeguardEvaluation:
    # Forma real de la salida de `codeguard --format json` (probada con la herramienta instalada)
    DATA = {
        "summary": {"errors": 2, "warnings": 3, "infos": 3, "checks_skipped": []},
        "results": [
            _cg("Security", "info", "Security [B105]: Possible hardcoded password: 'x'", line=2),
            _cg("Security", "warning", "Security [B307]: Use of possibly insecure function", line=8),
            _cg("PEP8", "warning", "PEP8: E501 line too long", line=9),
            _cg("Pylint", "warning", "⚠ Pylint score: 4.67/10 (< 8.0). Run 'pylint a.py' for details."),
            _cg("Complexity", "warning", "Complexity: f has cyclomatic complexity 11 (grade C).", line=3),
            _cg("Maintainability", "info", "✓ Maintainability index: 60.6 (grade A)"),
            _cg("DeadCode", "error", "vulture not installed. Run: pip install vulture"),
            _cg("Spelling", "error", "codespell not installed. Run: pip install codespell"),
            _cg("Docstrings", "warning", "Docstring coverage 0.0% (0/2) below threshold"),
        ],
    }

    def test_clasificacion(self):
        blocking, warnings, summary, metrics = vs.evaluate_codeguard(self.DATA)
        names = [b.split()[0] for b in blocking]
        assert names == ["Security", "Security", "Pylint", "Complexity"]
        assert any("DeadCode" in w for w in warnings) and any("PEP8" in w for w in warnings)
        assert not any("Docstrings" in b for b in blocking)
        assert summary == {"errors": 2, "warnings": 3, "info": 3}
        assert metrics == {"pylint": 4.67, "mi_promedio": 60.6}

    def test_archivo_limpio_no_bloquea(self):
        data = {"summary": {}, "results": [
            _cg("Security", "info", "✓ No security issues detected"),
            _cg("Pylint", "info", "✓ Pylint score: 10.00/10 (>= 8.0)"),
            _cg("Complexity", "info", "✓ All functions below complexity threshold (≤10)"),
            _cg("DeadCode", "error", "vulture not installed. Run: pip install vulture"),
        ]}
        blocking, warnings, _, metrics = vs.evaluate_codeguard(data)
        assert blocking == [] and len(warnings) == 1 and metrics == {"pylint": 10.0}

    def test_herramienta_faltante_de_un_check_de_la_puerta_bloquea(self):
        data = {"summary": {}, "results": [_cg("Pylint", "error", "pylint not installed")]}
        assert len(vs.evaluate_codeguard(data)[0]) == 1

    def test_check_omitido(self):
        blocking, warnings, _, _ = vs.evaluate_codeguard({"summary": {"checks_skipped": ["Pylint", "Types"]}})
        assert len(blocking) == 1 and len(warnings) == 1

    def test_varios_archivos_toma_la_peor_nota_y_promedia_mi(self):
        data = {"results": [
            _cg("Pylint", "info", "✓ Pylint score: 10.00/10 (>= 8.0)", file="a.py"),
            _cg("Pylint", "info", "✓ Pylint score: 9.00/10 (>= 8.0)", file="b.py"),
            _cg("Maintainability", "info", "✓ Maintainability index: 80.0 (grade A)", file="a.py"),
            _cg("Maintainability", "info", "✓ Maintainability index: 60.0 (grade A)", file="b.py"),
        ]}
        assert vs.evaluate_codeguard(data)[3] == {"pylint": 9.0, "mi_promedio": 70.0}

    def test_sin_resultados(self):
        assert vs.evaluate_codeguard({}) == ([], [], {"errors": 0, "warnings": 0, "info": 0}, {})

    def test_json_con_ruido(self):
        assert vs.parse_json_output('banner\n{"a": 1}\n') == {"a": 1}
        assert vs.parse_json_output("sin json") is None
        assert vs.parse_json_output("{roto") is None


class TestQualityDecision:
    def test_aprobado_sin_fallos(self):
        assert vs.decide_quality({"pylint": [], "cc": []}, {}) == ("APROBADO", [])

    def test_rechazado(self):
        assert vs.decide_quality({"cobertura": ["x"]}, {})[0] == "RECHAZADO"

    def test_excepcion_cubre_solo_su_metrica(self):
        state, used = vs.decide_quality({"cobertura": ["x"], "cc": ["y"]}, {"cobertura": "legado"})
        assert state == "RECHAZADO" and used == ["cobertura: legado"]

    def test_excepcion_aprueba(self):
        state, used = vs.decide_quality({"cobertura": ["x"]}, {"cobertura": "legado"})
        assert state == "APROBADO" and used == ["cobertura: legado"]

    def test_parse_exceptions(self):
        assert vs.parse_exceptions(["cobertura=falta infraestructura"]) == {"cobertura": "falta infraestructura"}
        for bad in ("cobertura", "cobertura=", "nada=motivo"):
            with pytest.raises(ValueError):
                vs.parse_exceptions([bad])


class TestRunQuality:
    @pytest.fixture
    def quality_project(self, project):
        (project / "docs" / "plans" / "US-042-plan.md").write_text(GOOD_PLAN, encoding="utf-8")
        (project / "app").mkdir()
        (project / "app" / "modelo.py").write_text("x = 1\n")
        (project / "app" / "controlador.py").write_text("y = 1\n")
        (project / "pyproject.toml").write_text(PYPROJECT_METRICS, encoding="utf-8")
        return project

    def _fake(self, monkeypatch, pylint="rated at 9.00/10", cc=None, mi=None, cov=None, codeguard=None, calls=None):
        cc = cc if cc is not None else {"app/modelo.py": [{"name": "f", "complexity": 3}]}
        mi = mi if mi is not None else {"app/modelo.py": {"mi": 80.0}}
        cov = cov if cov is not None else _cov(**{"app/modelo.py": (10, 10, 0, 0), "app/controlador.py": (10, 10, 0, 0)})

        def fake(cmd, cwd):
            if calls is not None:
                calls.append(cmd)
            joined = " ".join(cmd)
            if "pylint" in joined:
                return 0, pylint
            if "radon cc" in joined:
                return 0, json.dumps(cc)
            if "radon mi" in joined:
                return 0, json.dumps(mi)
            if "pytest" in joined:
                path = next(c for c in cmd if c.startswith("--cov-report=json:")).split(":", 1)[1]
                Path(path).write_text(json.dumps(cov))
                return 0, "passed"
            if cmd[0] == "codeguard":
                return 0, json.dumps(codeguard if codeguard is not None else {"summary": {}, "results": []})
            return 127, "?"
        monkeypatch.setattr(vs, "_run", fake)

    def _report(self, project):
        return json.loads((project / "quality" / "reports" / "US-042-quality.json").read_text(encoding="utf-8"))

    def test_aprobado_con_metricas(self, quality_project, monkeypatch):
        self._fake(monkeypatch)
        assert vs.run_quality_check(quality_project, "US-042") == 0
        report = self._report(quality_project)
        assert report["estado"] == "APROBADO" and report["herramienta"] == "metricas"
        assert report["metricas"]["pylint"] == 9.0 and report["metricas"]["coverage"] == 100.0
        assert report["umbrales"]["coverage_min"] == 90 and report["archivos"] == ["app/modelo.py", "app/controlador.py"]

    def test_rechazado_por_pylint(self, quality_project, monkeypatch):
        self._fake(monkeypatch, pylint="rated at 6.00/10")
        assert vs.run_quality_check(quality_project, "US-042") == 1
        assert self._report(quality_project)["estado"] == "RECHAZADO"

    def test_rechazado_por_cc(self, quality_project, monkeypatch):
        self._fake(monkeypatch, cc={"app/modelo.py": [{"name": "f", "complexity": 14}]})
        assert vs.run_quality_check(quality_project, "US-042") == 1
        assert "cc" in self._report(quality_project)["hallazgos"]

    def test_rechazado_por_cobertura(self, quality_project, monkeypatch):
        self._fake(monkeypatch, cov=_cov(**{"app/modelo.py": (5, 10, 0, 0), "app/controlador.py": (10, 10, 0, 0)}))
        assert vs.run_quality_check(quality_project, "US-042") == 1

    def test_archivo_del_plan_sin_datos_de_cobertura_falla(self, quality_project, monkeypatch):
        self._fake(monkeypatch, cov=_cov(**{"app/modelo.py": (10, 10, 0, 0)}))
        assert vs.run_quality_check(quality_project, "US-042") == 1
        assert "app/controlador.py" in str(self._report(quality_project)["hallazgos"]["cobertura"])

    def test_excepcion_aprueba_y_queda_registrada(self, quality_project, monkeypatch):
        self._fake(monkeypatch, cov=_cov(**{"app/modelo.py": (5, 10, 0, 0), "app/controlador.py": (10, 10, 0, 0)}))
        assert vs.run_quality_check(quality_project, "US-042", ["cobertura=módulo heredado"]) == 0
        report = self._report(quality_project)
        assert report["estado"] == "APROBADO" and "cobertura: módulo heredado" in report["observaciones"]

    def test_mi_solo_si_hay_umbral(self, quality_project, monkeypatch):
        calls = []
        self._fake(monkeypatch, calls=calls)
        (quality_project / "pyproject.toml").write_text(PYPROJECT_METRICS.replace("mi_min = 20\n", ""), encoding="utf-8")
        assert vs.run_quality_check(quality_project, "US-042") == 0
        assert not any(len(c) > 3 and c[2] == "radon" and c[3] == "mi" for c in calls)
        assert any(len(c) > 3 and c[2] == "radon" and c[3] == "cc" for c in calls)

    def test_codeguard_primero(self, quality_project, monkeypatch):
        (quality_project / "docs" / "plans" / "US-042-context.md").write_text(CONTEXT_CODEGUARD)
        (quality_project / "pyproject.toml").write_text(PYPROJECT_CODEGUARD, encoding="utf-8")
        monkeypatch.setattr(vs.shutil, "which", lambda name: "/usr/bin/codeguard")
        calls = []
        self._fake(monkeypatch, calls=calls)
        assert vs.run_quality_check(quality_project, "US-042") == 0
        assert calls[0][0] == "codeguard" and "app/modelo.py" in calls[0]
        assert not any("pylint" in " ".join(c) for c in calls)
        assert self._report(quality_project)["herramienta"] == "codeguard"

    def test_codeguard_error_bloquea(self, quality_project, monkeypatch):
        (quality_project / "docs" / "plans" / "US-042-context.md").write_text(CONTEXT_CODEGUARD)
        (quality_project / "pyproject.toml").write_text(PYPROJECT_CODEGUARD, encoding="utf-8")
        monkeypatch.setattr(vs.shutil, "which", lambda name: "/usr/bin/codeguard")
        self._fake(monkeypatch, codeguard=TestCodeguardEvaluation.DATA)
        assert vs.run_quality_check(quality_project, "US-042") == 1
        assert self._report(quality_project)["hallazgos"]["codeguard"]

    def test_codeguard_no_disponible_cae_a_metricas(self, quality_project, monkeypatch):
        (quality_project / "docs" / "plans" / "US-042-context.md").write_text(CONTEXT_CODEGUARD)
        monkeypatch.setattr(vs.shutil, "which", lambda name: None)
        self._fake(monkeypatch)
        assert vs.run_quality_check(quality_project, "US-042") == 0
        report = self._report(quality_project)
        assert report["herramienta"] == "metricas" and "no está disponible" in report["fallback"]

    def test_falta_umbral(self, quality_project, monkeypatch):
        (quality_project / "pyproject.toml").write_text("[tool.x]\na = 1\n", encoding="utf-8")
        self._fake(monkeypatch)
        assert vs.run_quality_check(quality_project, "US-042") == 1

    def test_archivo_del_plan_inexistente(self, quality_project, monkeypatch):
        (quality_project / "app" / "modelo.py").unlink()
        self._fake(monkeypatch)
        assert vs.run_quality_check(quality_project, "US-042") == 1

    def test_excepcion_invalida(self, quality_project):
        assert vs.run_quality_check(quality_project, "US-042", ["x"]) == 1

    def test_cli_help_y_sin_plan(self, quality_project):
        import subprocess
        import sys
        result = subprocess.run([sys.executable, str(SCRIPT), "--target", str(quality_project), "--no-color",
                                 "--quality", "US-999"], capture_output=True, text=True)
        assert result.returncode == 1


# --- Documentación (Fase 8) --------------------------------------------------

DOCUMENTED = '''"""Modulo."""


class Producto:
    """Producto."""

    def __init__(self):
        self.x = 1

    def alta(self):
        """Alta."""

    def _privado(self):
        pass


def crear():
    """Crea."""
    def interna():
        pass
    return interna
'''


class TestMissingDocstrings:
    def test_completo(self):
        assert vs.missing_docstrings(DOCUMENTED) == []

    def test_faltantes_publicos(self):
        source = "class A:\n    def m(self):\n        pass\n\ndef f():\n    pass\n\ndef _p():\n    pass\n"
        assert vs.missing_docstrings(source) == ["módulo (línea 1)", "A (línea 1)", "A.m (línea 2)", "f (línea 5)"]

    def test_archivo_vacio_no_exige_docstring(self):
        assert vs.missing_docstrings("") == []

    def test_async_y_clase_privada(self):
        source = '"""M."""\nasync def f():\n    pass\n\nclass _Oculta:\n    def m(self):\n        pass\n'
        assert vs.missing_docstrings(source) == ["f (línea 2)"]


class TestChangelogMentions:
    def test_presente(self):
        assert vs.changelog_mentions("- [US-042] Alta de producto", "US-042")

    def test_palabra_completa(self):
        assert not vs.changelog_mentions("- [US-0420] otra", "US-042")
        assert not vs.changelog_mentions("- [XUS-042] otra", "US-042")

    def test_ausente(self):
        assert not vs.changelog_mentions("# Registro", "US-042")


class TestRunDocsCheck:
    @pytest.fixture
    def docs_project(self, project):
        (project / "docs" / "plans" / "US-042-plan.md").write_text(GOOD_PLAN, encoding="utf-8")
        (project / "app").mkdir()
        (project / "app" / "modelo.py").write_text(DOCUMENTED, encoding="utf-8")
        (project / "app" / "controlador.py").write_text(DOCUMENTED, encoding="utf-8")
        (project / "CHANGELOG.md").write_text("## [Sin publicar]\n- [US-042] Alta\n", encoding="utf-8")
        return project

    def test_ok(self, docs_project):
        assert vs.run_docs_check(docs_project, "US-042") == 0

    def test_docstring_faltante(self, docs_project):
        (docs_project / "app" / "modelo.py").write_text("def f():\n    pass\n", encoding="utf-8")
        assert vs.run_docs_check(docs_project, "US-042") == 1

    def test_sin_changelog(self, docs_project):
        (docs_project / "CHANGELOG.md").unlink()
        assert vs.run_docs_check(docs_project, "US-042") == 1

    def test_changelog_sin_la_us(self, docs_project):
        (docs_project / "CHANGELOG.md").write_text("## [Sin publicar]\n", encoding="utf-8")
        assert vs.run_docs_check(docs_project, "US-042") == 1

    def test_archivo_inexistente(self, docs_project):
        (docs_project / "app" / "controlador.py").unlink()
        assert vs.run_docs_check(docs_project, "US-042") == 1

    def test_sin_plan(self, project):
        assert vs.run_docs_check(project, "US-042") == 1

    def test_cli(self, docs_project):
        import subprocess
        import sys
        result = subprocess.run([sys.executable, str(SCRIPT), "--target", str(docs_project), "--no-color",
                                 "--docs", "US-042"], capture_output=True, text=True)
        assert result.returncode == 0, result.stdout + result.stderr


# --- Reporte final (Fase 9) --------------------------------------------------

QUALITY_OK = {
    "herramienta": "metricas", "fallback": None, "estado": "APROBADO",
    "metricas": {"pylint": 9.5, "cc_max": 4, "mi_promedio": 80.0, "coverage": 97.5},
    "umbrales": {"pylint_min": 8.0, "cc_max": 10, "mi_min": None, "coverage_min": 90},
    "excepciones": [],
}

TRACKING = {"timeline": {"effective_seconds": 3900},
            "phases": [{"phase_number": 0, "phase_name": "Validación", "elapsed_seconds": 45},
                       {"phase_number": 3, "phase_name": "Implementación", "elapsed_seconds": 1800}]}


class TestReportRenderers:
    def test_plan_tasks(self):
        tasks = vs.plan_tasks(GOOD_PLAN)
        assert [t["n"] for t in tasks] == [1, 2]
        assert tasks[0] == {"n": 1, "name": "ProductoModelo (modelo)", "done": False, "files": ["app/modelo.py"],
                            "covers": ["AC1"]}
        assert tasks[1]["done"] and tasks[1]["covers"] == ["AC1", "AC2"]

    def test_plan_tasks_ignora_firmas_del_contrato(self):
        assert vs.plan_tasks(GOOD_PLAN)[1]["files"] == ["app/controlador.py"]

    def test_duraciones(self):
        assert [vs.format_duration(x) for x in (45, 720, 3900)] == ["45 s", "12 min", "1 h 05 min"]

    def test_componentes(self):
        text = vs.render_components(vs.plan_tasks(GOOD_PLAN))
        assert "⬜ **T1 — ProductoModelo (modelo)**: `app/modelo.py` (cubre AC1)" in text
        assert "✅ **T2" in text

    def test_criterios_con_resultado_del_junit(self):
        junit = _junit(("test_ac1__alta_exitosa", "ok"), ("test_ac2__nombre_vacio", "fail"))
        text = vs.render_criteria(FEATURE_BDD, junit, [])
        assert "| AC1 |" in text and "✅ pasa" in text and "❌ falla" in text

    def test_criterio_con_dos_escenarios_muestra_los_dos(self):
        junit = _junit(("test_ac1__alta_exitosa", "ok"), ("test_ac2__nombre_vacío_rechazado", "ok"),
                       ("test_ac2__nombre_de_un_carácter_aceptado", "fail"))
        feature = FEATURE_BDD + "\n  Scenario: AC2 — Nombre de un carácter, aceptado\n    Given un sistema\n"
        text = vs.render_criteria(feature, junit, [])
        assert "| AC2 | Nombre vacío rechazado | ✅ pasa |" in text
        assert "| AC2 | Nombre de un carácter, aceptado | ❌ falla |" in text

    def test_scenario_outline_cuenta_una_vez_con_su_peor_resultado(self):
        feature = "Feature: X\n  Scenario Outline: AC1 — Alta\n    Given <a>\n"
        junit = _junit(("test_ac1__alta[1]", "ok"), ("test_ac1__alta[2]", "skip"))
        assert vs.bdd_scenario_results(feature, junit) == [(1, "Alta", "saltado")]

    def test_test_con_nombre_propio_toma_el_resultado_del_criterio(self):
        junit = _junit(("test_ac1_a", "ok"), ("test_ac2_b", "ok"), ("test_ac2_c", "fail"))
        assert [r[2] for r in vs.bdd_scenario_results(FEATURE_BDD, junit)] == ["pasa", "falla"]

    def test_escenario_sin_test_queda_sin_resultado(self):
        junit = _junit(("test_ac1__alta_exitosa", "ok"))
        assert "| AC2 | Nombre vacío rechazado | sin resultado |" in vs.render_criteria(FEATURE_BDD, junit, [])
        assert [r[2] for r in vs.bdd_scenario_results(FEATURE_BDD, None)] == [None, None]

    def test_criterio_manual_sin_escenario(self):
        text = vs.render_criteria(FEATURE_BDD, _junit(("test_ac1__a", "ok"), ("test_ac2__b", "ok")), [3])
        assert "| AC3 | (verificación manual) | verificación manual" in text

    def test_nombre_de_test_igual_al_de_pytest_bdd(self):
        make = pytest.importorskip("pytest_bdd.scenario").make_python_name
        for title in ("AC2 — Nombre vacío, rechazado", "AC1 - Alta (rápida) 24 h", "AC10 — ¿Y si \"no\" está?"):
            assert vs.bdd_test_name(title) == "test_" + make(title)

    def test_criterio_manual(self):
        text = vs.render_criteria(FEATURE_BDD, _junit(("test_ac1__a", "ok")), [2])
        assert "verificación manual" in text.split("| AC2 |")[1]

    def test_sin_bdd(self):
        assert "no incluye escenarios BDD" in vs.render_criteria(None, None, [])

    def test_tests(self):
        text = vs.render_tests({"unit": 12, "integration": None, "bdd": 3})
        assert "| Unitarios | 12 |" in text and "| Integración | — |" in text

    def test_calidad(self):
        text = vs.render_quality(QUALITY_OK)
        assert "| Pylint | 9.5/10 | ≥ 8.0 |" in text
        assert "N/A (sin umbral)" in text and "97.5%" in text

    def test_calidad_con_codeguard_y_excepciones(self):
        quality = dict(QUALITY_OK, herramienta="codeguard", excepciones=["cobertura: legado"],
                       metricas={"codeguard": {"errors": 2, "warnings": 5, "info": 1}})
        text = vs.render_quality(quality)
        assert "CodeGuard: 2 error(es)" in text and "- cobertura: legado" in text and "N/A" in text

    def test_tiempos(self):
        total, table = vs.render_times(TRACKING)
        assert total == "1 h 05 min" and "| 3 | Implementación | 30 min |" in table

    def test_tiempos_sin_tracking(self):
        assert vs.render_times(None)[0] == "no disponible"

    def test_criterios_manuales_del_diseno(self):
        design = "## Integración\n| a |\n\n## Verificación manual\n- AC3: abrir el menú\n- AC5: botón\n\n## Otra\nAC9\n"
        assert vs.manual_criteria(design) == [3, 5]
        assert vs.manual_criteria("## Integración\n") == []


class TestRunReport:
    @pytest.fixture
    def report_project(self, project, monkeypatch):
        plans = project / "docs" / "plans"
        (plans / "US-042-plan.md").write_text(GOOD_PLAN, encoding="utf-8")
        (project / "quality" / "reports").mkdir(parents=True)
        (project / "quality" / "reports" / "US-042-quality.json").write_text(json.dumps(QUALITY_OK), encoding="utf-8")
        (project / "tests" / "features").mkdir(parents=True)
        (project / "tests" / "features" / "US-042-demo.feature").write_text(FEATURE_BDD, encoding="utf-8")
        (project / "reports").mkdir()
        (project / "reports" / "bdd-results.xml").write_text(
            _junit(("test_ac1__a", "ok"), ("test_ac2__b", "ok")), encoding="utf-8")
        (project / "tests" / "unit").mkdir()
        (project / ".claude" / "tracking").mkdir()
        (project / ".claude" / "tracking" / "US-042-tracking.json").write_text(json.dumps(TRACKING), encoding="utf-8")
        monkeypatch.setattr(vs, "_run", lambda cmd, cwd: (0, "tests/unit/test_a.py::T::t1\ntests/unit/test_a.py::T::t2\n2 tests"))
        return project

    def _report(self, project):
        return (project / "docs" / "reports" / "US-042-report.md").read_text(encoding="utf-8")

    def test_genera_hechos_y_deja_secciones_del_agente(self, report_project):
        assert vs.run_report(report_project, "US-042") == 0
        text = self._report(report_project)
        assert "# Reporte de Implementación: US-042 - Alta: de producto" in text
        assert "| Unitarios | 2 |" in text and "| Escenarios BDD | 2 |" in text and "| Integración | — |" in text
        assert "1 h 05 min" in text and "| Pylint | 9.5/10" in text
        assert text.count("<!-- AGENTE") == 4 and "{US_ID}" not in text

    def test_cuenta_escenarios_y_no_criterios(self, report_project):
        feature = report_project / "tests" / "features" / "US-042-demo.feature"
        feature.write_text(FEATURE_BDD + "\n  Scenario: AC2 — Otro caso\n    Given un sistema\n", encoding="utf-8")
        (report_project / "reports" / "bdd-results.xml").write_text(
            _junit(("test_ac1__alta_exitosa", "ok"), ("test_ac2__nombre_vacío_rechazado", "ok"),
                   ("test_ac2__otro_caso", "ok")), encoding="utf-8")
        assert vs.run_report(report_project, "US-042") == 0
        text = self._report(report_project)
        assert "| Escenarios BDD | 3 |" in text and "| AC2 | Otro caso | ✅ pasa |" in text

    def test_check_falla_con_secciones_pendientes_y_pasa_al_completarlas(self, report_project):
        vs.run_report(report_project, "US-042")
        assert vs.run_report_check(report_project, "US-042") == 1
        path = report_project / "docs" / "reports" / "US-042-report.md"
        filled = vs.re.sub(r"<!-- AGENTE.*?-->", "Texto.", path.read_text(encoding="utf-8"), flags=vs.re.DOTALL)
        path.write_text(filled, encoding="utf-8")
        assert vs.run_report_check(report_project, "US-042") == 0

    def test_check_detecta_variables_sin_reemplazar(self, report_project):
        vs.run_report(report_project, "US-042")
        path = report_project / "docs" / "reports" / "US-042-report.md"
        path.write_text(vs.re.sub(r"<!-- AGENTE.*?-->", "{PENDIENTE}", path.read_text(encoding="utf-8"),
                                  flags=vs.re.DOTALL), encoding="utf-8")
        assert vs.run_report_check(report_project, "US-042") == 1

    def test_no_pisa_un_reporte_existente(self, report_project):
        assert vs.run_report(report_project, "US-042") == 0
        assert vs.run_report(report_project, "US-042") == 1

    def test_exige_calidad_aprobada(self, report_project):
        (report_project / "quality" / "reports" / "US-042-quality.json").write_text(
            json.dumps(dict(QUALITY_OK, estado="RECHAZADO")), encoding="utf-8")
        assert vs.run_report(report_project, "US-042") == 1

    def test_exige_el_junit_si_hay_bdd(self, report_project):
        (report_project / "reports" / "bdd-results.xml").unlink()
        assert vs.run_report(report_project, "US-042") == 1

    def test_sin_tracking_no_falla(self, report_project):
        (report_project / ".claude" / "tracking" / "US-042-tracking.json").unlink()
        assert vs.run_report(report_project, "US-042") == 0
        assert "Tracking no disponible" in self._report(report_project)

    def test_sin_bdd(self, report_project):
        context = report_project / "docs" / "plans" / "US-042-context.md"
        context.write_text(context.read_text(encoding="utf-8").replace("bdd: true", "bdd: false")
                           .replace("phases: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]", "phases: [0, 2, 3, 4, 5, 7, 8, 9]"), encoding="utf-8")
        assert vs.run_report(report_project, "US-042") == 0
        assert "no incluye escenarios BDD" in self._report(report_project)

    def test_sin_plantilla(self, report_project, monkeypatch):
        monkeypatch.setattr(vs, "locate_report_template", lambda target: None)
        assert vs.run_report(report_project, "US-042") == 1

    def test_cli_sin_insumos(self, project):
        import subprocess
        import sys
        for extra in ([], ["--check"]):
            result = subprocess.run([sys.executable, str(SCRIPT), "--target", str(project), "--no-color",
                                     "--report", "US-999", *extra], capture_output=True, text=True)
            assert result.returncode == 1


# ─────────────────────────────────────────────────────────────────────────────
# Tests: --profile (validación de un perfil de customizations/)
# ─────────────────────────────────────────────────────────────────────────────

def _profile(**overrides):
    data = {
        "profile_metadata": {"name": "mi-proyecto-custom"},
        "variables": {"architecture_pattern": {"default": "hexagonal"}},
        "component_structure": {"feature": {"base_path": "src/{bc}/"}},
        "test_framework_config": {"runner": "pytest", "markers": {"unit": "aislados"}},
        "quality_gates": {"pylint": {"min_score": 8.0}, "coverage": {"min_percent": 90}},
        "design_guide": "guides/mi-proyecto-custom.md",
    }
    data.update(overrides)
    return data


@pytest.fixture
def profile_project(project):
    skill = project / ".claude" / "skills" / "implement-us"
    (skill / "guides").mkdir()
    (skill / "guides" / "mi-proyecto-custom.md").write_text("# Guía", encoding="utf-8")
    (project / "src").mkdir()
    (skill / "customizations" / "mi-proyecto-custom.json").write_text(json.dumps(_profile()), encoding="utf-8")
    (project / ".claude" / "config.json").write_text(json.dumps({"profile": "mi-proyecto-custom"}))
    return project


def _write_profile(project, data):
    path = project / ".claude" / "skills" / "implement-us" / "customizations" / "mi-proyecto-custom.json"
    path.write_text(json.dumps(data), encoding="utf-8")


class TestBaseDirOf:
    @pytest.mark.parametrize("template,expected", [
        ("src/{bc}/", "src"), ("app/api/{feature}/", "app/api"), ("app/", "app"),
        ("{bc}/x", ""), ("a/b/{x}/c", "a/b"),
    ])
    def test_directorio_fijo(self, template, expected):
        assert vs._base_dir_of(template) == expected


class TestProfileProblems:
    def test_perfil_valido(self, profile_project):
        assert vs.profile_problems(profile_project, "mi-proyecto-custom") == ([], [])
        assert vs.run_profile_check(profile_project, "mi-proyecto-custom") == 0

    def test_no_existe(self, profile_project):
        errors, _ = vs.profile_problems(profile_project, "otro")
        assert errors

    def test_json_invalido(self, profile_project):
        path = profile_project / vs.PROFILES_DIR / "mi-proyecto-custom.json"
        path.write_text("{no es json", encoding="utf-8")
        errors, _ = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert "JSON inválido" in errors[0]

    def test_nombre_distinto_del_archivo(self, profile_project):
        _write_profile(profile_project, _profile(profile_metadata={"name": "otro"}))
        errors, _ = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert any("profile_metadata.name" in e for e in errors)

    def test_sin_component_structure(self, profile_project):
        _write_profile(profile_project, _profile(component_structure={}))
        errors, _ = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert any("component_structure" in e for e in errors)

    def test_componente_sin_base_path(self, profile_project):
        _write_profile(profile_project, _profile(component_structure={"f": {}}))
        errors, _ = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert any("base_path" in e for e in errors)

    def test_ruta_inexistente_es_aviso(self, profile_project):
        _write_profile(profile_project, _profile(component_structure={"f": {"base_path": "lib/{x}/"}}))
        errors, warnings = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert errors == [] and any("lib/" in w for w in warnings)

    def test_sin_runner(self, profile_project):
        _write_profile(profile_project, _profile(test_framework_config={"markers": {"a": "b"}}))
        errors, _ = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert any("runner" in e for e in errors)

    def test_sin_marcadores_es_aviso(self, profile_project):
        _write_profile(profile_project, _profile(test_framework_config={"runner": "pytest"}))
        errors, warnings = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert errors == [] and any("markers" in w for w in warnings)

    def test_umbral_no_numerico(self, profile_project):
        _write_profile(profile_project, _profile(quality_gates={"pylint": {"min_score": "ocho"}}))
        errors, _ = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert any("quality_gates.pylint.min_score" in e for e in errors)

    def test_metrica_desconocida_es_aviso(self, profile_project):
        _write_profile(profile_project, _profile(quality_gates={"ruff": {"x": 1}}))
        errors, warnings = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert errors == [] and any("ruff" in w for w in warnings)

    def test_guia_inexistente(self, profile_project):
        (profile_project / ".claude" / "skills" / "implement-us" / "guides" / "mi-proyecto-custom.md").unlink()
        errors, _ = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert any("design_guide no existe" in e for e in errors)

    def test_sin_design_guide(self, profile_project):
        data = _profile()
        del data["design_guide"]
        _write_profile(profile_project, data)
        errors, _ = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert any("falta design_guide" in e for e in errors)

    def test_config_apunta_a_otro_perfil(self, profile_project):
        (profile_project / ".claude" / "config.json").write_text(json.dumps({"profile": "generic-python"}))
        errors, _ = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert any("config.json apunta" in e for e in errors)

    def test_sin_config_es_aviso(self, profile_project):
        (profile_project / ".claude" / "config.json").unlink()
        errors, warnings = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert errors == [] and any("config.json" in w for w in warnings)

    def test_copia_sin_adaptar(self, profile_project):
        base = _profile(profile_metadata={"name": "base"})
        (profile_project / vs.PROFILES_DIR / "base.json").write_text(json.dumps(base), encoding="utf-8")
        _, warnings = vs.profile_problems(profile_project, "mi-proyecto-custom")
        assert any("idéntico a base" in w for w in warnings)

    def test_cli(self, profile_project):
        import subprocess
        import sys
        ok = subprocess.run([sys.executable, str(SCRIPT), "--target", str(profile_project), "--no-color",
                             "--profile", "mi-proyecto-custom"], capture_output=True, text=True)
        assert ok.returncode == 0
        bad = subprocess.run([sys.executable, str(SCRIPT), "--target", str(profile_project), "--no-color",
                              "--profile", "no-existe"], capture_output=True, text=True)
        assert bad.returncode == 1
