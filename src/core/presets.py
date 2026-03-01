"""
Preset configurations.
Single Responsibility: Define preset channel configurations.
"""

from typing import List
from dataclasses import dataclass


@dataclass
class PresetInput:
    """Configuration for a single preset input."""
    label: str
    channel: str


class Preset:
    """Base class for preset configurations."""
    
    name: str = "Base Preset"
    description: str = ""
    
    @classmethod
    def get_inputs(cls) -> List[PresetInput]:
        raise NotImplementedError("Subclasses must implement get_inputs()")


class UnityPreset(Preset):
    """Unity HDRP/URP preset configuration."""
    
    name = "Unity HDRP/URP"
    description = "Metallic (R), Occlusion (G), Detail Mask (B), Smoothness (A)"
    
    @classmethod
    def get_inputs(cls) -> List[PresetInput]:
        return [
            PresetInput("Metallic", "Red"),
            PresetInput("Occlusion (AO)", "Green"),
            PresetInput("Detail Mask", "Blue"),
            PresetInput("Smoothness", "Alpha")
        ]


AVAILABLE_PRESETS = [
    UnityPreset,
]
