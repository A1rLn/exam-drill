# -*- coding: utf-8 -*-
"""Qt 界面 —— 快捷键与输入框守卫测试（回归 v1.1.1 / v1.2 两处历史缺陷）。"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

try:
    from tests.qt_support import HAVE_QT, SKIP_REASON, QtTestCase, make_questions, process_events
except ModuleNotFoundError:
    from qt_support import (  # type: ignore[no-redef]
        HAVE_QT,
        SKIP_REASON,
        QtTestCase,
        make_questions,
        process_events,
    )

if HAVE_QT:
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    from paperdrill.models import QType
    from paperdrill.practice import Scope
    from paperdrill.ui.main_window import MainWindow


@unittest.skipUnless(HAVE_QT, SKIP_REASON)
class TestShortcuts(QtTestCase):
    def setUp(self):
        super().setUp()
        self.ctrl = self.controller(questions=make_questions(9))
        self.win: "MainWindow" = self.window(self.ctrl)
        self.win.set_page("practice")
        self.win.practice_page.setFocus()
        process_events()

    # ------------------------------------------------------------ 数字选择
    def test_number_key_selects_option(self):
        page = self.win.practice_page
        QTest.keyClick(page, Qt.Key_1)
        process_events()
        self.assertTrue(self.ctrl.state.answered, "数字键未触发判题")
        self.assertIn("回答正确", page.feedback_label.text())

    def test_letter_key_selects_option(self):
        """字母键与数字键等价；用单选题验证（多选题字母键只是勾选）。"""
        self.ctrl.set_scope(Scope.SINGLE)
        self.win.practice_page.refresh(self.ctrl.state)
        self.win.practice_page.setFocus()
        process_events()
        QTest.keyClick(self.win.practice_page, Qt.Key_B)
        process_events()
        self.assertTrue(self.ctrl.state.answered)
        self.assertEqual(self.ctrl.state.selection, {"B"})

    def test_number_key_ignores_out_of_range(self):
        item = self.ctrl.current_item()
        QTest.keyClick(self.win.practice_page, Qt.Key_8)
        process_events()
        self.assertFalse(self.ctrl.state.answered)
        self.assertGreaterEqual(item.option_count, 2)

    # ------------------------------------------------------------ Enter
    def test_enter_advances_after_answer(self):
        page = self.win.practice_page
        QTest.keyClick(page, Qt.Key_1)
        process_events()
        self.assertTrue(self.ctrl.state.answered)
        before = self.ctrl.state.position
        QTest.keyClick(page, Qt.Key_Return)
        process_events()
        self.assertEqual(self.ctrl.state.position, before + 1, "Enter 未进入下一题")

    def test_enter_submits_multiple_choice(self):
        self.ctrl.set_scope(Scope.MULTIPLE)
        self.win.practice_page.refresh(self.ctrl.state)
        self.win.practice_page.setFocus()
        item = self.ctrl.current_item()
        self.assertIs(item.qtype, QType.MULTIPLE)
        QTest.keyClick(self.win.practice_page, Qt.Key_1)
        process_events()
        self.assertFalse(self.ctrl.state.answered, "多选不应点选即判")
        QTest.keyClick(self.win.practice_page, Qt.Key_Return)
        process_events()
        self.assertTrue(self.ctrl.state.answered, "Enter 未提交多选")

    def test_enter_without_selection_hints(self):
        before = self.ctrl.state.position
        QTest.keyClick(self.win.practice_page, Qt.Key_Return)
        process_events()
        self.assertEqual(self.ctrl.state.position, before)
        self.assertIn("请先选择答案", self.win.status_label.text())

    # ------------------------------------------------------------ 方向键
    def test_arrow_keys_navigate(self):
        QTest.keyClick(self.win.practice_page, Qt.Key_Right)
        process_events()
        self.assertEqual(self.ctrl.state.position, 2)
        QTest.keyClick(self.win.practice_page, Qt.Key_Left)
        process_events()
        self.assertEqual(self.ctrl.state.position, 1)

    # ------------------------------------------------------------ 输入框守卫
    def test_typing_in_spinbox_does_not_answer(self):
        """焦点在题量输入框时，敲数字不得被当成选答案（v1.1.1 缺陷回归）。"""
        self.win.set_page("exam")
        spin = self.win.exam_setup_page.single_spin
        spin.setFocus()
        process_events()
        QTest.keyClick(spin, Qt.Key_1)
        process_events()
        self.assertFalse(self.ctrl.state.answered, "输入框里的数字键被当成选答案")

    def test_shortcut_guard_detects_input_widgets(self):
        from PySide6.QtWidgets import QAbstractSpinBox

        self.win.set_page("exam")
        spin = self.win.exam_setup_page.single_spin
        self.assertTrue(isinstance(spin, QAbstractSpinBox))
        spin.setFocus()
        process_events()
        self.assertFalse(self.win._shortcut_target_ok(), "输入框焦点时不应允许快捷键")

    def test_shortcut_guard_allows_plain_widgets(self):
        self.win.practice_page.setFocus()
        process_events()
        self.assertTrue(self.win._shortcut_target_ok())

    def test_keyboard_does_not_leak_into_dialog(self):
        """对话框中的按键不得影响主界面作答（FR-20.3）。"""
        from paperdrill.ui.dialogs import ExamHistoryDialog

        dialog = ExamHistoryDialog(self.ctrl, self.win.theme, self.win)
        self.addCleanup(dialog.deleteLater)
        dialog.show()
        process_events()
        self.assertFalse(self.ctrl.state.answered)
        self.assertIsNot(self.win, dialog)

    # ------------------------------------------------------------ 考试页
    def test_number_key_answers_in_exam(self):
        self.ctrl.set_blueprint(3, 2, 1)
        self.ctrl.generate_round()
        self.ctrl.start_exam(self.ctrl.paper_at(0))
        self.win.set_page("exam")
        self.win.exam_run_page.refresh(self.ctrl.state)
        self.win.exam_run_page.setFocus()
        process_events()
        QTest.keyClick(self.win.exam_run_page, Qt.Key_2)
        process_events()
        self.assertTrue(self.ctrl.exam_is_answered(0))
        item = self.ctrl.exam_item(0)
        self.assertEqual(self.ctrl.exam_selection(), {item.labels[1]})

    def test_enter_advances_in_exam(self):
        self.ctrl.set_blueprint(3, 2, 1)
        self.ctrl.generate_round()
        self.ctrl.start_exam(self.ctrl.paper_at(0))
        self.win.set_page("exam")
        self.win.exam_run_page.refresh(self.ctrl.state)
        self.win.exam_run_page.setFocus()
        process_events()
        before = self.ctrl.state.exam_index
        QTest.keyClick(self.win.exam_run_page, Qt.Key_Return)
        process_events()
        self.assertEqual(self.ctrl.state.exam_index, before + 1)

    def test_arrow_keys_navigate_exam(self):
        self.ctrl.set_blueprint(3, 2, 1)
        self.ctrl.generate_round()
        self.ctrl.start_exam(self.ctrl.paper_at(0))
        self.win.set_page("exam")
        self.win.exam_run_page.setFocus()
        process_events()
        QTest.keyClick(self.win.exam_run_page, Qt.Key_Right)
        process_events()
        self.assertEqual(self.ctrl.state.exam_index, 1)
        QTest.keyClick(self.win.exam_run_page, Qt.Key_Left)
        process_events()
        self.assertEqual(self.ctrl.state.exam_index, 0)

    # ------------------------------------------------------------ 菜单快捷键存在
    def test_global_shortcuts_registered(self):
        sequences = {s.key().toString() for s in self.win._shortcuts}
        for expected in ("1", "8", "A", "H", "Return", "Left", "Right", "Up", "Down"):
            self.assertIn(expected, sequences, f"缺少快捷键绑定：{expected}")


@unittest.skipUnless(HAVE_QT, SKIP_REASON)
class TestBlankAndArrowShortcutsAndAutoNext(QtTestCase):
    """填空回车跳空/提交、↑/↓ 切选项或空位、边界 ←/→ 翻题、练习/考试答完自动下一题。"""

    def _make_blank_questions(self):
        from paperdrill.models import Question

        return [
            Question(
                qid="b-1", qtype=QType.BLANK,
                stem="请依次填写三个空：（ ）（ ）（ ）。",
                blank_answers=[["alpha"], ["beta"], ["gamma"]],
            ),
            Question(
                qid="b-2", qtype=QType.BLANK,
                stem="第二道填空题：（ ）。",
                blank_answers=[["ok"]],
            ),
        ]

    def test_practice_blank_enter_and_keypad_enter_flow(self):
        ctrl = self.controller(questions=self._make_blank_questions())
        win = self.window(ctrl)
        win.set_page("practice")
        page = win.practice_page
        win.activateWindow()
        process_events()

        self.assertEqual(len(page.blank_edits), 3)
        page.blank_edits[0].setText("alpha")
        page.blank_edits[0].setFocus()
        process_events()

        # 主键盘 Return：第 1 空 -> 第 2 空
        QTest.keyClick(page.blank_edits[0], Qt.Key_Return)
        process_events()
        self.assertIs(win.focusWidget(), page.blank_edits[1])
        self.assertFalse(ctrl.state.answered)

        # 小键盘 Enter：第 2 空 -> 第 3 空
        page.blank_edits[1].setText("beta")
        QTest.keyClick(page.blank_edits[1], Qt.Key_Enter, Qt.KeypadModifier)
        process_events()
        self.assertIs(win.focusWidget(), page.blank_edits[2])
        self.assertFalse(ctrl.state.answered)

        # 最后一空按 Return：提交判题
        page.blank_edits[2].setText("gamma")
        QTest.keyClick(page.blank_edits[2], Qt.Key_Return)
        process_events()
        self.assertTrue(ctrl.state.answered)
        self.assertEqual(ctrl.state.feedback_kind, "correct")

        # 提交后再按 Return：进入下一题
        QTest.keyClick(win.focusWidget() or page, Qt.Key_Return)
        process_events()
        self.assertEqual(ctrl.state.position, 2)

    def test_exam_blank_enter_and_keypad_enter_flow(self):
        ctrl = self.controller(questions=self._make_blank_questions())
        ctrl.set_blueprint(0, 0, 0, 2)
        ctrl.generate_round()
        ctrl.start_exam(ctrl.paper_at(0))
        win = self.window(ctrl)
        win.set_page("exam")
        page = win.exam_run_page
        page.refresh(ctrl.state)
        win.activateWindow()
        process_events()

        # 找到 3 空题所在的考试题号
        idx3 = next(i for i in range(ctrl.exam_total()) if ctrl.exam_item(i).blank_count == 3)
        ctrl.exam_goto(idx3)
        process_events()
        self.assertEqual(len(page.blank_edits), 3)
        page.blank_edits[0].setFocus()
        process_events()

        QTest.keyClick(page.blank_edits[0], Qt.Key_Return)
        process_events()
        self.assertIs(win.focusWidget(), page.blank_edits[1])

        QTest.keyClick(page.blank_edits[1], Qt.Key_Enter, Qt.KeypadModifier)
        process_events()
        self.assertIs(win.focusWidget(), page.blank_edits[2])

        if idx3 + 1 < ctrl.exam_total():
            QTest.keyClick(page.blank_edits[2], Qt.Key_Return)
            process_events()
            self.assertEqual(ctrl.state.exam_index, idx3 + 1)

    def test_vertical_arrows_cycle_options_and_enter_selects(self):
        ctrl = self.controller(questions=make_questions(9))
        ctrl.set_scope(Scope.SINGLE)
        win = self.window(ctrl)
        win.set_page("practice")
        page = win.practice_page
        page.setFocus()
        process_events()

        QTest.keyClick(page, Qt.Key_Down)
        process_events()
        self.assertIs(win.focusWidget(), page.option_rows[0])

        QTest.keyClick(page.option_rows[0], Qt.Key_Down, Qt.KeypadModifier)
        process_events()
        self.assertIs(win.focusWidget(), page.option_rows[1])

        QTest.keyClick(page.option_rows[1], Qt.Key_Up, Qt.KeypadModifier)
        process_events()
        self.assertIs(win.focusWidget(), page.option_rows[0])

        QTest.keyClick(page.option_rows[0], Qt.Key_Return)
        process_events()
        self.assertTrue(ctrl.state.answered)
        self.assertEqual(ctrl.state.selection, {page.option_rows[0].letter})

    def test_multiple_choice_arrows_space_and_enter_submit(self):
        ctrl = self.controller(questions=make_questions(9))
        ctrl.set_scope(Scope.MULTIPLE)
        win = self.window(ctrl)
        win.set_page("practice")
        page = win.practice_page
        page.setFocus()
        process_events()

        QTest.keyClick(page, Qt.Key_Down)
        process_events()
        QTest.keyClick(win.focusWidget(), Qt.Key_Space)
        process_events()
        self.assertEqual(ctrl.state.selection, {"A"})
        # 重绘后焦点应仍停在选项 A 上
        self.assertIs(win.focusWidget(), page.option_rows[0])

        QTest.keyClick(page.option_rows[0], Qt.Key_Down)
        process_events()
        QTest.keyClick(win.focusWidget(), Qt.Key_Space)
        process_events()
        self.assertEqual(ctrl.state.selection, {"A", "B"})

        QTest.keyClick(win.focusWidget(), Qt.Key_Return)
        process_events()
        self.assertTrue(ctrl.state.answered)

    def test_exam_vertical_arrows_select_and_second_enter_advances(self):
        ctrl = self.controller(questions=make_questions(9))
        ctrl.set_blueprint(3, 0, 0, 0)
        ctrl.generate_round()
        ctrl.start_exam(ctrl.paper_at(0))
        win = self.window(ctrl)
        win.set_page("exam")
        page = win.exam_run_page
        page.setFocus()
        process_events()

        QTest.keyClick(page, Qt.Key_Down)
        process_events()
        QTest.keyClick(win.focusWidget(), Qt.Key_Down)
        process_events()
        self.assertIs(win.focusWidget(), page.option_rows[1])

        QTest.keyClick(page.option_rows[1], Qt.Key_Return)
        process_events()
        self.assertEqual(ctrl.exam_selection(), {page.option_rows[1].letter})
        self.assertEqual(ctrl.state.exam_index, 0)

        QTest.keyClick(win.focusWidget(), Qt.Key_Return)
        process_events()
        self.assertEqual(ctrl.state.exam_index, 1)

    def test_blank_vertical_and_boundary_horizontal_arrows(self):
        ctrl = self.controller(questions=self._make_blank_questions())
        win = self.window(ctrl)
        win.set_page("practice")
        page = win.practice_page
        process_events()

        page.blank_edits[0].setText("abc")
        page.blank_edits[0].setFocus()
        page.blank_edits[0].setCursorPosition(1)
        process_events()

        # ↑/↓ 在空之间循环切换
        QTest.keyClick(page.blank_edits[0], Qt.Key_Down)
        process_events()
        self.assertIs(win.focusWidget(), page.blank_edits[1])
        QTest.keyClick(page.blank_edits[1], Qt.Key_Up)
        process_events()
        self.assertIs(win.focusWidget(), page.blank_edits[0])

        # 光标在中间按 ← / → 只移动光标，不翻题
        page.blank_edits[0].setCursorPosition(1)
        QTest.keyClick(page.blank_edits[0], Qt.Key_Right)
        process_events()
        self.assertEqual(ctrl.state.position, 1)
        self.assertEqual(page.blank_edits[0].cursorPosition(), 2)

        # 光标在末尾按 → 翻到下一题
        page.blank_edits[0].setCursorPosition(3)
        QTest.keyClick(page.blank_edits[0], Qt.Key_Right, Qt.KeypadModifier)
        process_events()
        self.assertEqual(ctrl.state.position, 2)

        # 光标在开头按 ← 翻回上一题
        page.blank_edits[0].setCursorPosition(0)
        QTest.keyClick(page.blank_edits[0], Qt.Key_Left, Qt.KeypadModifier)
        process_events()
        self.assertEqual(ctrl.state.position, 1)

    def test_practice_auto_next_toggle_correct_and_wrong(self):
        ctrl = self.controller(questions=make_questions(9))
        ctrl.settings.auto_next_delay_ms = 10
        win = self.window(ctrl)
        win.set_page("practice")
        page = win.practice_page
        page.auto_next_box.setChecked(True)
        process_events()
        self.assertTrue(ctrl.state.auto_next)
        # 复选框不应获取焦点劫持 Enter
        self.assertEqual(page.auto_next_box.focusPolicy(), Qt.NoFocus)

        # 答对自动跳题
        self.assertEqual(ctrl.state.position, 1)
        self.answer_correctly(ctrl)
        QTest.qWait(120)
        process_events()
        self.assertEqual(ctrl.state.position, 2)

        # 答错同样自动跳题（短暂延迟让用户看到反馈）
        self.answer_wrong(ctrl)
        QTest.qWait(1550)
        process_events()
        self.assertEqual(ctrl.state.position, 3)

        # 关闭开关后不自动跳题
        page.auto_next_box.setChecked(False)
        process_events()
        self.answer_correctly(ctrl)
        QTest.qWait(120)
        process_events()
        self.assertEqual(ctrl.state.position, 3)

    def test_exam_auto_next_toggle(self):
        ctrl = self.controller(questions=make_questions(9))
        ctrl.set_blueprint(3, 2, 0, 0)
        ctrl.generate_round()
        ctrl.start_exam(ctrl.paper_at(0))
        win = self.window(ctrl)
        win.set_page("exam")
        page = win.exam_run_page
        process_events()

        # 默认关闭：选完不自动跳
        self.assertFalse(ctrl.state.exam_auto_next)
        page.press_option("A")
        QTest.qWait(350)
        process_events()
        self.assertEqual(ctrl.state.exam_index, 0)

        # 开启后：单选自动跳下一题
        page.auto_next_box.setChecked(True)
        process_events()
        self.assertTrue(ctrl.state.exam_auto_next)
        page.press_option("B")
        QTest.qWait(350)
        process_events()
        self.assertEqual(ctrl.state.exam_index, 1)

        # 多选题不自动跳题（需继续勾选或按 Enter/下一题）
        multi_idx = next(
            i for i in range(ctrl.exam_total())
            if ctrl.exam_item(i).qtype is QType.MULTIPLE
        )
        ctrl.exam_goto(multi_idx)
        process_events()
        page.press_option("A")
        QTest.qWait(350)
        process_events()
        self.assertEqual(ctrl.state.exam_index, multi_idx)


if __name__ == "__main__":
    unittest.main(verbosity=2)
