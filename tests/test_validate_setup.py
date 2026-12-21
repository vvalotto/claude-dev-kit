"""
Tests de scripts/validate-setup.py — modos --tools, --context, --feature y --plan (con --complete), --edges y --bdd-results.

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
thresholds: "pyproject.toml"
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
