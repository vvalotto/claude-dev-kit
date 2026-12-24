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

    # Puerta de calidad de código de una US (Fase 7)
    python validate-setup.py --quality US-001 [--accept cobertura="motivo"]

    # Documentación de una US: docstrings públicos y CHANGELOG (Fase 8)
    python validate-setup.py --docs US-001

    # Reporte final de una US: generarlo y verificar que está completo (Fase 9)
    python validate-setup.py --report US-001
    python validate-setup.py --report US-001 --check

Autor: Victor Valotto
Versión: 1.3.0
"""

import sys
import ast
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
# Ruta web: empieza con / al principio de una palabra (`/reservas/{id}`). `src/{bc}/` y `{ruta/archivo.py}` no lo son.
WEB_ROUTE_RE = re.compile(r"(?<![\w.}/-])/[^\s`\"'()]+")
ROUTE_PARAM_RE = re.compile(r"\{[a-z_][a-z0-9_]*(?::[a-z]+)?\}")


def find_placeholders(text: str) -> List[str]:
    """Placeholders sin completar, sin contar los parámetros en minúscula de las rutas web (`/reservas/{id}`)."""
    text = WEB_ROUTE_RE.sub(lambda route: ROUTE_PARAM_RE.sub("", route.group(0)), text)
    return sorted(set(PLACEHOLDER_RE.findall(text)))


def validate_plan_text(text: str, criteria: int = None) -> Tuple[List[str], int, int]:
    """Validar el contenido de un plan de implementación.

    Returns (problemas, cantidad_de_tareas, cantidad_de_criterios_cubiertos).
    """
    problems: List[str] = []
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)

    leftovers = find_placeholders(text)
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


# --- Puerta de calidad de código (Fase 7) -------------------------------------

import subprocess
import tempfile
from datetime import date

try:  # Python 3.11+
    import tomllib
except ImportError:  # pragma: no cover - rama según versión
    tomllib = None

QUALITY_METRICS = ("pylint", "cc", "mi", "cobertura", "codeguard")
CODEGUARD_BLOCKING_CHECKS = ("pylint", "complexity", "security")


def load_toml(text: str) -> Dict[str, Any]:
    """Leer TOML; sin tomllib (Python < 3.11) usa un lector mínimo de secciones y escalares."""
    if tomllib is not None:
        return tomllib.loads(text)
    data: Dict[str, Any] = {}
    current = data
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip() if '"' not in raw else raw.strip()
        if not line:
            continue
        section = re.match(r"^\[([^\[\]]+)\]$", line)
        if section:
            current = data
            for part in section.group(1).split("."):
                current = current.setdefault(part.strip().strip('"'), {})
            continue
        if "=" in line:
            key, value = line.split("=", 1)
            value = value.strip()
            if re.fullmatch(r"-?\d+", value):
                parsed: Any = int(value)
            elif re.fullmatch(r"-?\d+\.\d*", value):
                parsed = float(value)
            elif value in ("true", "false"):
                parsed = value == "true"
            elif value.startswith('"'):
                parsed = value[1:].split('"', 1)[0]
            else:
                continue  # listas y tablas inline no se usan en los umbrales
            current[key.strip()] = parsed
    return data


def _dig(data: Dict[str, Any], *path: str) -> Any:
    for part in path:
        if not isinstance(data, dict) or part not in data:
            return None
        data = data[part]
    return data


def read_quality_thresholds(pyproject: Dict[str, Any], use_codeguard: bool) -> Tuple[Dict[str, Any], List[str]]:
    """Umbrales de la puerta desde pyproject.toml. Devuelve (umbrales, problemas)."""
    problems: List[str] = []
    if use_codeguard:
        pylint_min = _dig(pyproject, "tool", "codeguard", "min_pylint_score")
        cc_max = _dig(pyproject, "tool", "codeguard", "max_cyclomatic_complexity")
        mi_min = None
    else:
        pylint_min = _dig(pyproject, "tool", "pylint", "main", "fail-under")
        cc_max = _dig(pyproject, "tool", "claude-dev-kit", "quality-gates", "cc_max")
        mi_min = _dig(pyproject, "tool", "claude-dev-kit", "quality-gates", "mi_min")
        if pylint_min is None:
            problems.append("falta [tool.pylint.main] fail-under en pyproject.toml")
        if cc_max is None:
            problems.append("falta [tool.claude-dev-kit.quality-gates] cc_max en pyproject.toml")
    coverage_min = _dig(pyproject, "tool", "coverage", "report", "fail_under")
    if coverage_min is None:
        problems.append("falta [tool.coverage.report] fail_under en pyproject.toml")
    return {"pylint_min": pylint_min, "cc_max": cc_max, "mi_min": mi_min, "coverage_min": coverage_min}, problems


def parse_pylint_score(output: str) -> Optional[float]:
    """Nota global de pylint ('rated at 9.50/10'), o None si no aparece."""
    match = re.search(r"rated at (-?\d+(?:\.\d+)?)/10", output)
    return float(match.group(1)) if match else None


def parse_radon_cc(data: Dict[str, Any]) -> Tuple[int, float, List[str]]:
    """De `radon cc -j`: (CC máxima, CC promedio, detalle 'archivo:función CC')."""
    values: List[int] = []
    worst: List[Tuple[int, str]] = []
    for path, blocks in data.items():
        if not isinstance(blocks, list):
            continue
        for block in blocks:
            values.append(block["complexity"])
            worst.append((block["complexity"], f"{path}:{block['name']} CC={block['complexity']}"))
    if not values:
        return 0, 0.0, []
    worst.sort(reverse=True)
    return max(values), round(sum(values) / len(values), 2), [w[1] for w in worst]


def parse_radon_mi(data: Dict[str, Any]) -> Optional[float]:
    """Índice de mantenibilidad promedio de `radon mi -j`, o None si no hay archivos."""
    values = [v["mi"] for v in data.values() if isinstance(v, dict) and "mi" in v]
    return round(sum(values) / len(values), 2) if values else None


def coverage_for_files(cov: Dict[str, Any], files: List[str]) -> Tuple[Optional[float], List[str]]:
    """Cobertura combinada (líneas + ramas) de los archivos del plan en un coverage.json.

    Devuelve (porcentaje, archivos sin datos)."""
    covered = total = 0
    absent: List[str] = []
    measured = {k.replace("\\", "/"): v for k, v in cov.get("files", {}).items()}
    for rel in files:
        entry = measured.get(rel)
        if entry is None:
            absent.append(rel)
            continue
        summary = entry["summary"]
        covered += summary["covered_lines"] + summary.get("covered_branches", 0)
        total += summary["num_statements"] + summary.get("num_branches", 0)
    if total == 0:
        return (100.0 if not absent else None), absent
    return round(100.0 * covered / total, 2), absent


def evaluate_codeguard(data: Dict[str, Any]) -> Tuple[List[str], List[str], Dict[str, int], Dict[str, Any]]:
    """Clasificar el JSON de CodeGuard: (bloqueantes, advertencias, resumen, métricas).

    Bloquean los hallazgos `warning` o `error` de los checks Pylint, Complexity y Security (CodeGuard
    aplica ahí los umbrales del proyecto) y todo hallazgo de Security que mencione un secreto fijo
    (`hardcoded`), que CodeGuard clasifica como `info`. Un check que no pudo ejecutarse por falta de su
    herramienta (`... not installed`) bloquea si es uno de esos tres y, si no, queda como advertencia.
    El resto se informa. Las métricas salen del texto de los checks Pylint y Maintainability."""
    blocking: List[str] = []
    warnings: List[str] = []
    scores: List[float] = []
    indexes: List[float] = []
    for item in data.get("results", []):
        severity = str(item.get("severity", "")).lower()
        name = str(item.get("check", item.get("check_name", "")))
        message = str(item.get("message", ""))
        place = str(item.get("file", item.get("file_path", "?")))
        line = item.get("line", item.get("line_number"))
        if line is not None:
            place += f":{line}"
        text = f"{name} {place} — {message}"
        key = name.lower()
        if key == "pylint":
            found = re.search(r"Pylint score:\s*(-?\d+(?:\.\d+)?)/10", message)
            if found:
                scores.append(float(found.group(1)))
        elif key == "maintainability":
            found = re.search(r"Maintainability index:\s*(\d+(?:\.\d+)?)", message)
            if found:
                indexes.append(float(found.group(1)))
        is_gate_check = key in CODEGUARD_BLOCKING_CHECKS
        missing_tool = "not installed" in message.lower()
        secret = key == "security" and "hardcoded" in message.lower()
        if is_gate_check and (severity in ("warning", "warn", "error") or secret):
            blocking.append(text)
        elif severity in ("warning", "warn") or (severity == "error" and missing_tool):
            warnings.append(text)
        elif severity == "error":
            blocking.append(text)
    summary = data.get("summary", {})
    for skipped in summary.get("checks_skipped", []):
        if str(skipped).lower() in CODEGUARD_BLOCKING_CHECKS:
            blocking.append(f"{skipped} — check omitido por CodeGuard")
        else:
            warnings.append(f"{skipped} — check omitido por CodeGuard")
    extracted: Dict[str, Any] = {}
    if scores:
        extracted["pylint"] = min(scores)
    if indexes:
        extracted["mi_promedio"] = round(sum(indexes) / len(indexes), 2)
    return blocking, warnings, {
        "errors": summary.get("errors", 0),
        "warnings": summary.get("warnings", 0),
        "info": summary.get("infos", summary.get("info", 0)),
    }, extracted


def parse_json_output(output: str) -> Optional[Dict[str, Any]]:
    """Extraer el primer objeto JSON de una salida que puede traer texto alrededor."""
    start = output.find("{")
    if start == -1:
        return None
    try:
        return json.loads(output[start:output.rfind("}") + 1])
    except ValueError:
        return None


def parse_exceptions(items: List[str]) -> Dict[str, str]:
    """'cobertura=motivo' → {'cobertura': 'motivo'}. Métricas válidas: QUALITY_METRICS."""
    result: Dict[str, str] = {}
    for item in items:
        metric, sep, reason = item.partition("=")
        metric, reason = metric.strip().lower(), reason.strip()
        if not sep or metric not in QUALITY_METRICS or not reason:
            raise ValueError(f"excepción inválida {item!r}: use METRICA=motivo con METRICA en {', '.join(QUALITY_METRICS)}")
        result[metric] = reason
    return result


def decide_quality(failures: Dict[str, List[str]], exceptions: Dict[str, str]) -> Tuple[str, List[str]]:
    """Estado final: (APROBADO|RECHAZADO, excepciones usadas). Una excepción solo cubre su métrica."""
    pending = [m for m, details in failures.items() if details and m not in exceptions]
    used = [f"{m}: {exceptions[m]}" for m, details in failures.items() if details and m in exceptions]
    return ("RECHAZADO" if pending else "APROBADO"), used


def _run(cmd: List[str], cwd: Path) -> Tuple[int, str]:
    """Ejecutar una herramienta y devolver (código, stdout+stderr). Aislado para poder simularlo en tests."""
    try:
        done = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=900)
    except FileNotFoundError as exc:
        return 127, str(exc)
    return done.returncode, done.stdout + done.stderr


def run_quality_check(target: Path, us_id: str, exceptions: List[str] = None) -> int:
    """Puerta de calidad de la Fase 7 sobre los archivos del plan. Escribe el informe JSON."""
    print(f"\n{Colors.BOLD}Calidad de código de {us_id}{Colors.NC}\n")
    try:
        accepted = parse_exceptions(exceptions or [])
    except ValueError as exc:
        _line("error", str(exc))
        return 1
    plan = target / "docs" / "plans" / f"{us_id}-plan.md"
    context = target / "docs" / "plans" / f"{us_id}-context.md"
    pyproject = target / "pyproject.toml"
    for path in (plan, context, pyproject):
        if not path.exists():
            _line("error", str(path), "no existe")
            return 1
    try:
        wants_codeguard = bool(parse_frontmatter(context.read_text(encoding="utf-8")).get("codeguard"))
    except ValueError as exc:
        _line("error", str(context), str(exc))
        return 1
    files = [f for f in plan_python_files(plan.read_text(encoding="utf-8"))
             if not f.startswith("tests/") and not Path(f).name.startswith("test_")]
    if not files:
        _line("error", plan.name, "el plan no lista archivos .py de producción")
        return 1
    absent = [f for f in files if not (target / f).exists()]
    for rel in absent:
        _line("error", rel, "listado en el plan pero no existe")
    if absent:
        return 1

    fallback = None
    use_codeguard = wants_codeguard
    if wants_codeguard and shutil.which("codeguard") is None:
        use_codeguard, fallback = False, "codeguard: true en el contexto pero el ejecutable no está disponible"
        _line("warn", "CodeGuard", fallback + "; se usan pylint y radon")
    config = load_toml(pyproject.read_text(encoding="utf-8"))
    thresholds, problems = read_quality_thresholds(config, use_codeguard)
    for problem in problems:
        _line("error", problem, "ejecutar la Fase 0 §3 o corregir pyproject.toml")
    if problems:
        return 1

    metrics: Dict[str, Any] = {}
    failures: Dict[str, List[str]] = {m: [] for m in QUALITY_METRICS}
    warnings: List[str] = []
    tool = "codeguard" if use_codeguard else "metricas"

    if use_codeguard:
        code, out = _run(["codeguard", "--format", "json", "--analysis-type", "full", *files], target)
        data = parse_json_output(out)
        if data is None:
            _line("error", "codeguard", f"no devolvió JSON (código {code})")
            return 1
        blocking, warnings, summary, extracted = evaluate_codeguard(data)
        metrics["codeguard"] = summary
        metrics.update(extracted)
        # CodeGuard no informa el valor de la CC: se mide aparte, solo para el informe
        _, cc_out = _run([sys.executable, "-m", "radon", "cc", "-j", *files], target)
        cc_data = parse_json_output(cc_out)
        if cc_data is not None:
            metrics["cc_max"], metrics["cc_promedio"], _ = parse_radon_cc(cc_data)
        failures["codeguard"] = blocking
        _line("error" if blocking else "ok", "CodeGuard",
              f"{len(blocking)} bloqueante(s), {len(warnings)} advertencia(s)")
        for item in blocking:
            _line("error", item)
    else:
        code, out = _run([sys.executable, "-m", "pylint", "--score=y", *files], target)
        score = parse_pylint_score(out)
        if score is None:
            _line("error", "pylint", f"no se pudo leer la nota (código {code}): {out.strip()[-200:]}")
            return 1
        metrics["pylint"] = score
        if score < thresholds["pylint_min"]:
            failures["pylint"].append(f"nota {score} < {thresholds['pylint_min']}")
        _line("error" if failures["pylint"] else "ok", "pylint", f"{score}/10 (mínimo {thresholds['pylint_min']})")

        code, out = _run([sys.executable, "-m", "radon", "cc", "-j", *files], target)
        cc_data = parse_json_output(out)
        if cc_data is None:
            _line("error", "radon cc", f"no devolvió JSON (código {code})")
            return 1
        cc_max, cc_avg, detail = parse_radon_cc(cc_data)
        metrics["cc_max"], metrics["cc_promedio"] = cc_max, cc_avg
        over = [d for d in detail if int(d.rsplit("=", 1)[1]) > thresholds["cc_max"]]
        failures["cc"] = [f"{d} > {thresholds['cc_max']}" for d in over]
        _line("error" if over else "ok", "complejidad ciclomática", f"máx {cc_max} (límite {thresholds['cc_max']})")
        for item in failures["cc"]:
            _line("error", item)

        if thresholds["mi_min"] is not None:
            code, out = _run([sys.executable, "-m", "radon", "mi", "-j", *files], target)
            mi_data = parse_json_output(out)
            mi = parse_radon_mi(mi_data) if mi_data is not None else None
            if mi is None:
                _line("error", "radon mi", f"no devolvió datos (código {code})")
                return 1
            metrics["mi_promedio"] = mi
            if mi < thresholds["mi_min"]:
                failures["mi"].append(f"MI {mi} < {thresholds['mi_min']}")
            _line("error" if failures["mi"] else "ok", "mantenibilidad", f"{mi} (mínimo {thresholds['mi_min']})")

    with tempfile.TemporaryDirectory() as tmp:
        cov_path = Path(tmp) / "coverage.json"
        code, out = _run([sys.executable, "-m", "pytest", "-q", "--cov=.", "--cov-branch",
                          f"--cov-report=json:{cov_path}", "--cov-fail-under=0"], target)
        if not cov_path.exists():
            _line("error", "cobertura", f"pytest no generó coverage.json (código {code}): {out.strip()[-200:]}")
            return 1
        coverage, no_data = coverage_for_files(json.loads(cov_path.read_text(encoding="utf-8")), files)
    if coverage is None:
        _line("error", "cobertura", "sin datos para los archivos del plan: " + ", ".join(no_data))
        return 1
    metrics["coverage"] = coverage
    for rel in no_data:
        _line("warn", rel, "sin datos de cobertura (ningún test lo importa)")
        failures["cobertura"].append(f"{rel} sin datos de cobertura")
    if coverage < thresholds["coverage_min"]:
        failures["cobertura"].append(f"cobertura {coverage}% < {thresholds['coverage_min']}%")
    _line("error" if failures["cobertura"] else "ok", "cobertura (líneas y ramas)",
          f"{coverage}% (mínimo {thresholds['coverage_min']}%)")

    state, used = decide_quality(failures, accepted)
    for item in used:
        _line("warn", "excepción aceptada", item)
    report = {
        "us_id": us_id,
        "fecha": date.today().isoformat(),
        "herramienta": tool,
        "fallback": fallback,
        "archivos": files,
        "metricas": metrics,
        "umbrales": thresholds,
        "hallazgos": {m: d for m, d in failures.items() if d},
        "advertencias": warnings,
        "excepciones": used,
        "estado": state,
        "observaciones": "; ".join(used),
    }
    out_dir = target / "quality" / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    report_path = out_dir / f"{us_id}-quality.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _line("ok", str(report_path.relative_to(target)), f"estado {state}")
    if state == "RECHAZADO":
        print(f"\n{Colors.RED}Puerta de calidad RECHAZADA.{Colors.NC}")
        return 1
    return 0


# --- Documentación de la US (Fase 8) -----------------------------------------

def missing_docstrings(source: str) -> List[str]:
    """Elementos públicos sin docstring: módulo, clases, funciones y métodos (sin `_` inicial).

    Devuelve 'nombre (línea N)'; las funciones anidadas y los métodos mágicos no se exigen."""
    tree = ast.parse(source)
    missing: List[str] = []
    if tree.body and not ast.get_docstring(tree):
        missing.append("módulo (línea 1)")

    def visit(body: list, prefix: str) -> None:
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if not node.name.startswith("_"):
                    if not ast.get_docstring(node):
                        missing.append(f"{prefix}{node.name} (línea {node.lineno})")
                    if isinstance(node, ast.ClassDef):
                        visit(node.body, f"{prefix}{node.name}.")

    visit(tree.body, "")
    return missing


def changelog_mentions(text: str, us_id: str) -> bool:
    """True si el CHANGELOG nombra la US (como palabra completa: US-4 no cuenta como US-42)."""
    return re.search(rf"(?<![\w-]){re.escape(us_id)}(?![\w-])", text) is not None


def run_docs_check(target: Path, us_id: str) -> int:
    """Fase 8: docstrings públicos en los archivos del plan y entrada de la US en CHANGELOG.md."""
    print(f"\n{Colors.BOLD}Documentación de {us_id}{Colors.NC}\n")
    plan = target / "docs" / "plans" / f"{us_id}-plan.md"
    if not plan.exists():
        _line("error", str(plan), "no existe")
        return 1
    files = [f for f in plan_python_files(plan.read_text(encoding="utf-8"))
             if not f.startswith("tests/") and not Path(f).name.startswith("test_")]
    if not files:
        _line("error", plan.name, "el plan no lista archivos .py de producción")
        return 1
    problems = 0
    for rel in files:
        path = target / rel
        if not path.exists():
            _line("error", rel, "listado en el plan pero no existe")
            problems += 1
            continue
        try:
            missing = missing_docstrings(path.read_text(encoding="utf-8"))
        except SyntaxError as exc:
            _line("error", rel, f"no se puede analizar: {exc}")
            problems += 1
            continue
        if missing:
            for item in missing:
                _line("error", f"{rel}: {item}", "sin docstring")
            problems += len(missing)
        else:
            _line("ok", rel, "docstrings completos")
    changelog = target / "CHANGELOG.md"
    if not changelog.exists():
        _line("error", "CHANGELOG.md", "no existe")
        problems += 1
    elif not changelog_mentions(changelog.read_text(encoding="utf-8"), us_id):
        _line("error", "CHANGELOG.md", f"sin entrada para {us_id}")
        problems += 1
    else:
        _line("ok", "CHANGELOG.md", f"entrada de {us_id} presente")
    if problems:
        print(f"\n{Colors.RED}{problems} problema(s).{Colors.NC}")
        return 1
    return 0


# --- Reporte final de la US (Fase 9) ------------------------------------------

REPORT_TEMPLATE = Path("templates") / "reporting" / "implementation-report.md"
AGENT_MARKER_RE = re.compile(r"<!--\s*AGENTE\b")
TASK_LINE_RE = re.compile(r"^- \[([ xX])\] T(\d+) — (.+?)\s*$")


def plan_tasks(text: str) -> List[Dict[str, Any]]:
    """Tareas del plan: número, nombre, si están hechas, archivos y criterios que cubren."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    tasks: List[Dict[str, Any]] = []
    contract_indent = None
    for raw in text.splitlines():
        head = TASK_LINE_RE.match(raw)
        if head:
            tasks.append({"n": int(head.group(2)), "name": head.group(3), "done": head.group(1) != " ",
                          "files": [], "covers": []})
            contract_indent = None
            continue
        if not tasks:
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
        covers = COVERS_RE.match(raw)
        if covers:
            tasks[-1]["covers"] = [f"AC{n}" for n in re.findall(r"AC(\d+)", covers.group(1))]
            continue
        file_item = FILE_ITEM_RE.match(raw)
        if file_item:
            tasks[-1]["files"].append(file_item.group(1).strip())
    return tasks


def format_duration(seconds: int) -> str:
    """Duración legible: '45 s', '12 min' o '1 h 05 min'."""
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds} s"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} min"
    return f"{minutes // 60} h {minutes % 60:02d} min"


def render_components(tasks: List[Dict[str, Any]]) -> str:
    """Lista de componentes con sus archivos y los criterios que cubren."""
    lines = []
    for task in tasks:
        mark = "✅" if task["done"] else "⬜"
        files = ", ".join(f"`{f}`" for f in task["files"]) or "—"
        covers = ", ".join(task["covers"]) or "—"
        lines.append(f"- {mark} **T{task['n']} — {task['name']}**: {files} (cubre {covers})")
    return "\n".join(lines)


def bdd_test_name(scenario: str) -> str:
    """Nombre del test que pytest-bdd genera con `scenarios()` a partir del título del escenario."""
    name = re.sub(r"\W", "", scenario.replace(" ", "_"))
    return "test_" + re.sub(r"^\d+_*", "", name).lower()


def bdd_scenario_results(feature_text: str, junit_text: Optional[str]) -> List[Tuple[int, str, Optional[str]]]:
    """Resultado de cada escenario del .feature: [(criterio, nombre, 'pasa' | 'saltado' | 'falla' | None)].

    Cada escenario se busca en el JUnit por el nombre que le da pytest-bdd; los ejemplos de un
    Scenario Outline cuentan como un escenario, con el peor de sus resultados. Si el test tiene otro
    nombre (escrito a mano), se usa el peor de los tests del criterio que quedaron sin asignar. None
    significa que no hay resultado.
    """
    import xml.etree.ElementTree as ET

    order = ("pasa", "saltado", "falla")
    cases: Dict[str, List[str]] = {}
    for case in ET.fromstring(junit_text).iter("testcase") if junit_text else ():
        if not BDD_TEST_RE.match(case.get("name", "")):
            continue
        if case.find("failure") is not None or case.find("error") is not None:
            status = "falla"
        elif case.find("skipped") is not None:
            status = "saltado"
        else:
            status = "pasa"
        cases.setdefault(case.get("name", "").split("[")[0], []).append(status)

    results: List[Tuple[int, str, Optional[str]]] = []
    unmatched: Dict[int, List[int]] = {}
    for raw in feature_text.splitlines():
        scenario = SCENARIO_RE.match(raw.strip())
        title = scenario.group(1).strip() if scenario else ""
        ac = re.match(r"^AC(\d+)\s+[—–-]\s+(.*)$", title)
        if not ac:
            continue
        found = cases.pop(bdd_test_name(title), None)
        if found is None:
            unmatched.setdefault(int(ac.group(1)), []).append(len(results))
        results.append((int(ac.group(1)), ac.group(2).strip(), max(found, key=order.index) if found else None))

    for number, positions in unmatched.items():
        spare = [statuses for name, statuses in cases.items() if int(BDD_TEST_RE.match(name).group(1)) == number]
        if len(spare) < len(positions):
            continue
        worst = max((status for statuses in spare for status in statuses), key=order.index)
        for position in positions:
            results[position] = (number, results[position][1], worst)
    return results


def render_criteria(feature_text: Optional[str], junit_text: Optional[str], manual: List[int]) -> str:
    """Tabla con una fila por escenario. Sin BDD (feature None) lo dice explícitamente."""
    if feature_text is None:
        return "La US no incluye escenarios BDD (`bdd: false` en el contexto)."
    results = bdd_scenario_results(feature_text, junit_text)
    declared = {ac for ac, _, _ in results}
    results += [(ac, "(verificación manual)", None) for ac in manual if ac not in declared]
    labels = {"pasa": "✅ pasa", "falla": "❌ falla", "saltado": "⚠️ saltado"}
    rows = ["| Criterio | Escenario | Resultado |", "|---|---|---|"]
    for ac, name, status in sorted(results, key=lambda row: row[0]):
        if status is None and ac in manual:
            result = "verificación manual (confirmada por el usuario en la Fase 6)"
        else:
            result = labels.get(status or "", "sin resultado")
        rows.append(f"| AC{ac} | {name} | {result} |")
    return "\n".join(rows)


def render_tests(counts: Dict[str, Optional[int]]) -> str:
    """Tabla de cantidad de tests por tipo (None → no disponible)."""
    rows = ["| Tipo | Cantidad |", "|---|---|"]
    for label, key in (("Unitarios", "unit"), ("Integración", "integration"), ("Escenarios BDD", "bdd")):
        value = counts.get(key)
        rows.append(f"| {label} | {'—' if value is None else value} |")
    return "\n".join(rows)


def render_quality(quality: Dict[str, Any]) -> str:
    """Sección de calidad desde quality.json: herramienta, métricas contra umbrales, excepciones."""
    metrics = quality.get("metricas", {})
    limits = quality.get("umbrales", {})

    def cell(value: Any, suffix: str = "") -> str:
        return "N/A" if value is None else f"{value}{suffix}"

    tool = quality.get("herramienta", "?")
    lines = [f"**Herramienta:** {tool}" + (f" (alternativa: {quality['fallback']})" if quality.get("fallback") else ""),
             f"**Estado:** {quality.get('estado', '?')}", "",
             "| Métrica | Valor | Umbral |", "|---|---|---|",
             f"| Pylint | {cell(metrics.get('pylint'), '/10')} | ≥ {cell(limits.get('pylint_min'))} |",
             f"| Complejidad ciclomática (máx. por función) | {cell(metrics.get('cc_max'))} | ≤ {cell(limits.get('cc_max'))} |",
             f"| Índice de mantenibilidad | {cell(metrics.get('mi_promedio'))} | "
             + ("N/A (sin umbral)" if limits.get("mi_min") is None else f"≥ {limits['mi_min']}") + " |",
             f"| Cobertura (líneas y ramas) | {cell(metrics.get('coverage'), '%')} | ≥ {cell(limits.get('coverage_min'), '%')} |"]
    guard = metrics.get("codeguard")
    if guard:
        lines += ["", f"CodeGuard: {guard.get('errors', 0)} error(es), {guard.get('warnings', 0)} advertencia(s), "
                      f"{guard.get('info', 0)} informativo(s)."]
    if quality.get("excepciones"):
        lines += ["", "**Excepciones aceptadas por el usuario:**"] + [f"- {e}" for e in quality["excepciones"]]
    return "\n".join(lines)


def render_times(tracking: Optional[Dict[str, Any]]) -> Tuple[str, str]:
    """(tiempo efectivo total, tabla por fase) desde el JSON de tracking; sin tracking, aviso."""
    if not tracking:
        return "no disponible", "Tracking no disponible: sin datos de tiempo."
    total = format_duration(tracking.get("timeline", {}).get("effective_seconds", 0))
    rows = ["| Fase | Nombre | Duración |", "|---|---|---|"]
    for phase in tracking.get("phases", []):
        rows.append(f"| {phase.get('phase_number')} | {phase.get('phase_name', '')} | "
                    f"{format_duration(phase.get('elapsed_seconds', 0))} |")
    rows.append("")
    rows.append("Tiempo efectivo (descuenta pausas) hasta la generación del reporte; la Fase 9 sigue abierta.")
    return total, "\n".join(rows)


def count_collected(target: Path, path: str) -> Optional[int]:
    """Cantidad de tests que pytest recolecta en `path`, o None si la carpeta no existe."""
    if not (target / path).exists():
        return None
    _, out = _run([sys.executable, "-m", "pytest", "--collect-only", "-q", path], target)
    return sum(1 for line in out.splitlines() if "::" in line)


def manual_criteria(design_text: str) -> List[int]:
    """Números de los criterios listados bajo '## Verificación manual' de test-design.md."""
    match = re.search(r"^## Verificación manual\s*$(.*?)(?=^## |\Z)", design_text, re.DOTALL | re.MULTILINE)
    return sorted({int(n) for n in re.findall(r"\bAC(\d+)\b", match.group(1))}) if match else []


def locate_report_template(target: Path) -> Optional[Path]:
    """Plantilla instalada en .claude/ del proyecto o, si no, la del propio kit."""
    for candidate in (target / ".claude" / REPORT_TEMPLATE, Path(__file__).resolve().parent.parent / REPORT_TEMPLATE):
        if candidate.exists():
            return candidate
    return None


def run_report(target: Path, us_id: str) -> int:
    """Generar docs/reports/{us_id}-report.md con los hechos de la US; las secciones del agente quedan marcadas."""
    print(f"\n{Colors.BOLD}Reporte final de {us_id}{Colors.NC}\n")
    plans = target / "docs" / "plans"
    context_path, plan_path = plans / f"{us_id}-context.md", plans / f"{us_id}-plan.md"
    quality_path = target / "quality" / "reports" / f"{us_id}-quality.json"
    for path in (context_path, plan_path, quality_path):
        if not path.exists():
            _line("error", str(path), "no existe")
            return 1
    output = target / "docs" / "reports" / f"{us_id}-report.md"
    if output.exists():
        _line("error", str(output), "ya existe: borralo si querés regenerarlo")
        return 1
    template_path = locate_report_template(target)
    if template_path is None:
        _line("error", str(REPORT_TEMPLATE), "no se encontró la plantilla del reporte")
        return 1
    try:
        context = parse_frontmatter(context_path.read_text(encoding="utf-8"))
        quality = json.loads(quality_path.read_text(encoding="utf-8"))
    except ValueError as exc:
        _line("error", "entrada inválida", str(exc))
        return 1
    if quality.get("estado") != "APROBADO":
        _line("error", quality_path.name, f"estado {quality.get('estado')}: la puerta de calidad no está aprobada")
        return 1

    tasks = plan_tasks(plan_path.read_text(encoding="utf-8"))
    design_path = plans / f"{us_id}-test-design.md"
    manual = manual_criteria(design_path.read_text(encoding="utf-8")) if design_path.exists() else []
    feature_text = junit_text = None
    bdd_count: Optional[int] = None
    if context.get("bdd"):
        features = sorted((target / "tests" / "features").glob(f"{us_id}-*.feature"))
        junit = target / "reports" / "bdd-results.xml"
        if len(features) != 1 or not junit.exists():
            _line("error", "BDD", "faltan el .feature o reports/bdd-results.xml (Fase 6)")
            return 1
        feature_text = features[0].read_text(encoding="utf-8")
        junit_text = junit.read_text(encoding="utf-8")
        bdd_count = sum(1 for _, _, status in bdd_scenario_results(feature_text, junit_text) if status == "pasa")
    counts = {"unit": count_collected(target, "tests/unit"), "integration": count_collected(target, "tests/integration"),
              "bdd": bdd_count}
    tracking_path = target / ".claude" / "tracking" / f"{us_id}-tracking.json"
    tracking = json.loads(tracking_path.read_text(encoding="utf-8")) if tracking_path.exists() else None
    active_time, times = render_times(tracking)

    text = re.sub(r"<!--(?!\s*AGENTE).*?-->", "", template_path.read_text(encoding="utf-8"), flags=re.DOTALL)
    values = {
        "US_ID": us_id, "US_TITLE": str(context.get("us_title", "")), "PROFILE": str(context.get("profile", "")),
        "PRIORITY": str(context.get("us_priority", "")), "POINTS": str(context.get("us_points", "")),
        "REPORT_DATE": date.today().isoformat(), "ACTIVE_TIME": active_time,
        "COMPONENTS": render_components(tasks), "CRITERIA": render_criteria(feature_text, junit_text, manual),
        "TESTS": render_tests(counts), "QUALITY": render_quality(quality), "TIMES": times,
    }
    for key, value in values.items():
        text = text.replace("{" + key + "}", value)
    output.parent.mkdir(parents=True, exist_ok=True)
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    output.write_text(text, encoding="utf-8")
    pending = len(AGENT_MARKER_RE.findall(text))
    _line("ok", str(output.relative_to(target)), f"generado; {pending} sección(es) para completar por el agente")
    return 0


def run_report_check(target: Path, us_id: str) -> int:
    """Verificar que el reporte existe y no quedaron secciones del agente ni variables sin reemplazar."""
    print(f"\n{Colors.BOLD}Verificación del reporte de {us_id}{Colors.NC}\n")
    output = target / "docs" / "reports" / f"{us_id}-report.md"
    if not output.exists():
        _line("error", str(output), "no existe")
        return 1
    text = output.read_text(encoding="utf-8")
    problems = []
    pending = len(AGENT_MARKER_RE.findall(text))
    if pending:
        problems.append(f"{pending} sección(es) del agente sin completar")
    leftovers = sorted(set(re.findall(r"\{[A-Z][A-Z_]+\}", text)))
    if leftovers:
        problems.append("variables sin reemplazar: " + ", ".join(leftovers))
    for problem in problems:
        _line("error", problem)
    if problems:
        print(f"\n{Colors.RED}{len(problems)} problema(s) en {output.name}.{Colors.NC}")
        return 1
    _line("ok", output.name, "reporte completo")
    return 0


# =============================================================================
# FUNCIÓN PRINCIPAL
# =============================================================================

PROFILE_GATE_KEYS = {
    "pylint": "min_score",
    "cyclomatic_complexity": "max_per_function",
    "maintainability_index": "min_score",
    "coverage": "min_percent",
}


def _base_dir_of(path_template: str) -> str:
    """Directorio fijo de una ruta con placeholders: 'src/{bc}/' -> 'src'."""
    fixed = path_template.replace("\\", "/")
    if "{" in fixed:
        fixed = fixed.split("{", 1)[0].rsplit("/", 1)[0] if "/" in fixed.split("{", 1)[0] else ""
    return fixed.strip("/")


def profile_problems(target: Path, name: str) -> Tuple[List[str], List[str]]:
    """Revisar un perfil de customizations/. Returns (errores, avisos)."""
    errors: List[str] = []
    warnings: List[str] = []
    path = target / PROFILES_DIR / f"{name}.json"
    if not path.exists():
        return [f"no existe {path}"], warnings
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"JSON inválido: {exc}"], warnings
    if not isinstance(data, dict):
        return ["el perfil debe ser un objeto JSON"], warnings

    meta = data.get("profile_metadata")
    if not isinstance(meta, dict) or meta.get("name") != name:
        errors.append(f"profile_metadata.name debe ser '{name}'")

    structure = data.get("component_structure")
    if not isinstance(structure, dict) or not structure:
        errors.append("falta component_structure (rutas y archivos de cada tipo de componente)")
    else:
        for key, entry in structure.items():
            base = entry.get("base_path") if isinstance(entry, dict) else None
            if not isinstance(base, str):
                errors.append(f"component_structure.{key} no define base_path")
            elif _base_dir_of(base) and not (target / _base_dir_of(base)).exists():
                warnings.append(f"component_structure.{key}: {_base_dir_of(base)}/ no existe todavía en el proyecto")

    tfc = data.get("test_framework_config")
    if not isinstance(tfc, dict) or not tfc.get("runner"):
        errors.append("falta test_framework_config.runner")
    elif not isinstance(tfc.get("markers"), dict) or not tfc["markers"]:
        warnings.append("test_framework_config.markers vacío: la Fase 0 no registrará marcadores")

    gates = data.get("quality_gates", {})
    if not isinstance(gates, dict):
        errors.append("quality_gates debe ser un objeto")
    else:
        for gate, value in gates.items():
            if gate.startswith("_"):
                continue
            key = PROFILE_GATE_KEYS.get(gate)
            if key is None:
                warnings.append(f"quality_gates.{gate}: métrica desconocida (se ignora)")
            elif not isinstance(value, dict) or isinstance(value.get(key), bool) \
                    or not isinstance(value.get(key), (int, float)):
                errors.append(f"quality_gates.{gate}.{key} debe ser un número")

    guide = data.get("design_guide")
    if not isinstance(guide, str) or not guide:
        errors.append("falta design_guide (guía de diseño del perfil)")
    elif not (target / PROFILES_DIR.parent / guide).exists():
        errors.append(f"design_guide no existe: {guide}")

    architecture = data.get("variables", {}).get("architecture_pattern", {})
    if not isinstance(architecture, dict) or not architecture.get("default"):
        warnings.append("variables.architecture_pattern.default no definido: se usa el de config.json base")

    config_path = target / ".claude" / "config.json"
    if not config_path.exists():
        warnings.append(".claude/config.json no existe: /implement-us no sabrá qué perfil usar")
    else:
        try:
            active = json.loads(config_path.read_text(encoding="utf-8")).get("profile")
        except json.JSONDecodeError:
            active = None
        if active != name:
            errors.append(f".claude/config.json apunta a '{active}', no a '{name}'")

    body = {k: v for k, v in data.items() if k != "profile_metadata" and not k.startswith("_")}
    for other in sorted((target / PROFILES_DIR).glob("*.json")):
        if other.stem == name:
            continue
        try:
            other_data = json.loads(other.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        other_body = {k: v for k, v in other_data.items() if k != "profile_metadata" and not k.startswith("_")}
        if other_body == body:
            warnings.append(f"idéntico a {other.stem}: no se adaptó nada")
            break
    return errors, warnings


def run_profile_check(target: Path, name: str) -> int:
    """Validar un perfil de customizations/ y su guía. Returns 0 si no hay errores."""
    print(f"\n{Colors.BOLD}Perfil {name}{Colors.NC}\n")
    errors, warnings = profile_problems(target, name)
    for problem in errors:
        _line("error", problem)
    for problem in warnings:
        _line("warn", problem)
    if not errors:
        _line("ok", f"Perfil {name}", "válido" if not warnings else "válido, con avisos")
    return 1 if errors else 0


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
        help='Con --tools: perfil a usar (default: clave "profile" de .claude/config.json). '
             'Solo: validar ese perfil de customizations/ y su guía (/adapt-project)'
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
        help='Con --edges: exigir una fila por arista en la sección "## Integración" de <US_ID>-test-design.md. '
             'Con --report: verificar que el reporte está completo'
    )

    parser.add_argument(
        '--quality',
        metavar='US_ID',
        default=None,
        help='Puerta de calidad de código sobre los archivos de docs/plans/<US_ID>-plan.md (Fase 7)'
    )

    parser.add_argument(
        '--accept',
        action='append',
        default=[],
        metavar='METRICA=MOTIVO',
        help='Con --quality: excepción aceptada por el usuario (pylint, cc, mi, cobertura, codeguard). Repetible'
    )

    parser.add_argument(
        '--docs',
        metavar='US_ID',
        default=None,
        help='Docstrings públicos de los archivos de <US_ID>-plan.md y entrada de la US en CHANGELOG.md (Fase 8)'
    )

    parser.add_argument(
        '--report',
        metavar='US_ID',
        default=None,
        help='Generar docs/reports/<US_ID>-report.md con los hechos de la US; con --check, verificar que está completo (Fase 9)'
    )

    args = parser.parse_args()

    # Deshabilitar colores si se solicita
    if args.no_color:
        Colors.disable()

    # Modos del pipeline /implement-us: reemplazan la validación de instalación
    if args.tools or args.context or args.feature or args.plan or args.edges or args.bdd_results or args.quality or args.docs or args.report \
            or (args.profile and not args.tools):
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
        if args.quality:
            exit_codes.append(run_quality_check(args.target, args.quality, args.accept))
        if args.docs:
            exit_codes.append(run_docs_check(args.target, args.docs))
        if args.profile and not args.tools:
            exit_codes.append(run_profile_check(args.target, args.profile))
        if args.report:
            exit_codes.append(run_report_check(args.target, args.report) if args.check
                              else run_report(args.target, args.report))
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
