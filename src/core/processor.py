"""
Texture processing logic.
Single Responsibility: Process texture inputs into combined RGBA output.
"""

from typing import List, Optional, Protocol
from PIL import Image
import numpy as np


class ITextureInput(Protocol):
    """Protocol defining the interface for texture inputs."""
    
    def get_file_path(self) -> Optional[str]: ...
    def get_channel(self) -> str: ...
    def is_inverted(self) -> bool: ...
    def has_file(self) -> bool: ...


class TextureProcessor:
    """Processes texture inputs into a combined RGBA image."""
    
    @staticmethod
    def process_inputs(inputs: List[ITextureInput]) -> Optional[Image.Image]:
        valid_inputs = [inp for inp in inputs if inp.has_file()]
        if not valid_inputs:
            return None
        
        target_size = TextureProcessor._determine_target_size(valid_inputs)
        channels = TextureProcessor._initialize_channels(target_size)
        
        for inp in valid_inputs:
            array = TextureProcessor._load_and_process_texture(
                inp.get_file_path(),
                target_size,
                inp.is_inverted()
            )
            channels[inp.get_channel()] = array
        
        return TextureProcessor._combine_channels(channels)
    
    @staticmethod
    def _determine_target_size(inputs: List[ITextureInput]) -> tuple:
        max_width = 0
        max_height = 0
        
        for inp in inputs:
            img = Image.open(inp.get_file_path())
            max_width = max(max_width, img.width)
            max_height = max(max_height, img.height)
        
        return (max_width, max_height)
    
    @staticmethod
    def _initialize_channels(size: tuple) -> dict:
        width, height = size
        array_shape = (height, width)
        
        return {
            'Red': np.zeros(array_shape, dtype=np.uint8),
            'Green': np.zeros(array_shape, dtype=np.uint8),
            'Blue': np.zeros(array_shape, dtype=np.uint8),
            'Alpha': np.full(array_shape, 255, dtype=np.uint8)
        }
    
    @staticmethod
    def _load_and_process_texture(file_path: str, target_size: tuple, invert: bool) -> np.ndarray:
        img = Image.open(file_path).convert('L')
        img = img.resize(target_size, Image.Resampling.LANCZOS)
        array = np.array(img, dtype=np.float32)
        
        if invert:
            array = 255 - array
        
        return array.astype(np.uint8)
    
    @staticmethod
    def _combine_channels(channels: dict) -> Image.Image:
        rgba_array = np.stack([
            channels['Red'],
            channels['Green'],
            channels['Blue'],
            channels['Alpha']
        ], axis=2).astype(np.uint8)
        
        return Image.fromarray(rgba_array, 'RGBA')
