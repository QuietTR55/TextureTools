# Texture Packer

A modern, extensible PySide6 desktop application for combining grayscale textures into RGBA format.

## Features

- **Flexible Channel Mapping** - Map any texture to Red, Green, Blue, or Alpha channels
- **Live Preview** - See real-time preview of combined textures
- **Preset System** - Quick presets for Unity, Unreal, and more
- **Invert Option** - Convert roughness to smoothness and vice versa
- **Auto-Resize** - Automatically resizes mismatched images

## Project Structure

```
texturePacker/
├── main.py                          # Application entry point
├── src/
│   ├── ui/                          # User interface components
│   │   ├── main_window.py           # Main application window
│   │   ├── styles.py                # Centralized styling
│   │   └── widgets/                 # Reusable UI widgets
│   │       ├── texture_input_row.py # Texture input widget
│   │       ├── preview_panel.py     # Preview display widget
│   │       └── preset_panel.py      # Preset buttons widget
│   ├── core/                        # Business logic
│   │   ├── processor.py             # Texture processing engine
│   │   └── presets.py               # Preset configurations
│   └── utils/                       # Utility functions
│       └── image_utils.py           # Image helper functions
```

## SOLID Principles Applied

### Single Responsibility Principle (SRP)
- Each class has one clear purpose:
  - `TextureInputRow` - Manages single texture input
  - `PreviewPanel` - Displays preview
  - `TextureProcessor` - Processes textures
  - `Styles` - Manages styling

### Open/Closed Principle (OCP)
- Easy to extend without modifying existing code:
  - Add new presets by creating new `Preset` subclasses
  - Add new widgets without changing existing ones

### Liskov Substitution Principle (LSP)
- All `Preset` subclasses are interchangeable
- Widgets can be replaced with compatible implementations

### Interface Segregation Principle (ISP)
- `ITextureInput` protocol defines minimal interface
- Components depend only on methods they need

### Dependency Inversion Principle (DIP)
- `TextureProcessor` depends on `ITextureInput` protocol, not concrete classes
- UI depends on abstractions from core module

## Installation

```bash
pip install PySide6 Pillow numpy
```

## Usage

```bash
python3 main.py
```

## Adding New Presets

Create a new preset in `src/core/presets.py`:

```python
class CustomPreset(Preset):
    name = "Custom Preset"
    description = "Your custom configuration"
    
    @classmethod
    def get_inputs(cls) -> List[PresetInput]:
        return [
            PresetInput("Texture Name", "Red"),
            # Add more inputs...
        ]
```

Then add it to `AVAILABLE_PRESETS`:

```python
AVAILABLE_PRESETS = [
    UnityPreset,
    CustomPreset,  # Add your preset here
]
```

## Architecture Benefits

1. **Maintainability** - Each module has clear responsibility
2. **Testability** - Components can be tested independently
3. **Extensibility** - Easy to add features without breaking existing code
4. **Readability** - Clear separation of concerns
5. **Reusability** - Widgets and processors can be reused in other projects

## License

MIT License
