"""Nexora resume component: raw resume -> structured candidate profile."""
from .profile_builder import build_profile  # noqa: F401

__version__ = "1.2.0+web.1"  # = v1.2.0 rules; adds NEXORA_RESUME_DATA path + build_profile(reference_date=...), no rule change
