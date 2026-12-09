"""agent-ready: Static CI/CD and live-URL AI-agent discovery scanner."""

from __future__ import annotations

from .models import PillarResult, PillarSpec, ScanReport, compute_grade
from .pillars import PILLAR_BY_ID, PILLAR_SPECS
from .remediation import generate_remediation_prompt, scaffold_well_known
from .rust_core import PayloadMetrics, inspect_payload, inspect_payload_py
from .scanner import scan_bundle, scan_directory, scan_url, validate_public_url

__version__ = "1.0.0"

__all__ = [
    "PILLAR_BY_ID",
    "PILLAR_SPECS",
    "PayloadMetrics",
    "PillarResult",
    "PillarSpec",
    "ScanReport",
    "__version__",
    "compute_grade",
    "generate_remediation_prompt",
    "inspect_payload",
    "inspect_payload_py",
    "scaffold_well_known",
    "scan_bundle",
    "scan_directory",
    "scan_url",
    "validate_public_url",
]
