"""
TrimSheet processing logic.
Single Responsibility: Pack material textures into atlas images using binary-tree bin packing.
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from PIL import Image, ImageDraw, ImageFont
import numpy as np


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class MaterialData:
    """Data for a single material to be packed into the trimsheet."""
    name: str
    scale: float  # multiplier applied to native texture resolution
    textures: Dict[str, Optional[str]]  # map_name -> file_path (None if empty)


# ---------------------------------------------------------------------------
# Binary-tree rectangle packer
# ---------------------------------------------------------------------------

class _Node:
    """Internal node for the binary-tree packer."""
    __slots__ = ("x", "y", "w", "h", "used", "right", "down")

    def __init__(self, x: int, y: int, w: int, h: int):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.used = False
        self.right: Optional["_Node"] = None
        self.down: Optional["_Node"] = None


class BinPacker:
    """
    Binary-tree rectangle bin packer.

    Maintains a tree of free rectangular regions.  For each incoming rectangle
    (sorted largest-first) the algorithm finds the tightest-fitting free node,
    marks it as used, and splits the remaining space into a *right* child and
    a *down* child.
    """

    @staticmethod
    def pack(
        rects: List[Tuple[str, int, int]],
        max_w: int,
        max_h: int,
    ) -> Dict[str, Tuple[int, int, int, int]]:
        """
        Pack rectangles into a canvas of *max_w* × *max_h*.

        Parameters
        ----------
        rects : list of (id, width, height)
            The rectangles to pack.  *id* is an arbitrary string key
            (e.g. the material name).
        max_w, max_h : int
            Maximum canvas dimensions.

        Returns
        -------
        dict mapping *id* → (x, y, width, height) for every rectangle.

        Raises
        ------
        ValueError
            If one or more rectangles cannot fit.
        """
        # Sort largest-area first (ties broken by max side length)
        sorted_rects = sorted(
            rects,
            key=lambda r: (r[1] * r[2], max(r[1], r[2])),
            reverse=True,
        )

        root = _Node(0, 0, max_w, max_h)
        placements: Dict[str, Tuple[int, int, int, int]] = {}

        for rect_id, rw, rh in sorted_rects:
            node = BinPacker._find_node(root, rw, rh)
            if node is None:
                raise ValueError(
                    f"Cannot fit material '{rect_id}' ({rw}×{rh}) into "
                    f"the {max_w}×{max_h} atlas.  Try increasing the max "
                    f"export size or reducing material tile sizes."
                )
            BinPacker._split_node(node, rw, rh)
            placements[rect_id] = (node.x, node.y, rw, rh)

        return placements

    # -- internal helpers --------------------------------------------------

    @staticmethod
    def _find_node(node: _Node, w: int, h: int) -> Optional[_Node]:
        if node.used:
            # Search right first, then down
            found = BinPacker._find_node(node.right, w, h)
            if found is not None:
                return found
            return BinPacker._find_node(node.down, w, h)
        if w <= node.w and h <= node.h:
            return node
        return None

    @staticmethod
    def _split_node(node: _Node, w: int, h: int) -> None:
        node.used = True
        node.right = _Node(node.x + w, node.y, node.w - w, h)
        node.down = _Node(node.x, node.y + h, node.w, node.h - h)


# ---------------------------------------------------------------------------
# TrimSheet processor
# ---------------------------------------------------------------------------

# Palette for preview blocks
_PREVIEW_COLORS = [
    (78, 121, 167),   # steel blue
    (242, 142, 44),   # orange
    (225, 87, 89),    # coral red
    (118, 183, 178),  # teal
    (156, 117, 95),   # brown
    (186, 176, 172),  # warm gray
    (255, 190, 122),  # peach
    (190, 210, 237),  # light blue
    (213, 126, 190),  # pink
    (127, 127, 127),  # gray
    (103, 178, 96),   # green
    (202, 178, 214),  # lavender
]


class TrimSheetProcessor:
    """Generates trimsheet atlas images from a set of materials."""

    @staticmethod
    def _resolve_native_size(
        mat: MaterialData,
    ) -> Optional[Tuple[int, int]]:
        """
        Return the native (width, height) of the first loadable texture
        in *mat*.  Returns ``None`` if no textures are assigned or all
        fail to open.
        """
        for file_path in mat.textures.values():
            if file_path:
                try:
                    with Image.open(file_path) as img:
                        return img.size  # (width, height)
                except Exception:
                    continue
        return None

    @staticmethod
    def _resolve_scaled_sizes(
        materials: List[MaterialData],
    ) -> Dict[str, Tuple[int, int]]:
        """
        For every material that has at least one texture, compute the
        scaled tile dimensions (rounded to the nearest integer ≥ 1).

        Returns
        -------
        dict mapping material name → (scaled_width, scaled_height).

        Raises
        ------
        ValueError
            If a material has no loadable textures.
        """
        sizes: Dict[str, Tuple[int, int]] = {}
        for mat in materials:
            native = TrimSheetProcessor._resolve_native_size(mat)
            if native is None:
                raise ValueError(
                    f"Material '{mat.name}' has no textures assigned.  "
                    f"Each material needs at least one texture so its "
                    f"native resolution can be determined."
                )
            nw, nh = native
            sw = max(1, round(nw * mat.scale))
            sh = max(1, round(nh * mat.scale))
            sizes[mat.name] = (sw, sh)
        return sizes

    @staticmethod
    def generate(
        materials: List[MaterialData],
        map_names: List[str],
        max_size: int,
    ) -> Dict[str, Image.Image]:
        """
        Generate one atlas image per texture-map name.

        All materials share the **same** spatial layout (computed once via
        `BinPacker`).  For each map, materials that have a file assigned are
        loaded, resized to the material's scaled tile size, and pasted at
        the packed coordinates.  Empty slots are left as transparent black.

        Returns
        -------
        dict mapping map_name → PIL.Image (RGBA, *max_size* × *max_size*).
        """
        if not materials:
            raise ValueError("No materials to generate.")

        # Resolve native dimensions × scale for every material
        scaled_sizes = TrimSheetProcessor._resolve_scaled_sizes(materials)

        # Build rectangle list and pack once
        rects = [(m.name, *scaled_sizes[m.name]) for m in materials]
        placements = BinPacker.pack(rects, max_size, max_size)

        atlases: Dict[str, Image.Image] = {}

        for map_name in map_names:
            canvas = Image.new("RGBA", (max_size, max_size), (0, 0, 0, 0))

            for mat in materials:
                x, y, w, h = placements[mat.name]
                file_path = mat.textures.get(map_name)
                if file_path:
                    try:
                        img = Image.open(file_path).convert("RGBA")
                        img = img.resize((w, h), Image.Resampling.LANCZOS)
                        canvas.paste(img, (x, y))
                    except Exception:
                        # Leave the region empty on load failure
                        pass

            atlases[map_name] = canvas

        return atlases

    @staticmethod
    def generate_preview(
        materials: List[MaterialData],
        max_size: int,
    ) -> Optional[Image.Image]:
        """
        Generate a wireframe / block-colour preview of the atlas layout.

        Each material gets a coloured rectangle with its name overlaid.
        Materials without any textures use a default 512×512 placeholder
        so the preview still works while the user is setting things up.

        Returns ``None`` if *materials* is empty or packing fails.
        """
        if not materials:
            return None

        DEFAULT_PREVIEW_SIZE = (512, 512)
        rects: List[Tuple[str, int, int]] = []
        for mat in materials:
            native = TrimSheetProcessor._resolve_native_size(mat)
            if native:
                nw, nh = native
                sw = max(1, round(nw * mat.scale))
                sh = max(1, round(nh * mat.scale))
            else:
                sw, sh = DEFAULT_PREVIEW_SIZE
            rects.append((mat.name, sw, sh))

        try:
            placements = BinPacker.pack(rects, max_size, max_size)
        except ValueError:
            return None

        # Render onto a canvas
        canvas = Image.new("RGBA", (max_size, max_size), (30, 30, 30, 255))
        draw = ImageDraw.Draw(canvas)

        for idx, mat in enumerate(materials):
            x, y, w, h = placements[mat.name]
            color = _PREVIEW_COLORS[idx % len(_PREVIEW_COLORS)]

            # Filled rectangle
            draw.rectangle([x, y, x + w - 1, y + h - 1], fill=(*color, 200))

            # Border
            draw.rectangle(
                [x, y, x + w - 1, y + h - 1],
                outline=(255, 255, 255, 255),
                width=max(1, max_size // 512),
            )

            # Label (material name + size)
            label = f"{mat.name}\n{w}×{h}"
            try:
                font = ImageFont.truetype("Arial", max(12, min(w, h) // 8))
            except OSError:
                font = ImageFont.load_default()

            bbox = draw.textbbox((0, 0), label, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            tx = x + (w - tw) // 2
            ty = y + (h - th) // 2
            draw.text((tx, ty), label, fill=(255, 255, 255, 255), font=font)

        return canvas
