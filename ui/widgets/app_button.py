from typing import Callable, Optional, TypedDict

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QPushButton, QSizePolicy

class VariantConfig(TypedDict):
    bg: str
    hover: str
    pressed: str
    text: str
    border: str


class SizeConfig(TypedDict):
    height: int
    font: int
    padding: str
    radius: int


class AppButton(QPushButton):
    VARIANTS: dict[str, VariantConfig] = {
        "primary": {
            "bg": "#2563eb",
            "hover": "#1d4ed8",
            "pressed": "#1e40af",
            "text": "#ffffff",
            "border": "#2563eb",
        },
        "secondary": {
            "bg": "#1f2937",
            "hover": "#111827",
            "pressed": "#0f172a",
            "text": "#e2e8f0",
            "border": "#1f2937",
        },
        "danger": {
            "bg": "#dc2626",
            "hover": "#b91c1c",
            "pressed": "#991b1b",
            "text": "#ffffff",
            "border": "#dc2626",
        },
        "success": {
            "bg": "#16a34a",
            "hover": "#15803d",
            "pressed": "#166534",
            "text": "#ffffff",
            "border": "#16a34a",
        },
        "ghost": {
            "bg": "transparent",
            "hover": "#111827",
            "pressed": "#0f172a",
            "text": "#e2e8f0",
            "border": "#334155",
        },
        "outline": {
            "bg": "transparent",
            "hover": "#111827",
            "pressed": "#0f172a",
            "text": "#e2e8f0",
            "border": "#334155",
        },
        "warning": {
            "bg": "#f97316",
            "hover": "#ea580c",
            "pressed": "#c2410c",
            "text": "#ffffff",
            "border": "#f97316",
        },
        "purple": {
            "bg": "#8b5cf6",
            "hover": "#7c3aed",
            "pressed": "#6d28d9",
            "text": "#ffffff",
            "border": "#8b5cf6",
        },
        "teal": {
            "bg": "#14b8a6",
            "hover": "#0f766e",
            "pressed": "#0d6b66",
            "text": "#ffffff",
            "border": "#14b8a6",
        },
        "dark": {
            "bg": "#1f2937",
            "hover": "#111827",
            "pressed": "#0f172a",
            "text": "#e2e8f0",
            "border": "#1f2937",
        },
    }

    SIZES: dict[str, SizeConfig] = {
        "sm": {
            "height": 32,
            "font": 12,
            "padding": "6px 12px",
            "radius": 6,
        },
        "md": {
            "height": 40,
            "font": 14,
            "padding": "8px 16px",
            "radius": 8,
        },
        "lg": {
            "height": 48,
            "font": 16,
            "padding": "10px 20px",
            "radius": 10,
        },
    }

    def __init__(
        self,
        text: str = "Button",
        variant: str = "primary",
        button_size: str = "md",
        full_width: bool = False,
        disabled: bool = False,
        loading: bool = False,
        icon: Optional[QIcon] = None,
        icon_size: int = 16,
        on_click: Optional[Callable[[], None]] = None,
    ):
        super().__init__(text)

        self.original_text = text
        self.variant_name = variant
        self.button_size = button_size
        self.full_width = full_width
        self.loading = loading

        self.setCursor(Qt.CursorShape.PointingHandCursor)

        if icon is not None:
            self.setIcon(icon)
            self.setIconSize(QSize(icon_size, icon_size))

        if on_click is not None:
            self.clicked.connect(on_click)

        self.setDisabled(disabled or loading)

        self.apply_size()
        self.apply_style()
        self.apply_loading()

    def apply_size(self):
        size_config = self.SIZES.get(self.button_size, self.SIZES["md"])

        self.setFixedHeight(size_config["height"])

        if self.full_width:
            self.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed,
            )
        else:
            self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def apply_style(self):
        variant_config = self.VARIANTS.get(
            self.variant_name,
            self.VARIANTS["primary"],
        )

        size_config = self.SIZES.get(
            self.button_size,
            self.SIZES["md"],
        )

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {variant_config["bg"]};
                color: {variant_config["text"]};
                border: 1px solid {variant_config["border"]};
                border-radius: {size_config["radius"]}px;
                font-size: {size_config["font"]}px;
                font-weight: 600;
                padding: {size_config["padding"]};
            }}

            QPushButton:hover {{
                background-color: {variant_config["hover"]};
            }}

            QPushButton:pressed {{
                background-color: {variant_config["pressed"]};
            }}

            QPushButton:disabled {{
                background-color: #e5e7eb;
                color: #9ca3af;
                border: 1px solid #e5e7eb;
            }}
        """)

    def apply_loading(self):
        if self.loading:
            self.setText("Loading...")
        else:
            self.setText(self.original_text)

    def set_loading(self, loading: bool):
        self.loading = loading
        self.setDisabled(loading)
        self.apply_loading()