#!/usr/bin/env python3
"""
Claude Dev Kit - Validador de Instalación

Valida que una instalación del Claude Dev Kit fue exitosa, verificando
directorios requeridos, archivos críticos, configuración, e imports Python.

Uso:
    # Validar directorio actual
    python validate-setup.py

    # Validar directorio específico
    python validate-setup.py --target /path/to/proyecto

    # Modo verbose
    python validate-setup.py --verbose

    # Preflight de /implement-us: herramientas del pipeline (Fase 0)
    python validate-setup.py --tools [--bdd]

    # Validar el archivo de contexto de una US (Fase 0)
    python validate-setup.py --context US-001

    # Validar el .feature de una US (Fase 1)
    python validate-setup.py --feature US-001 --criteria 4

    # Validar el plan de implementación de una US (Fase 2)
    python validate-setup.py --plan US-001 --criteria 4

Autor: Victor Valotto
Versión: 1.3.0
"""

import sys
import json
import os
import re
import shutil
import argparse
import importlib.metadata
import importlib.util
from pathlib import Path
from typing import List, Tuple, Dict, Any, Optional
from dataclasses import dataclass, field


# =============================================================================
# CONFIGURACIÓN DE COLORES PARA TERMINAL
# =============================================================================

class Colors:
    """Códigos ANSI para colores en terminal"""
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    CYAN = '\033[0;36m'
    BOLD = '\033[1m'
    NC = '\033[0m'  # No Color

    @staticmethod
    def disable():
        """Deshabilitar colores"""
        Colors.RED = ''
        Colors.GREEN = ''
        Colors.YELLOW = ''
        Colors.BLUE = ''
        Colors.CYAN = ''
        Colors.BOLD = ''
        Colors.NC = ''


# =============================================================================
# DATACLASSES PARA RESULTADOS DE VALIDACIÓN
# =============================================================================

@dataclass
class ValidationResult:
    """Resultado de una validación individual"""
    name: str
    passed: bool
    message: str = ""
    is_warning: bool = False


@dataclass
class ValidationReport:
    """Reporte completo de validación"""
    target_dir: Path
    results: List[ValidationResult] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        """Retorna True si todas las validaciones críticas pasaron"""
        return all(r.passed or r.is_warning for r in self.results)

    @property
    def error_count(self) -> int:
        """Número de errores críticos"""
        return sum(1 for r in self.results if not r.passed and not r.is_warning)

    @property
    def warning_count(self) -> int:
        """Número de warnings"""
        return sum(1 for r in self.results if r.is_warning and not r.passed)


# =============================================================================
# CLASE PRINCIPAL DEL VALIDADOR
# =============================================================================

class SetupValidator:
    """
    Validador de instalación del Claude Dev Kit.

    Verifica que todos los componentes requeridos estén presentes y funcionales.
    """

    def __init__(self, target_dir: Path, verbose: bool = False):
        """
        Inicializar validador.

        Args:
            target_dir: Directorio del proyecto a validar
            verbose: Si True, mostrar información detallada
        """
        self.target_dir = target_dir
        self.verbose = verbose
        self.claude_dir = target_dir / '.claude'
        self.report = ValidationReport(target_dir=target_dir)

    def log_verbose(self, message: str):
        """Imprimir mensaje solo en modo verbose"""
        if self.verbose:
            print(f"  {Colors.CYAN}→{Colors.NC} {message}")

    def validate_directories(self) -> ValidationResult:
        """
        Verificar que directorios requeridos existen.

        Returns:
            ValidationResult con resultado de la validación
        """
        self.log_verbose("Verificando estructura de directorios...")

        required_dirs = [
            '.claude',
            '.claude/skills',
            '.claude/skills/implement-us',
            '.claude/templates',
            '.claude/templates/bdd',
            '.claude/templates/planning',
            '.claude/templates/testing',
            '.claude/templates/reporting',
            '.claude/tracking'
        ]

        missing_dirs = []
        for dir_path in required_dirs:
            full_path = self.target_dir / dir_path
            if not full_path.exists():
                missing_dirs.append(dir_path)
                self.log_verbose(f"  ❌ Falta: {dir_path}")
            else:
                self.log_verbose(f"  ✓ {dir_path}")

        if missing_dirs:
            return ValidationResult(
                name="Estructura de Directorios",
                passed=False,
                message=f"Faltan {len(missing_dirs)} directorios: {', '.join(missing_dirs[:3])}"
            )

        return ValidationResult(
            name="Estructura de Directorios",
            passed=True,
            message=f"{len(required_dirs)} directorios verificados"
        )

    def validate_files(self) -> ValidationResult:
        """
        Verificar que archivos críticos existen.

        Returns:
            ValidationResult con resultado de la validación
        """
        self.log_verbose("Verificando archivos críticos...")

        required_files = [
            '.claude/config.json',
            '.claude/skills/implement-us/skill.md',
            '.claude/skills/implement-us/artifacts.md',
            '.claude/skills/implement-us/conventions.md',
            '.claude/tracking/time_tracker.py',
            '.claude/tracking/commands.py',
            '.claude/tracking/__init__.py'
        ]

        missing_files = []
        for file_path in required_files:
            full_path = self.target_dir / file_path
            if not full_path.exists():
                missing_files.append(file_path)
                self.log_verbose(f"  ❌ Falta: {file_path}")
            elif not full_path.is_file():
                missing_files.append(f"{file_path} (no es archivo)")
                self.log_verbose(f"  ❌ No es archivo: {file_path}")
            else:
                self.log_verbose(f"  ✓ {file_path}")

        if missing_files:
            return ValidationResult(
                name="Archivos Críticos",
                passed=False,
                message=f"Faltan {len(missing_files)} archivos: {', '.join(missing_files[:2])}"
            )

        return ValidationResult(
            name="Archivos Críticos",
            passed=True,
            message=f"{len(required_files)} archivos verificados"
        )

    def validate_config_json(self) -> ValidationResult:
        """
        Validar que config.json es válido y tiene campos requeridos.

        Returns:
            ValidationResult con resultado de la validación
        """
        self.log_verbose("Verificando config.json...")

        config_file = self.claude_dir / 'config.json'

        if not config_file.exists():
            return ValidationResult(
                name="Configuración JSON",
                passed=False,
                message="config.json no existe"
            )

        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)

            self.log_verbose(f"  ✓ JSON válido")

            # Verificar campos requeridos
            required_keys = ['profile', 'version']
            missing_keys = [key for key in required_keys if key not in config]

            if missing_keys:
                return ValidationResult(
                    name="Configuración JSON",
                    passed=False,
                    message=f"Faltan keys requeridos: {', '.join(missing_keys)}"
                )

            self.log_verbose(f"  ✓ Perfil: {config['profile']}")
            self.log_verbose(f"  ✓ Versión: {config['version']}")

            return ValidationResult(
                name="Configuración JSON",
                passed=True,
                message=f"Perfil: {config['profile']}"
            )

        except json.JSONDecodeError as e:
            return ValidationResult(
                name="Configuración JSON",
                passed=False,
                message=f"JSON inválido: {e}"
            )
        except Exception as e:
            return ValidationResult(
                name="Configuración JSON",
                passed=False,
                message=f"Error: {e}"
            )

    def validate_python_imports(self) -> ValidationResult:
        """
        Validar que módulos Python pueden importarse.

        Returns:
            ValidationResult con resultado de la validación
        """
        self.log_verbose("Verificando imports Python...")

        # Agregar .claude al path para imports
        claude_dir_str = str(self.claude_dir.absolute())
        if claude_dir_str not in sys.path:
            sys.path.insert(0, claude_dir_str)

        try:
            # Intentar importar tracking module
            import tracking
            self.log_verbose(f"  ✓ import tracking")

            import tracking.time_tracker
            self.log_verbose(f"  ✓ import tracking.time_tracker")

            import tracking.commands
            self.log_verbose(f"  ✓ import tracking.commands")

            # Verificar que clases principales existen
            from tracking.time_tracker import TimeTracker, Task, Phase
            self.log_verbose(f"  ✓ Clases principales accesibles")

            return ValidationResult(
                name="Imports Python",
                passed=True,
                message="Módulos tracking importan correctamente"
            )

        except ImportError as e:
            return ValidationResult(
                name="Imports Python",
                passed=False,
                message=f"Error de import: {e}"
            )
        except Exception as e:
            return ValidationResult(
                name="Imports Python",
                passed=False,
                message=f"Error: {e}"
            )
        finally:
            # Remover .claude del path
            if claude_dir_str in sys.path:
                sys.path.remove(claude_dir_str)

    def validate_permissions(self) -> ValidationResult:
        """
        Validar permisos de ejecución en hooks (opcional).

        Returns:
            ValidationResult con resultado de la validación
        """
        self.log_verbose("Verificando permisos de hooks...")

        hooks_dir = self.claude_dir / 'hooks'

        if not hooks_dir.exists():
            return ValidationResult(
                name="Permisos de Hooks",
                passed=True,
                is_warning=True,
                message="Hooks no instalados (opcional)"
            )

        hooks = list(hooks_dir.glob('*.sh'))

        if not hooks:
            return ValidationResult(
                name="Permisos de Hooks",
                passed=True,
                is_warning=True,
                message="No se encontraron hooks .sh"
            )

        non_executable = []
        for hook in hooks:
            if not os.access(hook, os.X_OK):
                non_executable.append(hook.name)
                self.log_verbose(f"  ⚠️  No ejecutable: {hook.name}")
            else:
                self.log_verbose(f"  ✓ {hook.name}")

        if non_executable:
            return ValidationResult(
                name="Permisos de Hooks",
                passed=True,
                is_warning=True,
                message=f"{len(non_executable)} hooks sin permisos de ejecución"
            )

        return ValidationResult(
            name="Permisos de Hooks",
            passed=True,
            message=f"{len(hooks)} hooks con permisos correctos"
        )

    def generate_report(self) -> str:
        """
        Generar reporte de validación formateado.

        Returns:
            String con reporte formateado
        """
        lines = []
        separator = "━" * 50

        # Header
        lines.append(f"\n{separator}")
        lines.append(f"{Colors.BOLD}Claude Dev Kit - Validación de Instalación{Colors.NC}")
        lines.append(f"{separator}\n")
        lines.append(f"Target: {Colors.CYAN}{self.target_dir}{Colors.NC}\n")

        # Resultados de validaciones
        for result in self.report.results:
            if result.passed:
                if result.is_warning:
                    icon = f"{Colors.YELLOW}⚠️{Colors.NC} "
                    status = f"{Colors.YELLOW}WARNING{Colors.NC}"
                else:
                    icon = f"{Colors.GREEN}✅{Colors.NC}"
                    status = f"{Colors.GREEN}OK{Colors.NC}"
            else:
                icon = f"{Colors.RED}❌{Colors.NC}"
                status = f"{Colors.RED}FAIL{Colors.NC}"

            # Formatear nombre con padding
            name_padded = result.name.ljust(25, '.')

            lines.append(f"{icon} {name_padded} {status}")

            if result.message and (not result.passed or self.verbose):
                lines.append(f"   {Colors.CYAN}→{Colors.NC} {result.message}")

        # Separador
        lines.append(f"\n{separator}")

        # Resultado final
        if self.report.passed:
            result_icon = f"{Colors.GREEN}✅{Colors.NC}"
            result_text = f"{Colors.GREEN}{Colors.BOLD}INSTALACIÓN VÁLIDA{Colors.NC}"
        else:
            result_icon = f"{Colors.RED}❌{Colors.NC}"
            result_text = f"{Colors.RED}{Colors.BOLD}INSTALACIÓN INCOMPLETA{Colors.NC}"

        lines.append(f"Resultado: {result_icon} {result_text}")

        # Estadísticas
        if self.report.error_count > 0 or self.report.warning_count > 0:
            stats = []
            if self.report.error_count > 0:
                stats.append(f"{Colors.RED}{self.report.error_count} errores{Colors.NC}")
            if self.report.warning_count > 0:
                stats.append(f"{Colors.YELLOW}{self.report.warning_count} warnings{Colors.NC}")
            lines.append(f"   {' | '.join(stats)}")

        lines.append(f"{separator}\n")

        return '\n'.join(lines)

    def run(self) -> int:
        """
        Ejecutar todas las validaciones.

        Returns:
            Exit code (0 = éxito, 1 = error)
        """
        # Verificar que .claude/ existe
        if not self.claude_dir.exists():
            print(f"{Colors.RED}Error: Directorio .claude/ no encontrado en {self.target_dir}{Colors.NC}")
            print(f"Este proyecto no parece tener Claude Dev Kit instalado.")
            return 1

        # Ejecutar validaciones
        self.report.results.append(self.validate_directories())
        self.report.results.append(self.validate_files())
        self.report.results.append(self.validate_config_json())
        self.report.results.append(self.validate_python_imports())
        self.report.results.append(self.validate_permissions())

        # Generar y mostrar reporte
        report_text = self.generate_report()
        print(report_text)

        # Retornar exit code
        return 0 if self.report.passed else 1


# =============================================================================
# MODOS --tools Y --context (preflight del skill /implement-us, Fase 0)
# =============================================================================

# Herramientas que necesitan las Fases 4 a 7 en cualquier perfil:
# (nombre, módulo importable, paquete pip)
CORE_TOOLS = [
    ("pytest", "pytest", "pytest"),
    ("pytest-cov", "pytest_cov", "pytest-cov"),
    ("pylint", "pylint", "pylint"),
    ("radon", "radon", "radon"),
]

# Claves obligatorias del encabezado YAML de docs/plans/{US_ID}-context.md
CONTEXT_REQUIRED_KEYS = {
    "us_id": str,
    "us_title": str,
    "us_points": int,
    "us_priority": str,
    "us_file": str,
    "hu_source": str,
    "hu_type": str,
    "bdd": bool,
    "phases": list,
    "profile": str,
    "architecture_pattern": str,
    "architecture_doc": str,
    "architecture_match": (bool, str),
    "project_context": bool,
    "codeguard": bool,
    "thresholds": str,
}

PROFILES_DIR = Path(".claude") / "skills" / "implement-us" / "customizations"


def _line(level: str, name: str, detail: str = "") -> None:
    """Imprimir una línea de resultado: OK, FALTA (error) o AVISO."""
    icon, color = {
        "ok": ("✅", Colors.GREEN),
        "error": ("❌", Colors.RED),
        "warn": ("⚠️ ", Colors.YELLOW),
        "info": ("ℹ️ ", Colors.CYAN),
    }[level]
    suffix = f" — {detail}" if detail else ""
    print(f"{color}{icon} {name}{Colors.NC}{suffix}")


def _dist_installed(dist_name: str) -> bool:
    """True si el paquete pip está instalado en el intérprete actual."""
    try:
        importlib.metadata.version(dist_name)
        return True
    except importlib.metadata.PackageNotFoundError:
        return False


def _requirement_name(requirement: str) -> str:
    """Extraer el nombre del paquete de 'pytest-qt>=4.2.0  # comentario'."""
    match = re.match(r"[A-Za-z0-9_.\-]+", requirement.strip())
    return match.group(0) if match else ""


def _read_profile_name(target: Path, override: str = None) -> str:
    """Perfil activo: argumento explícito o clave 'profile' de .claude/config.json."""
    if override:
        return override
    config_path = target / ".claude" / "config.json"
    if config_path.exists():
        try:
            return json.loads(config_path.read_text(encoding="utf-8")).get("profile", "")
        except json.JSONDecodeError:
            return ""
    return ""


def _profile_test_plugins(profile_path: Path) -> List[str]:
    """Plugins de pytest que el perfil declara como requeridos (pytest-bdd se trata aparte)."""
    try:
        data = json.loads(profile_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    plugins = []
    core = {"pytest", "pytest-cov", "pytest-bdd"}
    for requirement in data.get("dependencies", {}).get("required", []):
        name = _requirement_name(requirement)
        if not name.lower().startswith("pytest") or name.lower() in core:
            continue
        if name not in plugins:
            plugins.append(name)
    return plugins


def run_tools_check(target: Path, include_bdd: bool = False, profile: str = None) -> int:
    """
    Verificar que las herramientas del pipeline /implement-us están disponibles.

    Returns:
        0 si no hay errores, 1 si falta alguna herramienta requerida.
    """
    errors = 0
    print(f"\n{Colors.BOLD}Herramientas de /implement-us{Colors.NC}\n")

    # Intérprete: el chequeo es válido solo para este Python
    in_venv = sys.prefix != sys.base_prefix or bool(os.environ.get("VIRTUAL_ENV"))
    _line("ok" if in_venv else "warn", f"Intérprete: {sys.executable}",
          "entorno virtual" if in_venv else "no es un entorno virtual; verificá que sea el del proyecto")

    # Herramientas núcleo
    for display, module, package in CORE_TOOLS:
        if importlib.util.find_spec(module):
            _line("ok", display)
        else:
            _line("error", display, f"pip install {package}")
            errors += 1

    if include_bdd:
        if importlib.util.find_spec("pytest_bdd"):
            _line("ok", "pytest-bdd")
        else:
            _line("error", "pytest-bdd", "pip install pytest-bdd")
            errors += 1

    # Plugins de test del perfil activo
    profile_name = _read_profile_name(target, profile)
    if not profile_name:
        _line("warn", "Perfil activo", "no se encontró (.claude/config.json sin clave 'profile')")
    else:
        profile_path = target / PROFILES_DIR / f"{profile_name}.json"
        if not profile_path.exists():
            _line("error", f"Perfil '{profile_name}'", f"no existe {profile_path}")
            errors += 1
        else:
            plugins = _profile_test_plugins(profile_path)
            for plugin in plugins:
                if _dist_installed(plugin):
                    _line("ok", plugin, f"requerido por el perfil {profile_name}")
                else:
                    _line("error", plugin, f"pip install {plugin}  (requerido por el perfil {profile_name})")
                    errors += 1
            if not plugins:
                _line("info", f"Perfil {profile_name}", "no declara plugins de test adicionales")

    # CodeGuard: se detecta, no lo impone el perfil
    pyproject = target / "pyproject.toml"
    configured = pyproject.exists() and "[tool.codeguard]" in pyproject.read_text(encoding="utf-8")
    installed = shutil.which("codeguard") is not None
    if configured and not installed:
        _line("error", "codeguard", "el proyecto lo configura ([tool.codeguard]) pero no está instalado")
        errors += 1
    elif installed:
        _line("ok", "codeguard")
        if sys.version_info < (3, 11):
            _line("warn", "codeguard", "requiere Python 3.11 o superior")
    print(f"CODEGUARD: {'detectado' if (configured or installed) else 'no detectado'}")

    # Herramientas de apoyo (no bloquean)
    if shutil.which("git"):
        _line("ok", "git")
    else:
        _line("warn", "git", "no se encontró; la Fase 7 lo usa para acotar el análisis a los archivos de la US")
    if shutil.which("jq"):
        _line("ok", "jq")
    else:
        _line("warn", "jq", "no se encontró; algunas fases lo usan para leer JSON")

    print()
    if errors:
        print(f"{Colors.RED}{errors} herramienta(s) requerida(s) faltan.{Colors.NC}")
        return 1
    print(f"{Colors.GREEN}Entorno listo.{Colors.NC}")
    return 0


def _parse_scalar(raw: str):
    """Interpretar un valor escalar simple de YAML (str, bool, int, lista)."""
    raw = raw.strip()
    if raw.startswith('"'):
        end = raw.find('"', 1)
        return raw[1:end] if end != -1 else raw[1:]
    raw = re.split(r"\s+#", raw, maxsplit=1)[0].strip()
    if raw.startswith("[") and raw.endswith("]"):
        items = [i.strip().strip('"') for i in raw[1:-1].split(",") if i.strip()]
        return [int(i) if re.fullmatch(r"-?\d+", i) else i for i in items]
    if raw in ("true", "false"):
        return raw == "true"
    if re.fullmatch(r"-?\d+", raw):
        return int(raw)
    return raw


def parse_frontmatter(text: str) -> Dict[str, Any]:
    """Leer el encabezado YAML plano (clave: valor) de un archivo markdown."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("el archivo no empieza con un encabezado '---'")
    data: Dict[str, Any] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return data
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"línea inválida en el encabezado: {line!r}")
        key, value = line.split(":", 1)
        data[key.strip()] = _parse_scalar(value)
    raise ValueError("el encabezado no se cierra con '---'")


def validate_context_data(data: Dict[str, Any], us_id: str, target: Path) -> List[str]:
    """Devolver la lista de problemas del contexto (vacía si es válido)."""
    problems = []
    for key, expected in CONTEXT_REQUIRED_KEYS.items():
        if key not in data:
            problems.append(f"falta la clave '{key}'")
        elif isinstance(data[key], bool) and expected is int:
            problems.append(f"'{key}' debe ser un número entero")
        elif not isinstance(data[key], expected):
            problems.append(f"'{key}' tiene un tipo inválido")
    if problems:
        return problems

    if data["us_id"] != us_id:
        problems.append(f"us_id '{data['us_id']}' no coincide con {us_id}")
    match = data["architecture_match"]
    if isinstance(match, str) and match != "unknown":
        problems.append("architecture_match debe ser true, false o unknown")

    phases = data["phases"]
    if not all(isinstance(p, int) and 0 <= p <= 9 for p in phases):
        problems.append("phases debe ser una lista de enteros entre 0 y 9")
    else:
        for required in (0, 9):
            if required not in phases:
                problems.append(f"phases debe incluir la fase {required}")
        bdd_phases = {1, 6}
        if data["bdd"] and not bdd_phases.issubset(phases):
            problems.append("bdd es true pero phases no incluye las fases 1 y 6")
        if not data["bdd"] and bdd_phases & set(phases):
            problems.append("bdd es false pero phases incluye las fases 1 o 6")

    if not (target / PROFILES_DIR / f"{data['profile']}.json").exists():
        problems.append(f"el perfil '{data['profile']}' no existe en customizations/")
    if not (target / data["us_file"]).exists():
        problems.append(f"us_file no existe: {data['us_file']}")
    return problems


def run_context_check(target: Path, us_id: str) -> int:
    """Validar docs/plans/{us_id}-context.md. Returns 0 si es válido, 1 si no."""
    path = target / "docs" / "plans" / f"{us_id}-context.md"
    print(f"\n{Colors.BOLD}Contexto de {us_id}{Colors.NC}\n")
    if not path.exists():
        _line("error", str(path), "no existe")
        return 1
    try:
        data = parse_frontmatter(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        _line("error", str(path), str(exc))
        return 1
    problems = validate_context_data(data, us_id, target)
    if problems:
        for problem in problems:
            _line("error", problem)
        print(f"\n{Colors.RED}{len(problems)} problema(s) en {path}.{Colors.NC}")
        return 1
    _line("ok", str(path), "contexto válido")
    return 0


# --- Validación del archivo .feature (Fase 1) --------------------------------

SPANISH_KEYWORD_RE = re.compile(
    r"^(Dado|Dada|Dados|Dadas|Cuando|Entonces|Escenario|Caracter[ií]stica|"
    r"Funcionalidad|Antecedentes|Esquema del escenario|Y|Pero)\b"
)
STEP_RE = re.compile(r"^(Given|When|Then|And|But)\b")
SCENARIO_RE = re.compile(r"^Scenario(?: Outline)?:\s*(.*)$")
AC_NAME_RE = re.compile(r"^AC(\d+)\s+[—–-]\s+\S")


def validate_feature_text(text: str, criteria: int = None, manual: List[int] = None) -> Tuple[List[str], int, int]:
    """Validar el contenido de un .feature.

    `manual` lista criterios que se verifican a mano (solo JavaScript): no exigen escenario.
    Returns (problemas, cantidad_de_escenarios, cantidad_de_criterios_cubiertos).
    """
    problems: List[str] = []
    in_background = False
    background_has_given = False
    scenarios: List[Dict[str, Any]] = []
    current = None
    has_feature = False

    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        if re.match(r"^#\s*language\s*:", line, re.IGNORECASE):
            problems.append(f"línea {number}: no usar '# language:' (keywords en inglés, texto en español)")
            continue
        if line.startswith("#"):
            continue
        if line.startswith("@"):
            problems.append(f"línea {number}: no usar tags ({line.split()[0]}); pytest-bdd los convierte en marks")
            continue
        if SPANISH_KEYWORD_RE.match(line):
            problems.append(f"línea {number}: keyword en español ('{line.split()[0]}'); usar Feature/Scenario/Given/When/Then/And")
            continue
        if line.startswith("Feature:"):
            has_feature = True
            continue
        if line.startswith("Background:"):
            in_background, current = True, None
            continue
        match = SCENARIO_RE.match(line)
        if match:
            in_background = False
            name = match.group(1).strip()
            current = {"name": name, "line": number, "kinds": set(), "last": None}
            scenarios.append(current)
            continue
        step = STEP_RE.match(line)
        if step:
            keyword = step.group(1)
            if in_background:
                if keyword == "Given":
                    background_has_given = True
                continue
            if current is None:
                problems.append(f"línea {number}: paso fuera de un Scenario")
                continue
            kind = current["last"] if keyword in ("And", "But") else keyword
            if kind is None:
                problems.append(f"línea {number}: '{keyword}' sin un Given/When/Then previo")
                continue
            current["last"] = kind
            current["kinds"].add(kind)

    if not has_feature:
        problems.append("falta la línea 'Feature:'")
    if not scenarios:
        problems.append("no hay ningún 'Scenario:'")

    covered = set()
    for sc in scenarios:
        label = f"escenario '{sc['name']}' (línea {sc['line']})"
        match = AC_NAME_RE.match(sc["name"])
        if match:
            covered.add(int(match.group(1)))
        else:
            problems.append(f"{label}: el nombre debe ser 'ACn — comportamiento'")
        required = {"When", "Then"} if background_has_given else {"Given", "When", "Then"}
        missing = sorted(required - sc["kinds"], key=["Given", "When", "Then"].index)
        if missing:
            problems.append(f"{label}: falta {', '.join(missing)}")

    expected = criteria if criteria is not None else (max(covered) if covered else 0)
    gaps = [n for n in range(1, expected + 1) if n not in covered and n not in (manual or [])]
    if gaps:
        problems.append("criterios sin escenario: " + ", ".join(f"AC{n}" for n in gaps))
    if criteria is not None:
        extra = sorted(n for n in covered if n > criteria)
        if extra:
            problems.append(f"escenarios para criterios inexistentes (la HU tiene {criteria}): "
                            + ", ".join(f"AC{n}" for n in extra))
    return problems, len(scenarios), len(covered)


def run_feature_check(target: Path, us_id: str, criteria: int = None, manual: List[int] = None) -> int:
    """Validar tests/features/{us_id}-*.feature. Returns 0 si es válido, 1 si no."""
    print(f"\n{Colors.BOLD}Feature de {us_id}{Colors.NC}\n")
    files = sorted((target / "tests" / "features").glob(f"{us_id}-*.feature"))
    if len(files) != 1:
        detail = "no existe" if not files else "hay más de uno: " + ", ".join(f.name for f in files)
        _line("error", f"tests/features/{us_id}-*.feature", detail)
        return 1
    problems, n_scenarios, n_criteria = validate_feature_text(
        files[0].read_text(encoding="utf-8"), criteria, manual)
    if problems:
        for problem in problems:
            _line("error", problem)
        print(f"\n{Colors.RED}{len(problems)} problema(s) en {files[0].name}.{Colors.NC}")
        return 1
    _line("ok", files[0].name, f"{n_scenarios} escenario(s) para {n_criteria} criterio(s)")
    return 0


# --- Validación del plan de implementación (Fase 2) --------------------------

TASK_RE = re.compile(r"^- \[[ xX]\] T(\d+) — \S")
COVERS_RE = re.compile(r"^\s+- Cubre:\s*(.*)$")
CONTRACT_RE = re.compile(r"^(\s+)- Contrato:\s*(.*)$")
NO_CONTRACT_RE = re.compile(r"^ninguno\s*[—-]\s*\S", re.IGNORECASE)
PLACEHOLDER_RE = re.compile(r"\{[^{}\n]+\}")


def validate_plan_text(text: str, criteria: int = None) -> Tuple[List[str], int, int]:
    """Validar el contenido de un plan de implementación.

    Returns (problemas, cantidad_de_tareas, cantidad_de_criterios_cubiertos).
    """
    problems: List[str] = []
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)

    leftovers = sorted(set(PLACEHOLDER_RE.findall(text)))
    if leftovers:
        problems.append("placeholders sin completar: " + ", ".join(leftovers[:5])
                        + (" …" if len(leftovers) > 5 else ""))

    tasks: List[Dict[str, Any]] = []
    contract_indent = None
    for number, raw in enumerate(text.splitlines(), start=1):
        task = TASK_RE.match(raw)
        if task:
            tasks.append({"n": int(task.group(1)), "line": number, "covers": None, "contract": None})
            contract_indent = None
            continue
        if tasks and re.match(r"^- \[[ xX]\]", raw):
            problems.append(f"línea {number}: tarea sin el formato '- [ ] T{{n}} — nombre'")
            continue
        contract = CONTRACT_RE.match(raw)
        if contract and tasks:
            tasks[-1]["contract"] = {"inline": contract.group(2).strip(), "items": 0}
            contract_indent = len(contract.group(1))
            continue
        if contract_indent is not None and tasks:
            item = re.match(r"^(\s+)- \S", raw)
            if item and len(item.group(1)) > contract_indent:
                tasks[-1]["contract"]["items"] += 1
                continue
            contract_indent = None
        covers = COVERS_RE.match(raw)
        if covers and tasks:
            tasks[-1]["covers"] = {int(n) for n in re.findall(r"AC(\d+)", covers.group(1))}

    if not tasks:
        problems.append("no hay ninguna tarea con el formato '- [ ] T{n} — nombre'")
    numbers = [t["n"] for t in tasks]
    if numbers != list(range(1, len(tasks) + 1)):
        problems.append("la numeración de tareas debe ser consecutiva desde T1: " + ", ".join(f"T{n}" for n in numbers))

    for task in tasks:
        contract = task["contract"]
        label = f"T{task['n']} (línea {task['line']})"
        if contract is None:
            problems.append(f"{label}: falta 'Contrato:'")
        elif contract["inline"]:
            if not NO_CONTRACT_RE.match(contract["inline"]):
                problems.append(f"{label}: 'Contrato:' debe listar firmas como subitems o decir 'ninguno — motivo'")
        elif contract["items"] == 0:
            problems.append(f"{label}: 'Contrato:' vacío (listá las firmas o escribí 'ninguno — motivo')")

    covered = set()
    for task in tasks:
        if not task["covers"]:
            problems.append(f"T{task['n']} (línea {task['line']}): falta 'Cubre: ACn'")
        else:
            covered |= task["covers"]

    if criteria is not None:
        gaps = [n for n in range(1, criteria + 1) if n not in covered]
        if gaps:
            problems.append("criterios sin tarea: " + ", ".join(f"AC{n}" for n in gaps))
        extra = sorted(n for n in covered if n > criteria or n < 1)
        if extra:
            problems.append(f"tareas que cubren criterios inexistentes (la HU tiene {criteria}): "
                            + ", ".join(f"AC{n}" for n in extra))
    return problems, len(tasks), len(covered)


FILE_ITEM_RE = re.compile(r"^\s+- `([^`]+)`")


def validate_plan_complete(text: str, target: Path) -> List[str]:
    """Comprobar que el plan quedó implementado (Fase 3).

    Cada tarea debe estar marcada [x] y cada archivo listado (subitem con la
    ruta entre backticks) debe existir bajo target. Returns problemas.
    """
    problems: List[str] = []
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    current = None
    contract_indent = None
    for raw in text.splitlines():
        task = re.match(r"^- \[([ xX])\] T(\d+) — ", raw)
        if task:
            current = f"T{task.group(2)}"
            contract_indent = None
            if task.group(1) == " ":
                problems.append(f"{current}: tarea sin completar")
            continue
        if current is None:
            continue
        contract = CONTRACT_RE.match(raw)
        if contract:
            contract_indent = len(contract.group(1))
            continue
        if contract_indent is not None:
            item = re.match(r"^(\s+)- \S", raw)
            if item and len(item.group(1)) > contract_indent:
                continue
            contract_indent = None
        item = FILE_ITEM_RE.match(raw)
        if item:
            rel = item.group(1).strip()
            if not (target / rel).is_file():
                problems.append(f"{current}: no existe el archivo {rel}")
    return problems


def run_plan_check(target: Path, us_id: str, criteria: int = None, complete: bool = False) -> int:
    """Validar docs/plans/{us_id}-plan.md. Returns 0 si es válido, 1 si no.

    Con complete=True comprueba además que todas las tareas estén hechas y
    sus archivos existan (cierre de la Fase 3).
    """
    path = target / "docs" / "plans" / f"{us_id}-plan.md"
    print(f"\n{Colors.BOLD}Plan de {us_id}{Colors.NC}\n")
    if not path.exists():
        _line("error", str(path), "no existe")
        return 1
    text = path.read_text(encoding="utf-8")
    problems, n_tasks, n_criteria = validate_plan_text(text, criteria)
    if complete:
        problems += validate_plan_complete(text, target)
    if problems:
        for problem in problems:
            _line("error", problem)
        print(f"\n{Colors.RED}{len(problems)} problema(s) en {path.name}.{Colors.NC}")
        return 1
    detail = f"{n_tasks} tarea(s) para {n_criteria} criterio(s)"
    if complete:
        detail += ", todas implementadas"
    _line("ok", path.name, detail)
    return 0


# --- Resultados BDD (Fase 6) -------------------------------------------------

BDD_TEST_RE = re.compile(r"^test_ac(\d+)(?:_|$)", re.IGNORECASE)


def validate_bdd_results(feature_text: str, junit_text: str, criteria: int = None,
                         manual: List[int] = None) -> Tuple[List[str], int, int]:
    """Cruzar los escenarios del .feature con el JUnit de la ejecución.

    pytest-bdd nombra cada test `test_ac{n}_...` a partir de `Scenario: AC{n} — ...`. Un escenario
    que pytest nunca ejecutó no falla: simplemente no aparece, y esta función lo detecta.

    Returns (problemas, escenarios_del_feature, escenarios_ejecutados_y_pasando).
    """
    import xml.etree.ElementTree as ET

    problems: List[str] = []
    declared: Dict[int, int] = {}
    for raw in feature_text.splitlines():
        match = SCENARIO_RE.match(raw.strip())
        if match:
            ac = AC_NAME_RE.match(match.group(1).strip())
            if ac:
                declared[int(ac.group(1))] = declared.get(int(ac.group(1)), 0) + 1

    try:
        root = ET.fromstring(junit_text)
    except ET.ParseError as error:
        return [f"el JUnit no es un XML válido: {error}"], sum(declared.values()), 0

    executed: Dict[int, int] = {}
    passed: Dict[int, int] = {}
    failed: List[str] = []
    skipped: List[str] = []
    for case in root.iter("testcase"):
        name = case.get("name", "")
        match = BDD_TEST_RE.match(name)
        if not match:
            continue
        ac = int(match.group(1))
        executed[ac] = executed.get(ac, 0) + 1
        if case.find("failure") is not None or case.find("error") is not None:
            failed.append(name)
        elif case.find("skipped") is not None:
            skipped.append(name)
        else:
            passed[ac] = passed.get(ac, 0) + 1

    for ac in sorted(declared):
        if executed.get(ac, 0) < declared[ac]:
            problems.append(f"AC{ac}: el feature declara {declared[ac]} escenario(s) y el JUnit registra "
                            f"{executed.get(ac, 0)} (falta `scenarios(...)` o el escenario no se ejecutó)")
    problems += [f"escenario fallido: {name}" for name in failed]
    problems += [f"escenario saltado: {name}" for name in skipped]

    expected = criteria if criteria is not None else (max(declared) if declared else 0)
    gaps = [n for n in range(1, expected + 1) if passed.get(n, 0) == 0 and n not in (manual or [])]
    if gaps:
        problems.append("criterios sin escenario pasando: " + ", ".join(f"AC{n}" for n in gaps))
    return problems, sum(declared.values()), sum(passed.values())


def run_bdd_check(target: Path, us_id: str, criteria: int = None, junit: str = "reports/bdd-results.xml",
                  manual: List[int] = None) -> int:
    """Validar que los escenarios de tests/features/{us_id}-*.feature se ejecutaron y pasaron."""
    print(f"\n{Colors.BOLD}Resultados BDD de {us_id}{Colors.NC}\n")
    features = sorted((target / "tests" / "features").glob(f"{us_id}-*.feature"))
    if len(features) != 1:
        _line("error", f"tests/features/{us_id}-*.feature", f"se esperaba 1 archivo y hay {len(features)}")
        return 1
    junit_path = Path(junit) if Path(junit).is_absolute() else target / junit
    if not junit_path.exists():
        _line("error", str(junit_path), "no existe: ejecutá pytest con --junit-xml")
        return 1
    problems, n_scenarios, n_passed = validate_bdd_results(
        features[0].read_text(encoding="utf-8"), junit_path.read_text(encoding="utf-8"), criteria, manual)
    if problems:
        for problem in problems:
            _line("error", problem)
        print(f"\n{Colors.RED}{len(problems)} problema(s) en los resultados BDD.{Colors.NC}")
        return 1
    _line("ok", features[0].name, f"{n_passed} de {n_scenarios} escenario(s) ejecutados y pasando")
    return 0


# --- Aristas de dependencia entre módulos (Fase 5) ---------------------------

# Módulos de la biblioteca estándar con efectos: se tratan como borde externo.
EFFECTFUL_STDLIB = {
    "time", "datetime", "random", "secrets", "socket", "ssl", "subprocess", "shutil", "tempfile",
    "sqlite3", "urllib", "http", "smtplib", "ftplib", "asyncio", "threading", "multiprocessing",
    "os", "pathlib",
}


def plan_python_files(text: str) -> List[str]:
    """Rutas .py listadas como subitems con backticks en las tareas del plan (sin el contrato)."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    files: List[str] = []
    contract_indent = None
    in_task = False
    for raw in text.splitlines():
        if re.match(r"^- \[[ xX]\] T\d+ — ", raw):
            in_task, contract_indent = True, None
            continue
        if not in_task:
            continue
        contract = CONTRACT_RE.match(raw)
        if contract:
            contract_indent = len(contract.group(1))
            continue
        if contract_indent is not None:
            item = re.match(r"^(\s+)- \S", raw)
            if item and len(item.group(1)) > contract_indent:
                continue
            contract_indent = None
        item = FILE_ITEM_RE.match(raw)
        if item and item.group(1).strip().endswith(".py"):
            rel = item.group(1).strip()
            if rel not in files:
                files.append(rel)
    return files


def _resolve_project_module(target: Path, dotted: str) -> Optional[str]:
    """Ruta relativa (con /) del archivo del proyecto que implementa el módulo, o None."""
    parts = dotted.split(".")
    for base in ("", "src/"):
        as_module = target / (base + "/".join(parts) + ".py")
        as_package = target / (base + "/".join(parts)) / "__init__.py"
        for candidate in (as_module, as_package):
            if candidate.is_file():
                return candidate.relative_to(target).as_posix()
    return None


def _file_package(rel: str) -> List[str]:
    """Paquete (lista de partes) de un archivo, sin el prefijo src/."""
    parts = rel[:-3].split("/")
    if parts and parts[0] == "src":
        parts = parts[1:]
    return parts[:-1]


def collect_edges(target: Path, files: List[str]) -> Tuple[List[Tuple[str, str]], Dict[str, List[str]], List[str]]:
    """Aristas de dependencia de los archivos del plan.

    Returns (aristas propias [(origen, destino)], bordes externos por archivo, archivos inexistentes).
    """
    import ast
    stdlib = getattr(sys, "stdlib_module_names", set())
    edges: List[Tuple[str, str]] = []
    borders: Dict[str, List[str]] = {}
    missing: List[str] = []
    for rel in files:
        path = target / rel
        if not path.is_file():
            missing.append(rel)
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        package = _file_package(rel)
        found: List[Tuple[str, Optional[str]]] = []  # (módulo dotted, nombre importado)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                found += [(alias.name, None) for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    base = package[: len(package) - (node.level - 1)] if node.level > 1 else package
                    module = ".".join(base + ([node.module] if node.module else []))
                else:
                    module = node.module or ""
                found += [(module, alias.name) for alias in node.names]
        for module, name in found:
            destination = None
            if name:
                destination = _resolve_project_module(target, f"{module}.{name}" if module else name)
            if destination is None and module:
                destination = _resolve_project_module(target, module)
            if destination is not None:
                if destination != rel and (rel, destination) not in edges:
                    edges.append((rel, destination))
                continue
            root = module.split(".")[0] if module else ""
            if not root:
                continue
            if root in stdlib and root not in EFFECTFUL_STDLIB:
                continue
            borders.setdefault(rel, [])
            if root not in borders[rel]:
                borders[rel].append(root)
    return edges, borders, missing


def integration_section(text: str) -> str:
    """Contenido de la sección '## Integración' de test-design.md ('' si no existe)."""
    match = re.search(r"^## Integraci[oó]n\s*$(.*?)(?=^## |\Z)", text, flags=re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def missing_edges(edges: List[Tuple[str, str]], section: str) -> List[Tuple[str, str]]:
    """Aristas que no aparecen (origen y destino en la misma línea) en la sección."""
    lines = section.splitlines()
    return [(a, b) for a, b in edges if not any(a in line and b in line for line in lines)]


def run_edges_check(target: Path, us_id: str, check: bool = False) -> int:
    """Listar las aristas de dependencia de la US; con check, exigirlas en test-design.md."""
    plan = target / "docs" / "plans" / f"{us_id}-plan.md"
    print(f"\n{Colors.BOLD}Aristas de dependencia de {us_id}{Colors.NC}\n")
    if not plan.exists():
        _line("error", str(plan), "no existe")
        return 1
    files = plan_python_files(plan.read_text(encoding="utf-8"))
    if not files:
        _line("error", plan.name, "el plan no lista archivos .py")
        return 1
    edges, borders, missing = collect_edges(target, files)
    for rel in missing:
        _line("error", rel, "listado en el plan pero no existe")
    for origin, destination in edges:
        _line("ok", f"{origin} → {destination}")
    for rel, names in borders.items():
        _line("warn", f"{rel}: borde externo", ", ".join(names))
    if not edges:
        _line("warn", "sin aristas propias", "los archivos del plan no se importan entre sí ni usan otros módulos del proyecto")
    problems = len(missing)
    if check:
        design = target / "docs" / "plans" / f"{us_id}-test-design.md"
        if not design.exists():
            _line("error", str(design), "no existe")
            return 1
        section = integration_section(design.read_text(encoding="utf-8"))
        if not section.strip():
            _line("error", design.name, "falta la sección '## Integración'")
            return 1
        for origin, destination in missing_edges(edges, section):
            _line("error", f"{origin} → {destination}", "sin fila en '## Integración'")
            problems += 1
    if problems:
        print(f"\n{Colors.RED}{problems} problema(s).{Colors.NC}")
        return 1
    return 0


# =============================================================================
# FUNCIÓN PRINCIPAL
# =============================================================================

def main():
    """Punto de entrada principal del validador"""

    parser = argparse.ArgumentParser(
        description='Claude Dev Kit - Validador de Instalación',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  # Validar directorio actual
  python validate-setup.py

  # Validar directorio específico
  python validate-setup.py --target /path/to/proyecto

  # Modo verbose con detalles
  python validate-setup.py --verbose

  # Sin colores (para CI/CD)
  python validate-setup.py --no-color

Exit codes:
  0 - Instalación válida
  1 - Instalación incompleta o errores
        """
    )

    parser.add_argument(
        '--target',
        type=Path,
        default=Path.cwd(),
        help='Directorio del proyecto a validar (default: directorio actual)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Mostrar información detallada de validación'
    )

    parser.add_argument(
        '--no-color',
        action='store_true',
        help='Deshabilitar colores en output'
    )

    parser.add_argument(
        '--tools',
        action='store_true',
        help='Verificar las herramientas del pipeline /implement-us (en vez de la instalación)'
    )

    parser.add_argument(
        '--bdd',
        action='store_true',
        help='Con --tools: exigir también pytest-bdd'
    )

    parser.add_argument(
        '--profile',
        default=None,
        help='Con --tools: perfil a usar (default: clave "profile" de .claude/config.json)'
    )

    parser.add_argument(
        '--context',
        metavar='US_ID',
        default=None,
        help='Validar docs/plans/<US_ID>-context.md (en vez de la instalación)'
    )

    parser.add_argument(
        '--feature',
        metavar='US_ID',
        default=None,
        help='Validar tests/features/<US_ID>-*.feature (en vez de la instalación)'
    )

    parser.add_argument(
        '--criteria',
        type=int,
        default=None,
        help='Con --feature, --plan o --bdd-results: cantidad de criterios de aceptación de la HU'
    )

    parser.add_argument(
        '--plan',
        metavar='US_ID',
        default=None,
        help='Validar docs/plans/<US_ID>-plan.md (en vez de la instalación)'
    )

    parser.add_argument(
        '--complete',
        action='store_true',
        help='Con --plan: exigir además todas las tareas [x] y sus archivos existentes (cierre de Fase 3)'
    )

    parser.add_argument(
        '--manual',
        default='',
        help='Con --feature o --bdd-results: criterios de verificación manual (solo JavaScript), '
             'por ejemplo "3,5". No exigen escenario'
    )

    parser.add_argument(
        '--bdd-results',
        metavar='US_ID',
        default=None,
        help='Cruzar tests/features/<US_ID>-*.feature con el JUnit de la ejecución (Fase 6)'
    )

    parser.add_argument(
        '--junit',
        default='reports/bdd-results.xml',
        help='Con --bdd-results: ruta del JUnit XML (default: reports/bdd-results.xml)'
    )

    parser.add_argument(
        '--edges',
        metavar='US_ID',
        default=None,
        help='Listar las aristas de dependencia entre módulos de docs/plans/<US_ID>-plan.md (Fase 5)'
    )

    parser.add_argument(
        '--check',
        action='store_true',
        help='Con --edges: exigir una fila por arista en la sección "## Integración" de <US_ID>-test-design.md'
    )

    args = parser.parse_args()

    # Deshabilitar colores si se solicita
    if args.no_color:
        Colors.disable()

    # Modos del pipeline /implement-us: reemplazan la validación de instalación
    if args.tools or args.context or args.feature or args.plan or args.edges or args.bdd_results:
        manual = [int(n) for n in re.findall(r"\d+", args.manual)]
        exit_codes = []
        if args.tools:
            exit_codes.append(run_tools_check(args.target, args.bdd, args.profile))
        if args.context:
            exit_codes.append(run_context_check(args.target, args.context))
        if args.feature:
            exit_codes.append(run_feature_check(args.target, args.feature, args.criteria, manual))
        if args.plan:
            exit_codes.append(run_plan_check(args.target, args.plan, args.criteria, args.complete))
        if args.edges:
            exit_codes.append(run_edges_check(args.target, args.edges, args.check))
        if args.bdd_results:
            exit_codes.append(run_bdd_check(args.target, args.bdd_results, args.criteria, args.junit, manual))
        sys.exit(1 if any(exit_codes) else 0)

    try:
        # Crear y ejecutar validador
        validator = SetupValidator(
            target_dir=args.target,
            verbose=args.verbose
        )

        exit_code = validator.run()
        sys.exit(exit_code)

    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Validación cancelada por el usuario{Colors.NC}")
        sys.exit(130)
    except Exception as e:
        print(f"{Colors.RED}Error fatal: {e}{Colors.NC}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
