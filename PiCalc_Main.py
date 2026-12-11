import ctypes
import math
import os
import shutil
import subprocess
import sys
from decimal import Decimal

from PyQt5.QtCore import (
    QEvent,
    QEasingCurve,
    QParallelAnimationGroup,
    QPoint,
    QPropertyAnimation,
    QRect,
    Qt,
    QTimer,
)
from PyQt5.QtGui import QColor, QCursor, QKeySequence, QTouchDevice
from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsBlurEffect,
    QGraphicsDropShadowEffect,
    QGraphicsOpacityEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QShortcut,
    QSizePolicy,
    QStackedLayout,
    QVBoxLayout,
    QWidget,
)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.view_mode = "fit"
        self.formatting_enabled = True
        self.e_ink_mode = False
        self.last_result = None
        self.last_operation = None
        self.settings_animation = None
        self.settings_page_animation = None
        self.more_options_animation = None

        self.label2 = QLabel("0")
        self.label2.setStyleSheet("color: white; font-size: 20px")

        self.label1 = QLabel("0")
        self.label1.setStyleSheet("color: white; font-size: 40px")

        self.settings_button = QPushButton("⛮")
        self.settings_button.setFixedSize(40, 40)
        self.settings_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 24px"
        )
        self.settings_button.clicked.connect(self.toggle_settings)

        self.history_button = QPushButton("⏲")
        self.history_button.setFixedSize(40, 40)
        self.history_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 24px"
        )
        self.history_button.clicked.connect(self.show_history_menu)

        self.power_button = QPushButton("⏻")
        self.power_button.setFixedSize(40, 40)
        self.power_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 24px"
        )
        self.power_button.clicked.connect(self.toggle_power_menu)

        display_row = QHBoxLayout()
        display_row.addWidget(self.history_button)
        display_row.addWidget(self.settings_button)
        display_row.addWidget(self.power_button)
        display_row.addStretch()
        display_row.addWidget(self.label1)

        self.settings_overlay = QFrame(self)
        self.settings_overlay.setStyleSheet("background-color: black")
        overlay_layout = QVBoxLayout(self.settings_overlay)
        overlay_layout.setContentsMargins(0, 0, 0, 0)
        self.settings_stack = QWidget(self.settings_overlay)
        self.settings_stack_layout = QStackedLayout(self.settings_stack)
        self.settings_stack_layout.setContentsMargins(0, 0, 0, 0)
        self.settings_stack_layout.setStackingMode(QStackedLayout.StackAll)
        overlay_layout.addWidget(self.settings_stack)

        self.settings_page = QFrame()
        self.settings_page.setStyleSheet("background-color: black")
        settings_layout = QVBoxLayout(self.settings_page)
        settings_layout.setContentsMargins(24, 24, 24, 24)
        settings_layout.setSpacing(16)
        settings_layout.setAlignment(Qt.AlignTop)
        settings_header = QHBoxLayout()
        settings_title = QLabel("Settings")
        settings_title.setStyleSheet("color: white; font-size: 32px")
        self.done_button = QPushButton("Done")
        self.done_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.done_button.clicked.connect(self.close_settings)
        settings_header.addWidget(settings_title)
        settings_header.addStretch()
        settings_header.addWidget(self.done_button)
        settings_layout.addLayout(settings_header)

        self.view_button = QPushButton("View")
        self.view_button.setStyleSheet(
            "background: transparent; border: none; color: white; "
            "font-size: 24px; text-align: left"
        )
        self.view_button.clicked.connect(self.show_view_menu)
        settings_layout.addWidget(self.view_button)

        self.formatting_button = QPushButton("Formatting")
        self.formatting_button.setStyleSheet(
            "background: transparent; border: none; color: white; "
            "font-size: 24px; text-align: left"
        )
        self.formatting_button.clicked.connect(self.show_formatting_menu)
        settings_layout.addWidget(self.formatting_button)

        self.e_ink_button = QPushButton("E-ink Mode")
        self.e_ink_button.setStyleSheet(
            "background: transparent; border: none; color: white; "
            "font-size: 24px; text-align: left"
        )
        self.e_ink_button.clicked.connect(self.show_e_ink_menu)
        settings_layout.addWidget(self.e_ink_button)

        self.tutorial_button = QPushButton("Tutorial")
        self.tutorial_button.setStyleSheet(
            "background: transparent; border: none; color: white; "
            "font-size: 24px; text-align: left"
        )
        self.tutorial_button.clicked.connect(self.show_tutorial_menu)
        settings_layout.addWidget(self.tutorial_button)
        settings_layout.addStretch()

        self.view_page = QFrame()
        self.view_page.setStyleSheet("background-color: black")
        view_layout = QVBoxLayout(self.view_page)
        view_layout.setContentsMargins(24, 24, 24, 24)
        view_layout.setSpacing(16)
        view_layout.setAlignment(Qt.AlignTop)

        view_header = QHBoxLayout()
        self.back_button = QPushButton("Back")
        self.back_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.back_button.clicked.connect(self.show_settings_menu)
        view_title = QLabel("View")
        view_title.setStyleSheet("color: white; font-size: 32px")
        self.done_view_button = QPushButton("Done")
        self.done_view_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.done_view_button.clicked.connect(self.close_settings)
        view_header.addWidget(self.back_button)
        view_header.addWidget(view_title)
        view_header.addStretch()
        view_header.addWidget(self.done_view_button)
        view_layout.addLayout(view_header)

        view_options_layout = QHBoxLayout()
        view_options_layout.setAlignment(Qt.AlignLeft)
        self.fit_button = QPushButton("Fit")
        self.fill_button = QPushButton("Fill")
        for button in (self.fit_button, self.fill_button):
            button.setStyleSheet(
                "background: transparent; border: 1px solid #777; color: white; "
                "font-size: 20px; padding: 12px 28px"
            )
        view_options_layout.addWidget(self.fit_button)
        view_options_layout.addWidget(self.fill_button)
        view_layout.addLayout(view_options_layout)
        view_layout.addStretch()

        self.formatting_page = QFrame()
        self.formatting_page.setStyleSheet("background-color: black")
        formatting_layout = QVBoxLayout(self.formatting_page)
        formatting_layout.setContentsMargins(24, 24, 24, 24)
        formatting_layout.setSpacing(16)
        formatting_layout.setAlignment(Qt.AlignTop)

        formatting_header = QHBoxLayout()
        self.back_formatting_button = QPushButton("Back")
        self.back_formatting_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.back_formatting_button.clicked.connect(self.show_settings_menu)
        formatting_title = QLabel("Formatting")
        formatting_title.setStyleSheet("color: white; font-size: 32px")
        self.done_formatting_button = QPushButton("Done")
        self.done_formatting_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.done_formatting_button.clicked.connect(self.close_settings)
        formatting_header.addWidget(self.back_formatting_button)
        formatting_header.addWidget(formatting_title)
        formatting_header.addStretch()
        formatting_header.addWidget(self.done_formatting_button)
        formatting_layout.addLayout(formatting_header)

        formatting_options_layout = QHBoxLayout()
        formatting_options_layout.setAlignment(Qt.AlignLeft)
        self.enable_formatting_button = QPushButton("Enable Formatting")
        self.disable_formatting_button = QPushButton("Disable Formatting")
        for button in (
            self.enable_formatting_button,
            self.disable_formatting_button,
        ):
            button.setStyleSheet(
                "background: transparent; border: 1px solid #777; color: white; "
                "font-size: 20px; padding: 12px 28px"
            )
        formatting_options_layout.addWidget(self.enable_formatting_button)
        formatting_options_layout.addWidget(self.disable_formatting_button)
        formatting_layout.addLayout(formatting_options_layout)
        formatting_layout.addStretch()

        self.e_ink_page = QFrame()
        self.e_ink_page.setStyleSheet("background-color: black")
        e_ink_layout = QVBoxLayout(self.e_ink_page)
        e_ink_layout.setContentsMargins(24, 24, 24, 24)
        e_ink_layout.setSpacing(16)
        e_ink_layout.setAlignment(Qt.AlignTop)

        e_ink_header = QHBoxLayout()
        self.back_e_ink_button = QPushButton("Back")
        self.back_e_ink_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.back_e_ink_button.clicked.connect(self.show_settings_menu)
        e_ink_title = QLabel("E-ink Mode")
        e_ink_title.setStyleSheet("color: white; font-size: 32px")
        self.done_e_ink_button = QPushButton("Done")
        self.done_e_ink_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.done_e_ink_button.clicked.connect(self.close_settings)
        e_ink_header.addWidget(self.back_e_ink_button)
        e_ink_header.addWidget(e_ink_title)
        e_ink_header.addStretch()
        e_ink_header.addWidget(self.done_e_ink_button)
        e_ink_layout.addLayout(e_ink_header)

        e_ink_options_layout = QHBoxLayout()
        e_ink_options_layout.setAlignment(Qt.AlignLeft)
        self.enable_e_ink_button = QPushButton("Enable E-ink Mode")
        self.disable_e_ink_button = QPushButton("Disable E-ink Mode")
        for button in (self.enable_e_ink_button, self.disable_e_ink_button):
            button.setStyleSheet(
                "background: transparent; border: 1px solid #777; color: white; "
                "font-size: 20px; padding: 12px 28px"
            )
        e_ink_options_layout.addWidget(self.enable_e_ink_button)
        e_ink_options_layout.addWidget(self.disable_e_ink_button)
        e_ink_layout.addLayout(e_ink_options_layout)
        e_ink_layout.addStretch()

        self.tutorial_page = QFrame()
        self.tutorial_page.setStyleSheet("background-color: black")
        tutorial_settings_layout = QVBoxLayout(self.tutorial_page)
        tutorial_settings_layout.setContentsMargins(24, 24, 24, 24)
        tutorial_settings_layout.setSpacing(16)
        tutorial_settings_layout.setAlignment(Qt.AlignTop)

        tutorial_settings_header = QHBoxLayout()
        self.back_tutorial_button = QPushButton("Back")
        self.back_tutorial_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.back_tutorial_button.clicked.connect(self.show_settings_menu)
        tutorial_settings_title = QLabel("Tutorial")
        tutorial_settings_title.setStyleSheet(
            "color: white; font-size: 32px"
        )
        self.done_tutorial_button = QPushButton("Done")
        self.done_tutorial_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.done_tutorial_button.clicked.connect(self.close_settings)
        tutorial_settings_header.addWidget(self.back_tutorial_button)
        tutorial_settings_header.addWidget(tutorial_settings_title)
        tutorial_settings_header.addStretch()
        tutorial_settings_header.addWidget(self.done_tutorial_button)
        tutorial_settings_layout.addLayout(tutorial_settings_header)

        tutorial_options_layout = QVBoxLayout()
        tutorial_options_layout.setSpacing(10)
        tutorial_options_layout.setAlignment(Qt.AlignLeft)
        self.start_tutorial_button = QPushButton("Start Tutorial")
        self.enable_tutorial_button = QPushButton(
            "Enable Tutorial Always on Start"
        )
        self.disable_tutorial_button = QPushButton(
            "Disable Tutorial Always on Start"
        )
        for button in (
            self.start_tutorial_button,
            self.enable_tutorial_button,
            self.disable_tutorial_button,
        ):
            button.setStyleSheet(
                "background: transparent; border: 1px solid #777; "
                "color: white; font-size: 20px; padding: 12px 28px;"
            )
        self.start_tutorial_button.clicked.connect(self.start_tutorial_from_settings)
        self.enable_tutorial_button.clicked.connect(
            lambda: self.set_tutorial_always_on_start(True)
        )
        self.disable_tutorial_button.clicked.connect(
            lambda: self.set_tutorial_always_on_start(False)
        )
        tutorial_options_layout.addWidget(self.start_tutorial_button)
        tutorial_options_layout.addWidget(self.enable_tutorial_button)
        tutorial_options_layout.addWidget(self.disable_tutorial_button)
        tutorial_settings_layout.addLayout(tutorial_options_layout)
        tutorial_settings_layout.addStretch()

        self.power_page = QFrame()
        self.power_page.setStyleSheet("background-color: black")
        power_layout = QVBoxLayout(self.power_page)
        power_layout.setContentsMargins(24, 24, 24, 24)
        power_layout.setSpacing(16)
        power_layout.setAlignment(Qt.AlignTop)

        power_header = QHBoxLayout()
        self.back_power_button = QPushButton("Back")
        self.back_power_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.back_power_button.clicked.connect(self.close_settings)
        power_title = QLabel("Power")
        power_title.setStyleSheet("color: white; font-size: 32px")
        self.done_power_button = QPushButton("Done")
        self.done_power_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.done_power_button.clicked.connect(self.close_settings)
        power_header.addWidget(self.back_power_button)
        power_header.addWidget(power_title)
        power_header.addStretch()
        power_header.addWidget(self.done_power_button)
        power_layout.addLayout(power_header)

        power_actions = (
            ("Shut down", "shut down", self.shutdown_computer),
            ("Restart", "restart", self.restart_computer),
            ("Sleep", "sleep", self.sleep_computer),
            ("Exit", "exit", self.exit_program),
        )
        self.power_action_buttons = []
        for action, prompt_action, callback in power_actions:
            button = QPushButton(action)
            button.setStyleSheet(
                "background: transparent; border: 1px solid #777; color: white; "
                "font-size: 20px; padding: 12px 28px; text-align: left"
            )
            button.clicked.connect(
                lambda checked=False, prompt=prompt_action, action_callback=callback:
                self.confirm_power_action(prompt, action_callback)
            )
            self.power_action_buttons.append(button)
            power_layout.addWidget(button)
        power_layout.addStretch()

        self.history_page = QFrame()
        self.history_page.setStyleSheet("background-color: black")
        history_layout = QVBoxLayout(self.history_page)
        history_layout.setContentsMargins(24, 24, 24, 24)
        history_layout.setSpacing(16)
        history_layout.setAlignment(Qt.AlignTop)

        history_header = QHBoxLayout()
        self.back_history_button = QPushButton("Back")
        self.back_history_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.back_history_button.clicked.connect(self.close_settings)
        history_title = QLabel("History")
        history_title.setStyleSheet("color: white; font-size: 32px")
        self.clear_history_button = QPushButton("Clear")
        self.clear_history_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.clear_history_button.clicked.connect(self.clear_history)
        self.done_history_button = QPushButton("Done")
        self.done_history_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 20px"
        )
        self.done_history_button.clicked.connect(self.close_settings)
        history_header.addWidget(self.back_history_button)
        history_header.addWidget(history_title)
        history_header.addStretch()
        history_header.addWidget(self.clear_history_button)
        history_header.addWidget(self.done_history_button)
        history_layout.addLayout(history_header)

        self.history_empty_label = QLabel("No calculations yet")
        self.history_empty_label.setStyleSheet(
            "color: #aaa; font-size: 20px; padding: 12px"
        )
        self.history_empty_label.setAlignment(Qt.AlignCenter)
        history_layout.addWidget(self.history_empty_label)

        self.history_list = QListWidget()
        self.history_list.setStyleSheet(
            "QListWidget {background: transparent; border: none; color: white; "
            "font-size: 22px} "
            "QListWidget::item {padding: 12px; border-bottom: 1px solid #444} "
            "QListWidget::item:selected {background-color: #333}"
        )
        self.history_list.itemClicked.connect(self.restore_history_item)
        self.history_list.itemActivated.connect(self.restore_history_item)
        history_layout.addWidget(self.history_list)

        self.calculation_history = []

        self.pending_power_action = None
        self.pending_power_action_name = None
        self.power_action_in_progress = False
        self.power_confirmation_animation = None
        self.goodbye_animation = None
        self.power_blackout_animation = None
        self.power_confirmation_overlay = QWidget(self)
        self.power_confirmation_overlay.setStyleSheet("background: transparent")
        self.power_dialog = QFrame(self.power_confirmation_overlay)
        self.power_dialog.setStyleSheet(
            "QFrame {background-color: #303030; border: 1px solid #777; "
            "border-radius: 12px} "
            "QLabel {background: transparent; border: none; color: white; "
            "font-size: 24px}"
        )
        power_dialog_layout = QVBoxLayout(self.power_dialog)
        power_dialog_layout.setContentsMargins(24, 20, 24, 20)
        power_dialog_layout.setSpacing(20)
        self.power_confirmation_label = QLabel()
        self.power_confirmation_label.setAlignment(Qt.AlignCenter)
        power_dialog_layout.addWidget(self.power_confirmation_label, 1)
        confirmation_buttons = QHBoxLayout()
        self.power_yes_button = QPushButton("Yes")
        self.power_no_button = QPushButton("No")
        for button in (self.power_yes_button, self.power_no_button):
            button.setStyleSheet(
                "background: transparent; border: 1px solid #777; color: white; "
                "font-size: 20px; padding: 10px 28px"
            )
        self.power_yes_button.clicked.connect(self.accept_power_action)
        self.power_no_button.clicked.connect(self.cancel_power_confirmation)
        confirmation_buttons.addStretch()
        confirmation_buttons.addWidget(self.power_yes_button)
        confirmation_buttons.addWidget(self.power_no_button)
        confirmation_buttons.addStretch()
        power_dialog_layout.addLayout(confirmation_buttons)
        self.power_confirmation_overlay.hide()

        self.goodbye_overlay = QWidget(self)
        self.goodbye_overlay.setStyleSheet("background-color: rgba(0, 0, 0, 150)")
        goodbye_layout = QVBoxLayout(self.goodbye_overlay)
        self.goodbye_label = QLabel("Bye")
        self.goodbye_label.setAlignment(Qt.AlignCenter)
        self.goodbye_label.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 48px"
        )
        goodbye_layout.addWidget(self.goodbye_label)
        self.goodbye_overlay.hide()

        self.power_blackout_overlay = QFrame(self)
        self.power_blackout_overlay.setStyleSheet(
            "background-color: black; border: none"
        )
        self.power_blackout_overlay.hide()

        self.settings_stack_layout.addWidget(self.settings_page)
        self.settings_stack_layout.addWidget(self.view_page)
        self.settings_stack_layout.addWidget(self.formatting_page)
        self.settings_stack_layout.addWidget(self.e_ink_page)
        self.settings_stack_layout.addWidget(self.tutorial_page)
        self.settings_stack_layout.addWidget(self.power_page)
        self.settings_stack_layout.addWidget(self.history_page)
        self.settings_stack_layout.setCurrentWidget(self.settings_page)
        self.settings_pages = [
            self.settings_page,
            self.view_page,
            self.formatting_page,
            self.e_ink_page,
            self.tutorial_page,
            self.power_page,
            self.history_page,
        ]
        for page in self.settings_pages[1:]:
            page.hide()
        self.fit_button.clicked.connect(lambda: self.set_view_mode("fit"))
        self.fill_button.clicked.connect(lambda: self.set_view_mode("fill"))
        self.enable_formatting_button.clicked.connect(
            lambda: self.set_formatting_enabled(True)
        )
        self.disable_formatting_button.clicked.connect(
            lambda: self.set_formatting_enabled(False)
        )
        self.enable_e_ink_button.clicked.connect(
            lambda: self.set_e_ink_mode(True)
        )
        self.disable_e_ink_button.clicked.connect(
            lambda: self.set_e_ink_mode(False)
        )
        self.settings_overlay.hide()

        self.button_grid = QWidget()
        self.button_grid.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.grid = QGridLayout(self.button_grid)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(6)
        self.grid.setVerticalSpacing(6)

        self.buttons = []
        rows = [
            [("⌫", "utility"), ("AC", "utility"), ("%", "utility"), ("÷", "operator")],
            [("7", "number"), ("8", "number"), ("9", "number"), ("×", "operator")],
            [("4", "number"), ("5", "number"), ("6", "number"), ("-", "operator")],
            [("1", "number"), ("2", "number"), ("3", "number"), ("+", "operator")],
            [("+/-", "utility"), ("0", "number"), (".", "number"), ("=", "operator")],
        ]
        for row, buttons in enumerate(rows):
            for column, (text, kind) in enumerate(buttons):
                button = QPushButton(text)
                button.setProperty("kind", kind)
                button.setProperty("gridColumn", column)
                button.setProperty(
                    "stretchInFill",
                    text in "0123456789."
                    or text in {"⌫", "AC", "%", "+/-"}
                    or kind == "operator",
                )
                button.setFixedSize(70, 70)
                self.buttons.append(button)
                self.grid.addWidget(button, row, column, Qt.AlignCenter)
                button.clicked.connect(
                    lambda checked=False, value=text: self.press_button(value)
                )

        self.more_options_button = QPushButton("⟩")
        self.more_options_button.setFixedSize(36, 56)
        self.more_options_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 30px"
        )
        self.more_options_button.clicked.connect(self.show_parentheses_menu)
        self.more_options_container = QWidget()
        self.more_options_container.setFixedSize(36, 56)
        more_options_layout = QHBoxLayout(self.more_options_container)
        more_options_layout.setContentsMargins(0, 0, 0, 0)
        more_options_layout.addWidget(self.more_options_button)
        self.touchscreen_available = any(
            device.type() == QTouchDevice.TouchScreen
            for device in QTouchDevice.devices()
        )
        self.more_options_opacity_effect = QGraphicsOpacityEffect(
            self.more_options_container
        )
        self.more_options_opacity_effect.setOpacity(
            1.0 if self.touchscreen_available else 0.0
        )
        self.more_options_container.setGraphicsEffect(
            self.more_options_opacity_effect
        )
        self.more_options_glow_effect = QGraphicsDropShadowEffect(
            self.more_options_button
        )
        self.more_options_glow_effect.setOffset(0, 0)
        self.more_options_glow_effect.setBlurRadius(0)
        self.more_options_glow_effect.setColor(QColor(255, 255, 255, 0))
        self.more_options_button.setGraphicsEffect(self.more_options_glow_effect)
        self.more_options_opacity_animation = QPropertyAnimation(
            self.more_options_opacity_effect, b"opacity", self
        )
        self.more_options_opacity_animation.setDuration(
            self.animation_duration(120)
        )
        self.more_options_opacity_animation.setEasingCurve(QEasingCurve.OutCubic)

        self.parentheses_panel = QWidget()
        parentheses_layout = QVBoxLayout(self.parentheses_panel)
        parentheses_layout.setContentsMargins(0, 0, 0, 0)
        parentheses_layout.setSpacing(6)
        self.parentheses_buttons = []
        for symbol in ("(", ")"):
            button = QPushButton(symbol)
            button.setProperty("kind", "number")
            button.setFixedSize(70, 70)
            button.clicked.connect(
                lambda checked=False, value=symbol: self.press_button(value)
            )
            self.parentheses_buttons.append(button)
            parentheses_layout.addWidget(button)

        self.keypad_page = QWidget()
        self.calculator_area_layout = QHBoxLayout(self.keypad_page)
        self.calculator_area_layout.setContentsMargins(0, 0, 0, 0)
        self.calculator_area_layout.setSpacing(6)
        self.calculator_area_layout.addWidget(self.button_grid)
        self.calculator_area_layout.addWidget(self.more_options_container)

        self.close_parenthesis_area = QWidget()
        self.close_parenthesis_area.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed
        )
        self.close_parenthesis_area.setMinimumHeight(0)
        self.close_parenthesis_area.setMaximumHeight(0)
        self.close_parenthesis_button = QPushButton(
            ")", self.close_parenthesis_area
        )
        self.close_parenthesis_button.clicked.connect(
            lambda: self.press_button(")")
        )
        self.close_parenthesis_button.hide()
        self.close_parenthesis_target_visible = False
        self.close_parenthesis_animation = QPropertyAnimation(
            self.close_parenthesis_button, b"pos", self
        )
        self.close_parenthesis_animation.finished.connect(
            self.finish_close_parenthesis_animation
        )

        self.back_options_button = QPushButton(" ⟨")
        self.back_options_button.setFixedSize(36, 56)
        self.back_options_button.setStyleSheet(
            "background: transparent; border: none; color: white; font-size: 30px"
        )
        self.back_options_button.clicked.connect(self.show_calculator_menu)

        self.parentheses_page = QWidget()
        parentheses_page_layout = QHBoxLayout(self.parentheses_page)
        parentheses_page_layout.setContentsMargins(0, 0, 0, 0)
        parentheses_page_layout.setSpacing(6)
        parentheses_page_layout.setAlignment(Qt.AlignCenter)
        parentheses_page_layout.addWidget(self.back_options_button)
        parentheses_page_layout.addWidget(self.parentheses_panel)

        self.calculator_stack = QWidget()
        self.calculator_stack_layout = QStackedLayout(self.calculator_stack)
        self.calculator_stack_layout.setContentsMargins(0, 0, 0, 0)
        self.calculator_stack_layout.setStackingMode(QStackedLayout.StackAll)
        self.calculator_stack_layout.addWidget(self.keypad_page)
        self.calculator_stack_layout.addWidget(self.parentheses_page)
        self.calculator_stack_layout.setCurrentWidget(self.keypad_page)
        self.parentheses_page.hide()
        self.calculator_wipe = QFrame(self.calculator_stack)
        self.calculator_wipe.setStyleSheet(
            "background-color: black; border: none"
        )
        self.calculator_wipe.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.calculator_wipe_edge = QFrame(self.calculator_wipe)
        self.calculator_wipe_edge.setStyleSheet(
            "background: qlineargradient(x1:0, y1:0, x2:1, y2:0, "
            "stop:0 rgba(130, 210, 255, 0), "
            "stop:0.35 rgba(130, 210, 255, 45), "
            "stop:0.5 rgba(245, 252, 255, 235), "
            "stop:0.65 rgba(130, 210, 255, 45), "
            "stop:1 rgba(130, 210, 255, 0)); border: none"
        )
        self.calculator_wipe_edge.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.calculator_wipe.hide()
        self.calculator_wipe_switched = False

        self.main_content = QWidget()
        main_layout = QVBoxLayout(self.main_content)
        main_layout.addWidget(self.label2, alignment=Qt.AlignRight)
        main_layout.addLayout(display_row)
        main_layout.addWidget(self.calculator_stack, 1)
        main_layout.addWidget(self.close_parenthesis_area)
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(self.main_content)
        self.setStyleSheet("background-color: black")
        self.setWindowTitle("PiCalc settings test")

        self.error_toast = QPushButton("Cannot divide by zero", self)
        self.error_toast.setFixedSize(460, 56)
        self.error_toast.setStyleSheet(
            "background-color: #F4C633; color: black; border: none; "
            "border-radius: 8px; font-size: 18px; font-weight: normal"
        )
        self.error_toast.clicked.connect(self.handle_error_toast_click)
        self.error_toast.hide()
        self.error_toast_close_button = QPushButton("×", self)
        self.error_toast_close_button.setFixedSize(56, 56)
        self.error_toast_close_button.setStyleSheet(
            "background-color: #F4C633; color: black; border: none; "
            "border-radius: 8px; font-size: 24px; font-weight: normal"
        )
        self.error_toast_close_button.clicked.connect(self.dismiss_error_toast)
        self.error_toast_close_button.hide()
        self.error_toast_badge = QPushButton("+2", self)
        self.error_toast_badge.setFixedSize(56, 56)
        self.error_toast_badge.setStyleSheet(
            "background-color: #F4C633; color: black; border: none; "
            "border-radius: 8px; font-size: 18px; font-weight: normal"
        )
        self.error_toast_badge.clicked.connect(self.handle_error_toast_click)
        self.error_toast_badge.hide()
        self.error_toast_count = 0
        self.error_toast_dismissing = False
        self.error_toast_action = None
        self.error_toast_timer = QTimer(self)
        self.error_toast_timer.setSingleShot(True)
        self.error_toast_timer.timeout.connect(self.dismiss_error_toast)
        self.error_toast_animation = None

        keyboard_bindings = (
            *((str(digit), str(digit)) for digit in range(10)),
            (".", "."),
            (",", "."),
            ("+", "+"),
            ("-", "-"),
            ("Shift+9", "("),
            ("Shift+0", ")"),
            ("*", "×"),
            ("x", "×"),
            ("/", "÷"),
            ("Backspace", "⌫"),
            ("Delete", "AC"),
            ("Escape", "AC"),
            ("C", "AC"),
            ("=", "="),
            ("Return", "="),
            ("Enter", "="),
            ("F9", "+/-"),
        )
        self.keyboard_shortcuts = []
        for key_sequence, value in keyboard_bindings:
            shortcut = QShortcut(QKeySequence(key_sequence), self)
            shortcut.setContext(Qt.WindowShortcut)
            shortcut.activated.connect(
                lambda action=value: self.handle_keyboard_action(action)
            )
            self.keyboard_shortcuts.append(shortcut)

        self.showFullScreen()
        self.update_button_sizes()
        self.init_tutorial()
        application = QApplication.instance()
        if application is not None:
            application.installEventFilter(self)

    def init_tutorial(self):
        self.tutorial_marker = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            ".PiCalc_seen",
        )
        self.tutorial_always_marker = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            ".PiCalc_TutorialAlways",
        )
        self.tutorial_index = 0
        self.welcome_enter_animation = None
        self.tutorial_enter_animation = None
        self.tutorial_exit_animation = None
        self.tutorial_highlight_animation = None
        self.tutorial_card_animation = None
        self.tutorial_steps = [
            (
                lambda: next(
                    button for button in self.buttons if button.text() == "1"
                ),
                "Number buttons",
                "Tap the number buttons to enter values. You can also type numbers with your keyboard.",
            ),
            (
                lambda: next(
                    button for button in self.buttons
                    if button.text() == "+"
                ),
                "Operators",
                "Use +, -, ×, and ÷ to build a calculation.",
            ),
            (
                lambda: next(
                    button for button in self.buttons
                    if button.text() == "="
                ),
                "Equals",
                "Press = or Enter to calculate. Press = again to repeat the calculation using the answer.",
            ),
            (
                lambda: next(
                    button for button in self.buttons
                    if button.text() == "AC"
                ),
                "Clear",
                "AC clears the current calculation and resets the display.",
            ),
            (
                lambda: next(
                    button for button in self.buttons
                    if button.text() == "⌫"
                ),
                "Delete",
                "⌫ deletes the final character from the expression.",
            ),
            (
                lambda: self.history_button,
                "History",
                "The timer button opens recent successful calculations.",
            ),
            (
                lambda: self.settings_button,
                "Settings",
                "The gear button opens view, formatting, and E-ink settings.",
            ),
            (
                lambda: self.power_button,
                "Power",
                "The power button opens shutdown, restart, sleep, and exit options.",
            ),
            (
                lambda: self.more_options_button,
                "More options",
                "Move near or tap this > button to open the parenthesis menu.",
            ),
        ]

        self.welcome_overlay = QWidget(self)
        self.welcome_overlay.setStyleSheet("background: rgba(0, 0, 0, 235)")
        welcome_layout = QVBoxLayout(self.welcome_overlay)
        welcome_layout.setContentsMargins(24, 24, 24, 24)
        welcome_layout.setAlignment(Qt.AlignCenter)

        welcome_card = QFrame(self.welcome_overlay)
        self.welcome_card = welcome_card
        welcome_card.setFixedSize(460, 260)
        welcome_card.setStyleSheet(
            "QFrame { background: #303030; border: none; "
            "border-radius: 0px; }"
        )
        card_layout = QVBoxLayout(welcome_card)
        card_layout.setContentsMargins(28, 24, 28, 24)
        card_layout.setSpacing(14)

        welcome_title = QLabel("Welcome to PiCalc!")
        welcome_title.setAlignment(Qt.AlignCenter)
        welcome_title.setStyleSheet(
            "color: white; background: transparent; border: none; "
            "border-radius: 0px; font-size: 32px; font-weight: bold;"
        )
        welcome_description = QLabel(
            "Take a quick tour of how to use PiCalc!"
        )
        welcome_description.setAlignment(Qt.AlignCenter)
        welcome_description.setWordWrap(True)
        welcome_description.setStyleSheet(
            "color: #D8D8D8; background: transparent; border: none; "
            "border-radius: 0px; font-size: 18px;"
        )
        card_layout.addWidget(welcome_title)
        card_layout.addWidget(welcome_description)
        card_layout.addStretch()

        welcome_buttons = QHBoxLayout()
        welcome_buttons.setSpacing(12)
        welcome_skip = QPushButton("Skip")
        welcome_skip.setFixedHeight(46)
        welcome_skip.setStyleSheet(
            "QPushButton { background: transparent; border: 1px solid #777777; "
            "border-radius: 23px; color: white; font-size: 18px; }"
        )
        welcome_skip.clicked.connect(self.skip_tutorial)
        welcome_start = QPushButton("Start Tutorial")
        welcome_start.setFixedHeight(46)
        welcome_start.setStyleSheet(
            "QPushButton { background: #F4C633; border: none; "
            "border-radius: 23px; color: black; font-size: 18px; "
            "font-weight: bold; }"
        )
        welcome_start.clicked.connect(self.start_tutorial)
        welcome_buttons.addWidget(welcome_skip)
        welcome_buttons.addWidget(welcome_start)
        card_layout.addLayout(welcome_buttons)
        welcome_layout.addWidget(welcome_card)
        self.welcome_overlay.hide()

        self.tutorial_overlay = QWidget(self)
        self.tutorial_overlay.setAttribute(Qt.WA_TransparentForMouseEvents, False)
        self.tutorial_overlay.setStyleSheet("background: rgba(0, 0, 0, 170)")
        self.tutorial_overlay.hide()

        self.tutorial_highlight = QFrame(self.tutorial_overlay)
        self.tutorial_highlight.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.tutorial_highlight.setStyleSheet(
            "QFrame { background: transparent; border: 4px solid #F4C633; "
            "border-radius: 24px; }"
        )
        self.tutorial_highlight.hide()

        self.tutorial_card = QFrame(self.tutorial_overlay)
        self.tutorial_card.setFixedWidth(430)
        self.tutorial_card.setStyleSheet(
            "QFrame { background: #303030; border: none; "
            "border-radius: 0px; }"
        )
        tutorial_layout = QVBoxLayout(self.tutorial_card)
        tutorial_layout.setContentsMargins(20, 16, 20, 16)
        tutorial_layout.setSpacing(10)
        self.tutorial_title = QLabel()
        self.tutorial_title.setStyleSheet(
            "color: #F4C633; background: transparent; border: none; "
            "border-radius: 0px; font-size: 22px; font-weight: bold;"
        )
        self.tutorial_description = QLabel()
        self.tutorial_description.setWordWrap(True)
        self.tutorial_description.setMinimumHeight(48)
        self.tutorial_description.setStyleSheet(
            "color: white; background: transparent; border: none; "
            "border-radius: 0px; font-size: 16px;"
        )
        tutorial_layout.addWidget(self.tutorial_title)
        tutorial_layout.addWidget(self.tutorial_description)

        tutorial_buttons = QHBoxLayout()
        tutorial_buttons.setSpacing(10)
        self.tutorial_skip_button = QPushButton("Skip")
        self.tutorial_skip_button.setFixedHeight(42)
        self.tutorial_skip_button.setFixedWidth(76)
        self.tutorial_skip_button.setStyleSheet(
            "QPushButton { background: transparent; border: 1px solid #777777; "
            "border-radius: 21px; color: white; font-size: 16px; padding: 0 16px; }"
        )
        self.tutorial_skip_button.clicked.connect(self.skip_tutorial)
        self.tutorial_back_button = QPushButton("Back")
        self.tutorial_back_button.setFixedHeight(42)
        self.tutorial_back_button.setFixedWidth(76)
        self.tutorial_back_button.setStyleSheet(
            "QPushButton { background: transparent; border: 1px solid #777777; "
            "border-radius: 21px; color: white; font-size: 16px; padding: 0 16px; }"
        )
        self.tutorial_back_button.clicked.connect(self.tutorial_back)
        self.tutorial_next_button = QPushButton("Next")
        self.tutorial_next_button.setFixedHeight(42)
        self.tutorial_next_button.setFixedWidth(76)
        self.tutorial_next_button.setStyleSheet(
            "QPushButton { background: #F4C633; border: none; "
            "border-radius: 21px; color: black; font-size: 16px; padding: 0 16px; "
            "font-weight: bold; }"
        )
        self.tutorial_next_button.clicked.connect(self.tutorial_next)
        tutorial_buttons.addWidget(self.tutorial_skip_button)
        tutorial_buttons.addStretch()
        tutorial_buttons.addWidget(self.tutorial_back_button)
        tutorial_buttons.addWidget(self.tutorial_next_button)
        tutorial_layout.addLayout(tutorial_buttons)
        self.tutorial_card.hide()

        if (
            os.path.exists(self.tutorial_always_marker)
            or not os.path.exists(self.tutorial_marker)
        ):
            QTimer.singleShot(100, self.show_welcome_tutorial)

    def show_welcome_tutorial(self):
        self.welcome_overlay.setGeometry(self.rect())
        self.welcome_overlay.show()
        self.welcome_overlay.raise_()
        card_target = self.welcome_card.geometry()
        card_start = QRect(
            card_target.x(),
            self.height(),
            card_target.width(),
            card_target.height(),
        )
        if self.welcome_enter_animation is not None:
            self.welcome_enter_animation.stop()
        self.welcome_enter_animation = QPropertyAnimation(
            self.welcome_card, b"geometry", self
        )
        self.welcome_enter_animation.setDuration(
            self.animation_duration(360)
        )
        self.welcome_enter_animation.setEasingCurve(
            QEasingCurve.OutCubic
        )
        self.welcome_enter_animation.setStartValue(card_start)
        self.welcome_enter_animation.setEndValue(card_target)
        self.welcome_card.setGeometry(card_start)
        self.welcome_enter_animation.start()

    def start_tutorial(self):
        if self.welcome_enter_animation is not None:
            self.welcome_enter_animation.stop()
        self.tutorial_overlay.setGeometry(self.rect())
        self.tutorial_overlay.show()
        self.tutorial_overlay.raise_()
        self.tutorial_card.show()
        self.tutorial_card.raise_()
        self.tutorial_highlight.show()
        self.tutorial_highlight.raise_()
        self.tutorial_index = 0
        self.show_tutorial_step()
        welcome_exit = QPropertyAnimation(
            self.welcome_card, b"geometry", self
        )
        welcome_exit.setDuration(self.animation_duration(300))
        welcome_exit.setEasingCurve(QEasingCurve.InCubic)
        welcome_exit.setStartValue(self.welcome_card.geometry())
        welcome_exit.setEndValue(
            QRect(
                self.welcome_card.x(),
                self.height(),
                self.welcome_card.width(),
                self.welcome_card.height(),
            )
        )
        welcome_exit.finished.connect(self.welcome_overlay.hide)
        welcome_exit.start()
        self.welcome_enter_animation = welcome_exit

    def skip_tutorial(self):
        try:
            with open(self.tutorial_marker, "w", encoding="utf-8") as marker:
                marker.write("seen")
        except OSError:
            pass
        if self.tutorial_exit_animation is not None:
            self.tutorial_exit_animation.stop()
        exit_group = QParallelAnimationGroup(self)

        if self.welcome_overlay.isVisible():
            welcome_exit = QPropertyAnimation(
                self.welcome_card, b"geometry"
            )
            welcome_exit.setDuration(self.animation_duration(300))
            welcome_exit.setEasingCurve(QEasingCurve.InCubic)
            welcome_exit.setStartValue(self.welcome_card.geometry())
            welcome_exit.setEndValue(
                QRect(
                    self.welcome_card.x(),
                    self.height(),
                    self.welcome_card.width(),
                    self.welcome_card.height(),
                )
            )
            exit_group.addAnimation(welcome_exit)

        if self.tutorial_overlay.isVisible():
            card_exit = QPropertyAnimation(
                self.tutorial_card, b"geometry"
            )
            card_exit.setDuration(self.animation_duration(300))
            card_exit.setEasingCurve(QEasingCurve.InCubic)
            card_exit.setStartValue(self.tutorial_card.geometry())
            card_exit.setEndValue(
                QRect(
                    self.tutorial_card.x(),
                    self.height(),
                    self.tutorial_card.width(),
                    self.tutorial_card.height(),
                )
            )
            exit_group.addAnimation(card_exit)

        exit_group.finished.connect(self.finish_tutorial_exit)
        self.tutorial_exit_animation = exit_group
        if exit_group.animationCount() == 0:
            self.finish_tutorial_exit()
        else:
            exit_group.start()

    def finish_tutorial_exit(self):
        self.welcome_overlay.hide()
        self.tutorial_overlay.hide()
        self.tutorial_card.hide()
        self.tutorial_highlight.hide()

    def tutorial_back(self):
        if self.tutorial_index > 0:
            self.tutorial_index -= 1
            self.show_tutorial_step()

    def tutorial_next(self):
        if self.tutorial_index >= len(self.tutorial_steps) - 1:
            self.skip_tutorial()
            return
        self.tutorial_index += 1
        self.show_tutorial_step()

    def show_tutorial_step(self):
        target_getter, title, description = self.tutorial_steps[
            self.tutorial_index
        ]
        target = target_getter()
        target.raise_()
        target_rect = target.geometry()
        global_top_left = target.mapToGlobal(target.rect().topLeft())
        local_top_left = self.tutorial_overlay.mapFromGlobal(global_top_left)
        target_rect.moveTopLeft(local_top_left)
        padding = 8
        highlight_rect = target_rect.adjusted(
            -padding, -padding, padding, padding
        )
        if self.tutorial_highlight_animation is not None:
            self.tutorial_highlight_animation.stop()
        highlight_animation = QPropertyAnimation(
            self.tutorial_highlight, b"geometry", self
        )
        highlight_animation.setDuration(self.animation_duration(300))
        highlight_animation.setEasingCurve(QEasingCurve.OutCubic)
        highlight_animation.setStartValue(self.tutorial_highlight.geometry())
        highlight_animation.setEndValue(highlight_rect)
        self.tutorial_highlight_animation = highlight_animation
        if self.tutorial_highlight.isHidden():
            self.tutorial_highlight.setGeometry(highlight_rect)
        else:
            highlight_animation.start()

        self.tutorial_title.setText(title)
        self.tutorial_description.setText(description)
        self.tutorial_back_button.setEnabled(self.tutorial_index > 0)
        self.tutorial_next_button.setText(
            "Finish"
            if self.tutorial_index == len(self.tutorial_steps) - 1
            else "Next"
        )
        self.tutorial_card.adjustSize()
        card_height = self.tutorial_card.height()
        card_width = self.tutorial_card.width()
        card_x = highlight_rect.center().x() - card_width // 2
        card_x = max(
            12, min(card_x, self.width() - card_width - 12)
        )
        card_y = highlight_rect.bottom() + 12
        if card_y + card_height > self.height() - 12:
            card_y = highlight_rect.top() - card_height - 12
        card_y = max(12, card_y)
        card_rect = QRect(card_x, card_y, card_width, card_height)
        if self.tutorial_card_animation is not None:
            self.tutorial_card_animation.stop()
        card_animation = QPropertyAnimation(
            self.tutorial_card, b"geometry", self
        )
        card_animation.setDuration(self.animation_duration(300))
        card_animation.setEasingCurve(QEasingCurve.OutCubic)
        card_animation.setStartValue(self.tutorial_card.geometry())
        card_animation.setEndValue(card_rect)
        self.tutorial_card_animation = card_animation
        if self.tutorial_card.isHidden():
            self.tutorial_card.setGeometry(card_rect)
        else:
            card_animation.start()
        self.tutorial_card.raise_()

    def eventFilter(self, watched, event):
        if (
            not self.touchscreen_available
            and event.type() == QEvent.MouseMove
        ):
            self.update_more_options_opacity(event.globalPos())
        return super().eventFilter(watched, event)

    def update_more_options_opacity(self, cursor_position):
        if self.touchscreen_available:
            return

        if self.e_ink_mode:
            self.more_options_opacity_animation.stop()
            self.more_options_opacity_effect.setOpacity(1.0)
            self.more_options_glow_effect.setBlurRadius(0)
            self.more_options_glow_effect.setColor(QColor(255, 255, 255, 0))
            return

        button_rect = QRect(
            self.more_options_button.mapToGlobal(QPoint(0, 0)),
            self.more_options_button.size(),
        )
        delta_x = max(
            button_rect.left() - cursor_position.x(),
            0,
            cursor_position.x() - button_rect.right(),
        )
        delta_y = max(
            button_rect.top() - cursor_position.y(),
            0,
            cursor_position.y() - button_rect.bottom(),
        )
        distance = math.hypot(delta_x, delta_y)
        target_opacity = max(0.0, 1.0 - distance / 180.0)
        glow_strength = max(0.0, 1.0 - distance / 96.0)
        self.more_options_glow_effect.setBlurRadius(54.0 * glow_strength)
        self.more_options_glow_effect.setColor(
            QColor(255, 255, 255, round(255 * glow_strength))
        )

        animation = self.more_options_opacity_animation
        animation.stop()
        animation.setStartValue(self.more_options_opacity_effect.opacity())
        animation.setEndValue(target_opacity)
        animation.setDuration(self.animation_duration(120))
        animation.start()

    def handle_keyboard_action(self, value):
        if self.goodbye_overlay.isVisible() or self.power_blackout_overlay.isVisible():
            return
        if self.power_confirmation_overlay.isVisible():
            if value == "=":
                focused_widget = QApplication.focusWidget()
                if focused_widget in (
                    self.power_yes_button,
                    self.power_no_button,
                ):
                    focused_widget.click()
                else:
                    self.accept_power_action()
            elif value == "AC":
                self.cancel_power_confirmation()
            return
        if self.settings_overlay.isVisible():
            if value == "AC":
                if self.settings_stack_layout.currentWidget() is self.settings_page:
                    self.close_settings()
                elif self.settings_stack_layout.currentWidget() is self.power_page:
                    self.close_settings()
                else:
                    self.show_settings_menu()
            elif value == "=":
                focused_widget = QApplication.focusWidget()
                if isinstance(focused_widget, QPushButton):
                    focused_widget.click()
            return
        self.press_button(value)

    def toggle_settings(self):
        if self.settings_overlay.isVisible():
            self.close_settings()
        else:
            self.open_menu_page(self.settings_page)

    def toggle_power_menu(self):
        if self.settings_overlay.isVisible():
            self.close_settings()
        else:
            self.open_menu_page(self.power_page)

    def show_history_menu(self):
        self.refresh_history_list()
        self.open_menu_page(self.history_page)

    def show_parentheses_menu(self):
        self.animate_calculator_menu(self.parentheses_page, from_left=True)

    def show_calculator_menu(self):
        self.animate_calculator_menu(self.keypad_page, from_left=False)

    def animate_calculator_menu(self, next_page, from_left):
        current_page = self.calculator_stack_layout.currentWidget()
        if next_page is current_page:
            return
        if (
            self.more_options_animation is not None
            and self.more_options_animation.state() == QPropertyAnimation.Running
        ):
            return

        if self.animation_duration(300) == 0:
            next_page.show()
            self.calculator_stack_layout.setCurrentWidget(next_page)
            current_page.hide()
            next_page.setGeometry(self.calculator_stack.rect())
            self.update_button_sizes()
            return

        width = self.calculator_stack.width()
        height = self.calculator_stack.height()
        if from_left:
            start = QRect(-width, 0, width, height)
            end = QRect(width, 0, width, height)
        else:
            start = QRect(width, 0, width, height)
            end = QRect(-width, 0, width, height)

        next_page.setGeometry(self.calculator_stack.rect())
        next_page.show()
        self.calculator_wipe.setGeometry(start)
        edge_width = min(96, width)
        edge_x = width - edge_width if from_left else 0
        self.calculator_wipe_edge.setGeometry(
            edge_x, 0, edge_width, height
        )
        self.calculator_wipe.show()
        self.calculator_wipe.raise_()
        self.calculator_wipe_edge.raise_()
        self.calculator_wipe_switched = False

        animation = QPropertyAnimation(
            self.calculator_wipe, b"pos", self
        )
        animation.setDuration(self.animation_duration(1200))
        animation.setEasingCurve(QEasingCurve.InOutCubic)
        animation.setStartValue(QPoint(start.x(), start.y()))
        animation.setEndValue(QPoint(end.x(), end.y()))
        animation.valueChanged.connect(
            lambda position: self.switch_calculator_page_under_wipe(
                position, next_page, from_left
            )
        )
        animation.finished.connect(
            lambda: self.finish_calculator_menu_transition(
                current_page, next_page
            )
        )
        self.more_options_animation = animation
        animation.start()

    def finish_calculator_menu_transition(self, old_page, new_page):
        self.calculator_stack_layout.setCurrentWidget(new_page)
        old_page.hide()
        old_page.setGeometry(self.calculator_stack.rect())
        new_page.setGeometry(self.calculator_stack.rect())
        self.calculator_wipe.hide()
        self.calculator_wipe.setGeometry(self.calculator_stack.rect())
        self.update_button_sizes()

    def switch_calculator_page_under_wipe(self, position, next_page, from_left):
        if self.calculator_wipe_switched:
            return
        covered = position.x() >= 0 if from_left else position.x() <= 0
        if covered:
            self.calculator_stack_layout.setCurrentWidget(next_page)
            next_page.raise_()
            self.calculator_wipe.raise_()
            self.calculator_wipe_switched = True

    def refresh_history_list(self):
        self.history_list.clear()
        self.history_empty_label.setVisible(not self.calculation_history)
        for expression, result in self.calculation_history:
            item = QListWidgetItem(
                f"{expression} = {self.format_result(result)}"
            )
            item.setData(Qt.UserRole, expression)
            item.setData(Qt.UserRole + 1, result)
            self.history_list.addItem(item)

    def clear_history(self):
        if not self.calculation_history:
            self.show_error_toast("Nothing to clear")
            return
        self.calculation_history.clear()
        self.refresh_history_list()

    def restore_history_item(self, item):
        expression = item.data(Qt.UserRole)
        result = item.data(Qt.UserRole + 1)
        self.label2.setText(expression)
        self.last_result = result
        self.last_operation = None
        self.set_display_text(self.format_result(result))
        self.close_settings()

    def power_dialog_target_geometry(self):
        return QRect(
            (self.width() - self.power_dialog.width()) // 2,
            (self.height() - self.power_dialog.height()) // 2,
            self.power_dialog.width(),
            self.power_dialog.height(),
        )

    def confirm_power_action(self, prompt_action, callback):
        self.pending_power_action = callback
        self.pending_power_action_name = prompt_action
        self.power_action_in_progress = False
        self.power_confirmation_label.setText(
            f"Do you want to {prompt_action}?"
        )
        self.power_confirmation_label.setWordWrap(True)
        self.power_yes_button.setEnabled(True)
        self.power_no_button.setEnabled(True)
        self.power_confirmation_overlay.setGeometry(self.rect())
        self.power_dialog.setFixedSize(
            min(460, max(280, self.width() - 32)),
            210,
        )
        target = self.power_dialog_target_geometry()
        start = QRect(target.x(), self.height(), target.width(), target.height())
        self.power_dialog.setGeometry(start)
        self.power_confirmation_overlay.show()
        self.power_confirmation_overlay.raise_()
        self.power_dialog.show()

        animation = QPropertyAnimation(self.power_dialog, b"geometry", self)
        animation.setDuration(self.animation_duration(300))
        animation.setEasingCurve(QEasingCurve.OutCubic)
        animation.setStartValue(start)
        animation.setEndValue(target)
        self.power_confirmation_animation = animation
        animation.start()

    def cancel_power_confirmation(self):
        if self.pending_power_action is None or self.power_action_in_progress:
            return
        self.power_action_in_progress = True
        self.power_yes_button.setEnabled(False)
        self.power_no_button.setEnabled(False)
        if self.power_confirmation_animation is not None:
            self.power_confirmation_animation.stop()
        current = self.power_dialog.geometry()
        target = QRect(
            current.x(),
            self.height(),
            current.width(),
            current.height(),
        )
        animation = QPropertyAnimation(self.power_dialog, b"geometry", self)
        animation.setDuration(self.animation_duration(200))
        animation.setEasingCurve(QEasingCurve.InCubic)
        animation.setStartValue(current)
        animation.setEndValue(target)
        animation.finished.connect(self.finish_power_confirmation_cancel)
        self.power_confirmation_animation = animation
        animation.start()

    def finish_power_confirmation_cancel(self):
        self.power_confirmation_overlay.hide()
        self.pending_power_action = None
        self.pending_power_action_name = None
        self.power_action_in_progress = False
        self.power_yes_button.setEnabled(True)
        self.power_no_button.setEnabled(True)

    def accept_power_action(self):
        if self.pending_power_action is None or self.power_action_in_progress:
            return
        self.power_action_in_progress = True
        self.power_yes_button.setEnabled(False)
        self.power_no_button.setEnabled(False)
        if self.power_confirmation_animation is not None:
            self.power_confirmation_animation.stop()
        self.power_confirmation_overlay.hide()
        self.goodbye_animation = QParallelAnimationGroup(self)
        for widget in (self.main_content, self.settings_overlay):
            blur_effect = QGraphicsBlurEffect(widget)
            blur_effect.setBlurRadius(0)
            widget.setGraphicsEffect(blur_effect)
            blur_animation = QPropertyAnimation(
                blur_effect, b"blurRadius", self.goodbye_animation
            )
            blur_animation.setDuration(self.animation_duration(500))
            blur_animation.setEasingCurve(QEasingCurve.InOutCubic)
            blur_animation.setStartValue(0)
            blur_animation.setEndValue(16)
            self.goodbye_animation.addAnimation(blur_animation)
        opacity_effect = QGraphicsOpacityEffect(self.goodbye_label)
        opacity_effect.setOpacity(0)
        self.goodbye_label.setGraphicsEffect(opacity_effect)
        text_animation = QPropertyAnimation(
            opacity_effect, b"opacity", self.goodbye_animation
        )
        text_animation.setDuration(self.animation_duration(500))
        text_animation.setEasingCurve(QEasingCurve.InOutCubic)
        text_animation.setStartValue(0)
        text_animation.setEndValue(1)
        self.goodbye_animation.addAnimation(text_animation)
        self.goodbye_overlay.setGeometry(self.rect())
        self.goodbye_overlay.show()
        self.goodbye_overlay.raise_()
        self.goodbye_animation.finished.connect(self.schedule_power_blackout)
        self.goodbye_animation.start()

    def schedule_power_blackout(self):
        QTimer.singleShot(3000, self.start_power_blackout)

    def start_power_blackout(self):
        if self.pending_power_action is None:
            return
        self.power_blackout_overlay.setGeometry(0, 0, 0, self.height())
        self.power_blackout_overlay.show()
        self.power_blackout_overlay.raise_()
        animation = QPropertyAnimation(
            self.power_blackout_overlay, b"geometry", self
        )
        animation.setDuration(self.animation_duration(700))
        animation.setEasingCurve(QEasingCurve.InOutCubic)
        animation.setStartValue(self.power_blackout_overlay.geometry())
        animation.setEndValue(self.rect())
        animation.finished.connect(self.execute_confirmed_power_action)
        self.power_blackout_animation = animation
        animation.start()

    def execute_confirmed_power_action(self):
        callback = self.pending_power_action
        action_name = self.pending_power_action_name
        self.pending_power_action = None
        self.pending_power_action_name = None
        if callback is None:
            return
        if not callback():
            self.restore_power_interface()
        elif action_name == "sleep":
            self.restore_power_interface()

    def restore_power_interface(self):
        self.power_blackout_overlay.hide()
        self.goodbye_overlay.hide()
        if self.goodbye_animation is not None:
            self.goodbye_animation.stop()
        self.main_content.setGraphicsEffect(None)
        self.settings_overlay.setGraphicsEffect(None)
        self.goodbye_label.setGraphicsEffect(None)
        self.power_action_in_progress = False
        self.power_yes_button.setEnabled(True)
        self.power_no_button.setEnabled(True)
        self.open_menu_page(self.power_page)

    def exit_program(self):
        QApplication.quit()
        return True

    def shutdown_computer(self):
        return self.run_platform_power_command("/s", "poweroff", "shut down")

    def restart_computer(self):
        return self.run_platform_power_command("/r", "reboot", "restart")

    def run_platform_power_command(self, windows_switch, linux_action, action):
        if sys.platform == "win32":
            command = ["shutdown.exe", windows_switch, "/t", "0"]
            command_options = {"creationflags": subprocess.CREATE_NO_WINDOW}
        elif sys.platform.startswith("linux"):
            command = self.linux_power_command(linux_action)
            if command is None:
                self.show_power_action_error(
                    action, "No supported Linux power command was found."
                )
                return False
            command_options = {}
        else:
            self.show_power_action_error(
                action, f"Power actions are not supported on {sys.platform}."
            )
            return False

        try:
            subprocess.run(command, check=True, **command_options)
        except (OSError, subprocess.CalledProcessError) as error:
            self.show_power_action_error(action, str(error))
            return False
        return True

    def linux_power_command(self, action):
        systemctl = shutil.which("systemctl")
        if systemctl is not None:
            return [systemctl, action]

        loginctl = shutil.which("loginctl")
        if loginctl is not None:
            return [loginctl, action]

        if action in ("poweroff", "reboot"):
            shutdown = shutil.which("shutdown")
            if shutdown is not None:
                switch = "-h" if action == "poweroff" else "-r"
                return [shutdown, switch, "now"]
        elif action == "suspend":
            pm_suspend = shutil.which("pm-suspend")
            if pm_suspend is not None:
                return [pm_suspend]
        return None

    def sleep_computer(self):
        if sys.platform.startswith("linux"):
            return self.run_platform_power_command(None, "suspend", "sleep")
        if sys.platform != "win32":
            self.show_power_action_error(
                "sleep", f"Sleep is not supported on {sys.platform}."
            )
            return False

        try:
            set_suspend_state = ctypes.WinDLL(
                "PowrProf", use_last_error=True
            ).SetSuspendState
            set_suspend_state.argtypes = (
                ctypes.c_ubyte,
                ctypes.c_ubyte,
                ctypes.c_ubyte,
            )
            set_suspend_state.restype = ctypes.c_ubyte
            if not set_suspend_state(0, 0, 0):
                error_code = ctypes.get_last_error()
                error_message = (
                    ctypes.FormatError(error_code).strip()
                    if error_code
                    else "Windows did not accept the sleep request."
                )
                self.show_power_action_error("sleep", error_message)
                return False
        except (AttributeError, OSError) as error:
            self.show_power_action_error("sleep", str(error))
            return False
        return True

    def show_power_action_error(self, action, details):
        QMessageBox.critical(
            self,
            "Power action failed",
            f"Could not {action} the computer.\n{details}",
        )

    def open_menu_page(self, page):
        if self.settings_page_animation is not None:
            self.settings_page_animation.stop()
        self.settings_stack.setEnabled(True)
        for menu_page in self.settings_pages:
            menu_page.setGeometry(self.settings_stack.rect())
            menu_page.setVisible(menu_page is page)
        self.settings_stack_layout.setCurrentWidget(page)
        self.settings_overlay.setGeometry(0, 0, self.width(), 0)
        self.settings_overlay.show()
        self.settings_overlay.raise_()
        self.animate_settings_overlay(QRect(0, 0, self.width(), self.height()))

    def show_view_menu(self):
        self.animate_settings_page(self.view_page, upward=True)

    def show_formatting_menu(self):
        self.animate_settings_page(self.formatting_page, upward=True)

    def show_e_ink_menu(self):
        self.animate_settings_page(self.e_ink_page, upward=True)

    def show_tutorial_menu(self):
        self.animate_settings_page(self.tutorial_page, upward=True)

    def start_tutorial_from_settings(self):
        self.close_settings()
        QTimer.singleShot(
            self.animation_duration(320),
            self.start_tutorial,
        )

    def set_tutorial_always_on_start(self, enabled, show_message=True):
        already_set = os.path.exists(self.tutorial_always_marker) == enabled
        self.close_settings()
        if already_set:
            status = "enabled" if enabled else "disabled"
            self.show_error_toast(
                f"Tutorial is already always {status} on start"
            )
            return

        try:
            if enabled:
                with open(
                    self.tutorial_always_marker,
                    "w",
                    encoding="utf-8",
                ) as marker:
                    marker.write("enabled")
            elif os.path.exists(self.tutorial_always_marker):
                os.remove(self.tutorial_always_marker)
        except OSError as error:
            self.show_error_toast(
                f"Could not update tutorial setting: {error}"
            )
            return

        if not show_message:
            return
        if enabled:
            message = "Enabled tutorial always on start, click to disable"
            opposite = False
        else:
            message = "Disabled tutorial always on start, click to enable"
            opposite = True
        self.show_error_toast(
            message,
            on_click=lambda: self.set_tutorial_always_on_start(
                opposite,
                show_message=True,
            ),
        )

    def show_settings_menu(self):
        self.animate_settings_page(self.settings_page, upward=False)

    def animate_settings_page(self, next_page, upward):
        current_page = self.settings_stack_layout.currentWidget()
        if next_page is current_page:
            return

        width = self.settings_stack.width()
        height = self.settings_stack.height()
        if upward:
            current_end = QRect(0, -height, width, height)
            next_start = QRect(0, height, width, height)
        else:
            current_end = QRect(0, height, width, height)
            next_start = QRect(0, -height, width, height)

        next_page.setGeometry(next_start)
        next_page.show()
        next_page.raise_()
        self.settings_stack.setEnabled(False)

        animation_group = QParallelAnimationGroup(self)
        current_animation = QPropertyAnimation(current_page, b"geometry")
        current_animation.setDuration(self.animation_duration(300))
        current_animation.setEasingCurve(QEasingCurve.OutCubic)
        current_animation.setStartValue(current_page.geometry())
        current_animation.setEndValue(current_end)
        next_animation = QPropertyAnimation(next_page, b"geometry")
        next_animation.setDuration(self.animation_duration(300))
        next_animation.setEasingCurve(QEasingCurve.OutCubic)
        next_animation.setStartValue(next_start)
        next_animation.setEndValue(QRect(0, 0, width, height))
        animation_group.addAnimation(current_animation)
        animation_group.addAnimation(next_animation)
        animation_group.finished.connect(
            lambda: self.finish_settings_page_transition(current_page, next_page)
        )
        self.settings_page_animation = animation_group
        animation_group.start()

    def finish_settings_page_transition(self, old_page, new_page):
        self.settings_stack_layout.setCurrentWidget(new_page)
        old_page.hide()
        old_page.setGeometry(self.settings_stack.rect())
        new_page.setGeometry(self.settings_stack.rect())
        self.settings_stack.setEnabled(True)

    def close_settings(self):
        if not self.settings_overlay.isVisible():
            return
        self.animate_settings_overlay(QRect(0, 0, self.width(), 0), close_when_finished=True)

    def animate_settings_overlay(self, target_geometry, close_when_finished=False):
        if self.settings_animation is not None:
            self.settings_animation.stop()
        animation = QPropertyAnimation(self.settings_overlay, b"geometry", self)
        animation.setDuration(self.animation_duration(300))
        animation.setEasingCurve(QEasingCurve.OutCubic)
        animation.setStartValue(self.settings_overlay.geometry())
        animation.setEndValue(target_geometry)
        if close_when_finished:
            animation.finished.connect(self.settings_overlay.hide)
        self.settings_animation = animation
        animation.start()

    def set_view_mode(self, mode):
        previous_mode = self.view_mode
        self.view_mode = mode
        self.update_button_sizes()
        self.close_settings()
        if previous_mode == mode:
            self.show_error_toast(
                f"Viewing style is already set to {mode.capitalize()}"
            )
        else:
            self.show_error_toast(
                f"Viewing style set to {mode.capitalize()}, click to go back",
                on_click=lambda: self.restore_view_mode(previous_mode),
            )

    def restore_view_mode(self, mode):
        self.view_mode = mode
        self.update_button_sizes()

    def set_formatting_enabled(self, enabled, show_message=True):
        already_set = self.formatting_enabled == enabled
        self.formatting_enabled = enabled
        if self.last_result is not None:
            self.set_display_text(self.format_result(self.last_result))
        if not show_message:
            return

        self.close_settings()
        if already_set:
            status = "enabled" if enabled else "disabled"
            self.show_error_toast(f"Formatting is already {status}")
            return

        if enabled:
            message = "Formatting is enabled, click to disable"
        else:
            message = "Formatting is disabled, click to enable"
        self.show_error_toast(
            message,
            on_click=lambda: self.set_formatting_enabled(
                not enabled,
                show_message=False,
            ),
        )

    def set_e_ink_mode(self, enabled, show_message=True):
        already_set = self.e_ink_mode == enabled
        self.e_ink_mode = enabled
        self.update_more_options_opacity(QCursor.pos())
        self.update_close_parenthesis_button()
        if not show_message:
            return

        self.close_settings()
        if already_set:
            status = "on" if enabled else "off"
            self.show_error_toast(f"E-ink mode is already {status}")
            return

        status = "on" if enabled else "off"
        opposite = "off" if enabled else "on"
        self.show_error_toast(
            f"E-ink mode is {status}, click to turn {opposite}",
            on_click=lambda: self.set_e_ink_mode(
                not enabled,
                show_message=False,
            ),
        )

    def animation_duration(self, normal_duration):
        return 0 if self.e_ink_mode else normal_duration

    def format_result(self, result):
        result_text = str(result)
        if self.formatting_enabled and isinstance(result, float):
            rounded_result = Decimal(format(result, ".15g"))
            if rounded_result.is_finite():
                result_text = format(rounded_result, "f")
                if "." in result_text:
                    result_text = result_text.rstrip("0").rstrip(".")
        return result_text

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_button_sizes()
        if hasattr(self, "welcome_overlay") and self.welcome_overlay.isVisible():
            self.welcome_overlay.setGeometry(self.rect())
        if hasattr(self, "tutorial_overlay") and self.tutorial_overlay.isVisible():
            self.tutorial_overlay.setGeometry(self.rect())
            self.show_tutorial_step()
        if hasattr(self, "settings_overlay") and self.settings_overlay.isVisible():
            if (
                self.settings_animation is None
                or self.settings_animation.state() != QPropertyAnimation.Running
            ):
                self.settings_overlay.setGeometry(self.rect())
        if (
            hasattr(self, "power_confirmation_overlay")
            and self.power_confirmation_overlay.isVisible()
        ):
            self.power_confirmation_overlay.setGeometry(self.rect())
            if (
                self.power_confirmation_animation is not None
                and self.power_confirmation_animation.state()
                == QPropertyAnimation.Running
            ):
                self.power_confirmation_animation.stop()
            self.power_dialog.setGeometry(self.power_dialog_target_geometry())
        if hasattr(self, "goodbye_overlay") and self.goodbye_overlay.isVisible():
            self.goodbye_overlay.setGeometry(self.rect())
        if (
            hasattr(self, "power_blackout_overlay")
            and self.power_blackout_overlay.isVisible()
            and (
                self.power_blackout_animation is None
                or self.power_blackout_animation.state()
                != QPropertyAnimation.Running
            )
        ):
            self.power_blackout_overlay.setGeometry(self.rect())
        if hasattr(self, "error_toast") and self.error_toast.isVisible():
            if (
                self.error_toast_animation is None
                or self.error_toast_animation.state() != QPropertyAnimation.Running
            ):
                self.error_toast.setGeometry(self.error_toast_geometry())
                self.error_toast_close_button.setGeometry(
                    self.error_toast_close_geometry()
                )
                if self.error_toast_badge.isVisible():
                    self.error_toast_badge.setGeometry(
                        self.error_toast_badge_geometry()
                    )

    def error_toast_geometry(self):
        badge_width = self.error_toast_badge.width() + 8 if self.error_toast_count > 1 else 0
        x = (
            self.width()
            - self.error_toast_close_button.width()
            - 8
            - self.error_toast.width()
            - badge_width
        ) // 2 + self.error_toast_close_button.width() + 8
        y = self.height() - self.error_toast.height() - 24
        return QRect(x, y, self.error_toast.width(), self.error_toast.height())

    def error_toast_close_geometry(self):
        toast_geometry = self.error_toast_geometry()
        return QRect(
            toast_geometry.x()
            - self.error_toast_close_button.width()
            - 8,
            toast_geometry.y(),
            self.error_toast_close_button.width(),
            self.error_toast_close_button.height(),
        )

    def error_toast_badge_geometry(self):
        toast_geometry = self.error_toast_geometry()
        return QRect(
            toast_geometry.x() + toast_geometry.width() + 8,
            toast_geometry.y(),
            self.error_toast_badge.width(),
            self.error_toast_badge.height(),
        )

    def show_error_toast(self, message, on_click=None):
        already_visible = (
            self.error_toast.isVisible() and not self.error_toast_dismissing
        )
        self.error_toast_count = self.error_toast_count + 1 if already_visible else 1
        self.error_toast_dismissing = False
        self.error_toast_action = on_click
        self.error_toast_timer.stop()
        if self.error_toast_animation is not None:
            self.error_toast_animation.stop()
        self.error_toast.setText(message)
        toast_target = self.error_toast_geometry()
        close_target = self.error_toast_close_geometry()
        badge_target = self.error_toast_badge_geometry()
        if not self.error_toast.isVisible():
            self.error_toast.setGeometry(
                toast_target.x(),
                self.height(),
                self.error_toast.width(),
                self.error_toast.height(),
            )
            self.error_toast_close_button.setGeometry(
                close_target.x(),
                self.height(),
                close_target.width(),
                close_target.height(),
            )
        if self.error_toast_count > 1:
            self.error_toast_badge.setText(f"+{self.error_toast_count - 1}")
            if not self.error_toast_badge.isVisible():
                self.error_toast_badge.setGeometry(
                    badge_target.x(),
                    self.height(),
                    self.error_toast_badge.width(),
                    self.error_toast_badge.height(),
                )
            self.error_toast_badge.show()
        else:
            self.error_toast_badge.hide()
        self.error_toast.show()
        self.error_toast_close_button.show()
        self.error_toast.raise_()
        self.error_toast_close_button.raise_()
        if self.error_toast_badge.isVisible():
            self.error_toast_badge.raise_()
        self.animate_error_toast(
            toast_target,
            badge_target,
            start_timer=True,
            close_target=close_target,
        )

    def dismiss_error_toast(self):
        if not self.error_toast.isVisible():
            return
        self.error_toast_timer.stop()
        self.error_toast_dismissing = True
        self.animate_error_toast(
            QRect(
                self.error_toast.x(),
                self.height(),
                self.error_toast.width(),
                self.error_toast.height(),
            ),
            QRect(
                self.error_toast_badge.x(),
                self.height(),
                self.error_toast_badge.width(),
                self.error_toast_badge.height(),
            ),
            hide_when_done=True,
            close_target=QRect(
                self.error_toast_close_button.x(),
                self.height(),
                self.error_toast_close_button.width(),
                self.error_toast_close_button.height(),
            ),
        )

    def animate_error_toast(
        self,
        target_geometry,
        badge_target=None,
        start_timer=False,
        hide_when_done=False,
        close_target=None,
    ):
        if self.error_toast_animation is not None:
            self.error_toast_animation.stop()
        animation_group = QParallelAnimationGroup(self)
        toast_animation = QPropertyAnimation(self.error_toast, b"geometry")
        toast_animation.setDuration(self.animation_duration(250))
        toast_animation.setEasingCurve(QEasingCurve.OutCubic)
        toast_animation.setStartValue(self.error_toast.geometry())
        toast_animation.setEndValue(target_geometry)
        animation_group.addAnimation(toast_animation)
        if close_target is not None:
            close_animation = QPropertyAnimation(
                self.error_toast_close_button, b"geometry"
            )
            close_animation.setDuration(
                self.animation_duration(250)
            )
            close_animation.setEasingCurve(QEasingCurve.OutCubic)
            close_animation.setStartValue(
                self.error_toast_close_button.geometry()
            )
            close_animation.setEndValue(close_target)
            animation_group.addAnimation(close_animation)
        if self.error_toast_badge.isVisible() and badge_target is not None:
            badge_animation = QPropertyAnimation(self.error_toast_badge, b"geometry")
            badge_animation.setDuration(self.animation_duration(250))
            badge_animation.setEasingCurve(QEasingCurve.OutCubic)
            badge_animation.setStartValue(self.error_toast_badge.geometry())
            badge_animation.setEndValue(badge_target)
            animation_group.addAnimation(badge_animation)
        if start_timer:
            animation_group.finished.connect(
                lambda: self.error_toast_timer.start(3000)
                if not self.error_toast_dismissing
                else None
            )
        if hide_when_done:
            animation_group.finished.connect(self.finish_error_toast_dismissal)
        self.error_toast_animation = animation_group
        animation_group.start()

    def handle_error_toast_click(self):
        action = self.error_toast_action
        self.error_toast_action = None
        if action is not None:
            action()
        self.dismiss_error_toast()

    def finish_error_toast_dismissal(self):
        self.error_toast.hide()
        self.error_toast_close_button.hide()
        self.error_toast_badge.hide()
        self.error_toast_count = 0
        self.error_toast_dismissing = False
        self.error_toast_action = None

    def update_button_sizes(self, update_close_parenthesis=True):
        if not hasattr(self, "grid"):
            return
        if self.view_mode == "fit":
            diameter = 70
            horizontal_gap = vertical_gap = 6
            self.button_grid.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            self.calculator_area_layout.setAlignment(Qt.AlignCenter)
            self.calculator_area_layout.setStretch(0, 0)
            self.grid.setAlignment(Qt.AlignCenter)
            for column in range(4):
                self.grid.setColumnStretch(column, 0)
        else:
            self.button_grid.setSizePolicy(
                QSizePolicy.Expanding, QSizePolicy.Expanding
            )
            self.calculator_area_layout.setAlignment(Qt.Alignment(0))
            self.calculator_area_layout.setStretch(0, 1)
            self.calculator_area_layout.activate()
            width = max(1, self.button_grid.width())
            height = max(1, self.button_grid.height())
            cell_width = max(1, (width - 18) // 4)
            diameter = max(1, min(cell_width, (height - 24) // 5))
            horizontal_gap = 6
            vertical_gap = max(0, (height - diameter * 5) // 4)
            self.grid.setAlignment(Qt.Alignment(0))
            for column in range(4):
                self.grid.setColumnStretch(column, 1)

        self.grid.setHorizontalSpacing(horizontal_gap)
        self.grid.setVerticalSpacing(vertical_gap)
        for button in self.parentheses_buttons:
            button.setFixedSize(diameter, diameter)
            button.setStyleSheet(
                f"border-radius: {diameter // 2}px; border: 2px solid black; "
                f"font-weight: normal; background-color: #515151; "
                f"font-size: {max(16, diameter // 3)}px; color: white"
            )
        for button in self.buttons:
            button_width = (
                cell_width
                if self.view_mode == "fill" and button.property("stretchInFill")
                else diameter
            )
            button.setFixedSize(button_width, diameter)
            kind = button.property("kind")
            if kind == "operator":
                background = "#F4C633"
                foreground = "white"
            elif kind == "utility":
                background = "#B7B7B7"
                foreground = "black"
            else:
                background = "#515151"
                foreground = "white"
            button.setStyleSheet(
                f"border-radius: {diameter // 2}px; border: 2px solid black; "
                f"font-weight: normal; background-color: {background}; "
                f"font-size: {max(16, diameter // 3)}px; color: {foreground}"
            )

        number_button = next(
            button for button in self.buttons if button.text() == "0"
        )
        self.close_parenthesis_button.setFixedSize(number_button.size())
        self.close_parenthesis_button.setStyleSheet(
            number_button.styleSheet()
        )
        self.calculator_area_layout.activate()
        if update_close_parenthesis:
            self.update_close_parenthesis_button()

    def update_close_parenthesis_button(self):
        expression = self.label1.text()
        should_show = (
            expression.count("(") > expression.count(")")
            and expression.rfind("(") < len(expression) - 1
        )
        was_visible = self.close_parenthesis_target_visible
        animation = self.close_parenthesis_animation
        if (
            should_show == self.close_parenthesis_target_visible
            and animation.state() == QPropertyAnimation.Running
            and not self.e_ink_mode
        ):
            return

        if should_show and was_visible:
            if animation.state() == QPropertyAnimation.Running:
                animation.stop()
            if (
                self.close_parenthesis_area.maximumHeight()
                != self.close_parenthesis_button.height()
            ):
                self.resize_close_parenthesis_area()
            x_position = (
                self.close_parenthesis_area.width()
                - self.close_parenthesis_button.width()
            ) // 2
            y_position = (
                self.close_parenthesis_area.height()
                - self.close_parenthesis_button.height()
            ) // 2
            self.close_parenthesis_button.move(x_position, y_position)
            return

        self.close_parenthesis_target_visible = should_show
        duration = self.animation_duration(240)

        if should_show:
            if not was_visible and self.error_toast.isVisible():
                self.error_toast_timer.stop()
                if self.error_toast_animation is not None:
                    self.error_toast_animation.stop()
                self.finish_error_toast_dismissal()
            self.close_parenthesis_button.show()
            self.close_parenthesis_area.show()
            self.resize_close_parenthesis_area()
            start_position = QPoint(
                (self.close_parenthesis_area.width()
                 - self.close_parenthesis_button.width()) // 2,
                self.close_parenthesis_area.height(),
            )
            end_position = QPoint(
                (self.close_parenthesis_area.width()
                 - self.close_parenthesis_button.width()) // 2,
                (self.close_parenthesis_area.height()
                 - self.close_parenthesis_button.height()) // 2,
            )
        elif self.close_parenthesis_area.isHidden():
            self.close_parenthesis_button.hide()
            return

        animation.stop()
        if duration == 0:
            if should_show:
                self.close_parenthesis_button.move(end_position)
            else:
                self.close_parenthesis_button.move(
                    self.close_parenthesis_button.x(),
                    self.close_parenthesis_area.height(),
                )
                self.close_parenthesis_button.hide()
                self.close_parenthesis_area.setMinimumHeight(0)
                self.close_parenthesis_area.setMaximumHeight(0)
                self.close_parenthesis_area.hide()
                self.update_button_sizes(update_close_parenthesis=False)
            return

        animation.setDuration(duration)
        animation.setEasingCurve(
            QEasingCurve.OutCubic if should_show else QEasingCurve.InCubic
        )
        if should_show:
            self.close_parenthesis_button.move(start_position)
            animation.setStartValue(start_position)
            animation.setEndValue(end_position)
        else:
            end_position = QPoint(
                self.close_parenthesis_button.x(),
                self.close_parenthesis_area.height(),
            )
            animation.setStartValue(self.close_parenthesis_button.pos())
            animation.setEndValue(end_position)
        animation.start()

    def resize_close_parenthesis_area(self):
        target_height = self.close_parenthesis_button.height()
        for _ in range(4):
            self.close_parenthesis_area.setMinimumHeight(target_height)
            self.close_parenthesis_area.setMaximumHeight(target_height)
            self.main_content.layout().activate()
            self.calculator_stack_layout.activate()
            self.update_button_sizes(update_close_parenthesis=False)
            updated_height = self.close_parenthesis_button.height()
            if updated_height == target_height:
                break
            target_height = updated_height
        self.close_parenthesis_area.setMinimumHeight(target_height)
        self.close_parenthesis_area.setMaximumHeight(target_height)
        self.main_content.layout().activate()
        self.calculator_stack_layout.activate()

    def finish_close_parenthesis_animation(self):
        if not self.close_parenthesis_target_visible:
            self.close_parenthesis_button.hide()
            self.close_parenthesis_area.setMinimumHeight(0)
            self.close_parenthesis_area.setMaximumHeight(0)
            self.close_parenthesis_area.hide()
            self.main_content.layout().activate()
            self.calculator_stack_layout.activate()
            self.update_button_sizes(update_close_parenthesis=False)

    def press_button(self, value):
        try:
            self._press_button(value)
        finally:
            self.update_close_parenthesis_button()

    def set_display_text(self, text):
        available_width = max(
            1,
            self.width()
            - 150,
        )
        if self.label1.fontMetrics().horizontalAdvance(text) <= available_width:
            self.label1.setText(text)
            return True
        self.show_error_toast(
            "Cannot calculate further due to screen size limitation"
        )
        return False

    def _press_button(self, value):
        if self.last_result is not None and value not in ("AC", "="):
            self.last_result = None
            self.last_operation = None
            self.label1.setText("0")
            self.label2.setText("0")

        if value == "AC":
            self.last_result = None
            self.last_operation = None
            self.label1.setText("0")
            self.label2.setText("0")
        elif value == "%":
            self.apply_percent()
        elif value == "⌫":
            self.last_result = None
            text = self.label1.text()
            self.label1.setText(text[:-1] if len(text) > 1 else "0")
        elif value == "=":
            if self.last_result is not None:
                if self.last_operation is None:
                    return
                expression = (
                    f"{self.format_result(self.last_result)}{self.last_operation}"
                )
                try:
                    result = eval(
                        expression.replace("×", "*").replace("÷", "/")
                    )
                except ZeroDivisionError:
                    self.show_error_toast("Cannot divide by zero")
                    return
                except (SyntaxError, ValueError, OverflowError):
                    self.show_error_toast("You can't calculate that expression")
                    return
                if not self.set_display_text(
                    self.format_result(result)
                ):
                    return
                self.label2.setText(expression)
                self.last_result = result
                self.calculation_history.insert(0, (expression, result))
                del self.calculation_history[20:]
                return

            expression = self.label1.text()
            if expression.endswith(("+", "-", "×", "÷")):
                self.show_error_toast("Finish the expression first")
                return
            try:
                result = eval(expression.replace("×", "*").replace("÷", "/"))
            except ZeroDivisionError:
                self.show_error_toast("Cannot divide by zero")
                return
            except (SyntaxError, ValueError, OverflowError):
                self.show_error_toast("You can't calculate that expression")
                return
            if not self.set_display_text(
                self.format_result(result)
            ):
                return
            self.label2.setText(expression)
            self.last_result = result
            self.last_operation = self.get_last_operation(expression)
            self.calculation_history.insert(0, (expression, result))
            del self.calculation_history[20:]
        elif value == "+/-":
            self.last_result = None
            self.toggle_sign()
        elif value in ("(", ")"):
            self.last_result = None
            current = self.label1.text()
            if value == "(":
                if current == "0":
                    self.set_display_text("(")
                elif current[-1].isdigit() or current[-1] == ")":
                    self.set_display_text(current + "×(")
                else:
                    self.set_display_text(current + "(")
            elif current.count("(") <= current.count(")") or not current:
                self.show_error_toast("No opening parenthesis to close")
            elif current[-1] in "+-×÷(":
                self.show_error_toast("Enter a number before )")
            else:
                self.set_display_text(current + ")")
        elif value.isdigit():
            self.last_result = None
            current = self.label1.text()
            number_start = self.current_number_start(current)
            if number_start is not None and current[number_start:] in ("0", "-0"):
                sign = "-" if current[number_start:].startswith("-") else ""
                self.set_display_text(current[:number_start] + sign + value)
            elif current.endswith(")"):
                self.set_display_text(current + "×" + value)
            else:
                self.set_display_text(value if current == "0" else current + value)
        elif value == ".":
            self.last_result = None
            current = self.label1.text()
            number_start = self.current_number_start(current)
            if number_start is None:
                separator = "×" if current.endswith(")") else ""
                self.set_display_text(current + separator + "0.")
            elif "." not in current[number_start:]:
                self.set_display_text(current + value)
        elif value in "+-×÷":
            self.last_result = None
            current = self.label1.text()
            if current.endswith("("):
                if value == "-":
                    self.set_display_text(current + value)
                else:
                    self.show_error_toast("Enter a number inside parentheses")
                return
            if current.endswith("-") and (
                len(current) == 1 or current[-2] in "+-×÷("
            ):
                current = current[:-1]
            if current.endswith("("):
                if value == "-":
                    self.set_display_text(current + value)
                else:
                    self.show_error_toast("Enter a number inside parentheses")
                return
            if current and current[-1] in "+-×÷":
                current = current[:-1]
            self.set_display_text(current + value)

    def apply_percent(self):
        expression = self.label1.text()
        number_start = self.current_number_start(expression)
        if number_start is None:
            self.show_error_toast("Enter a number before %")
            return

        try:
            number = float(expression[number_start:])
        except (ValueError, OverflowError):
            self.show_error_toast("You can't apply % to this value")
            return
        prefix = expression[:number_start]
        result = number / 100
        if prefix.endswith(("+", "-")):
            base_expression = prefix[:-1]
            if not base_expression or base_expression.endswith(("+", "-", "×", "÷")):
                self.show_error_toast("Finish the expression first")
                return
            try:
                base = eval(
                    base_expression.replace("×", "*").replace("÷", "/")
                )
            except ZeroDivisionError:
                self.show_error_toast("Cannot divide by zero")
                return
            except (SyntaxError, ValueError, OverflowError):
                self.show_error_toast("You can't apply % to this expression")
                return
            result = base * number / 100

        self.last_result = None
        self.set_display_text(prefix + self.format_result(result))

    def current_number_start(self, text):
        start = len(text)
        while start > 0 and (text[start - 1].isdigit() or text[start - 1] == "."):
            start -= 1
        if start == len(text):
            return None
        if start > 0 and text[start - 1] == "-":
            previous = text[start - 2] if start > 1 else ""
            if start == 1 or previous in "+-×÷(":
                start -= 1
        return start

    def get_last_operation(self, expression):
        if "(" in expression or ")" in expression:
            return None
        for index in range(len(expression) - 1, -1, -1):
            operator = expression[index]
            if operator not in "+-×÷":
                continue
            if operator == "-" and (
                index == 0 or expression[index - 1] in "+-×÷"
            ):
                continue
            return expression[index:]
        return None

    def toggle_sign(self):
        text = self.label1.text()
        number_start = self.current_number_start(text)
        if number_start is None:
            if text.endswith("-") and (len(text) == 1 or text[-2] in "+-×÷"):
                self.set_display_text(text[:-1] or "0")
            elif text.endswith(("+", "-", "×", "÷")):
                self.set_display_text(text + "-")
            return

        number = text[number_start:]
        toggled_number = number[1:] if number.startswith("-") else "-" + number
        self.set_display_text(text[:number_start] + toggled_number)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec_())
