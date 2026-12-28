"""Regression checks for composer visibility during window resizing."""
import time
import tkinter as tk
import unittest
from aegis.app import App
from aegis.storage import Store

class FakeClient:
    def models(self):
        return ["demo:local"]

    def chat(self, model, mode, history):
        return "A loop repeats code."

class LayoutTests(unittest.TestCase):
    def assert_visible(self, widget, root):
        self.assertTrue(widget.winfo_ismapped(), str(widget))
        self.assertGreater(widget.winfo_width(), 20)
        self.assertGreater(widget.winfo_height(), 20)
        child = widget
        while child is not root:
            parent = child.master
            x = child.winfo_rootx() - parent.winfo_rootx()
            y = child.winfo_rooty() - parent.winfo_rooty()
            self.assertGreaterEqual(x, 0, str(child))
            self.assertGreaterEqual(y, 0, str(child))
            self.assertLessEqual(x + child.winfo_width(), parent.winfo_width(), str(child))
            self.assertLessEqual(y + child.winfo_height(), parent.winfo_height(), str(child))
            child = parent

    def wait_for(self, root, predicate):
        deadline = time.monotonic() + 5
        while not predicate() and time.monotonic() < deadline:
            root.update()
            time.sleep(0.01)
        self.assertTrue(predicate())

    def test_compact_layout_and_send(self):
        for scale in (1.333, 1.667, 2.0, 2.667):
            with self.subTest(scale=scale):
                try:
                    root = tk.Tk()
                except tk.TclError:
                    self.skipTest("Tk display is unavailable")
                try:
                    # Keep regression check windows invisible to the desktop user.
                    root.attributes("-alpha", 0.0)
                    root.tk.call("tk", "scaling", scale)
                    app = App(root, store=Store(":memory:"), client=FakeClient())
                    for width, height in ((760, 520), (850, 580), (1100, 760)):
                        with self.subTest(width=width, height=height):
                            root.geometry(f"{width}x{height}")
                            root.update()
                            for widget in (app.input, app.send_button, app.transcript):
                                self.assert_visible(widget, root)
                    self.wait_for(root, lambda: not app.refreshing)
                    self.assertEqual(str(app.send_button["state"]), "normal")
                    app.input.insert("1.0", "Explain loops")
                    app.send_button.invoke()
                    self.wait_for(root, lambda: not app.busy)
                    self.assertIn("A loop repeats code.", app.transcript.get("1.0", "end"))
                    self.assertEqual(len(app.store.messages(app.current)), 2)
                finally:
                    if "app" in locals() and app.root is root:
                        app.busy = False
                        app.close()
                    else:
                        root.destroy()

if __name__ == "__main__":
    unittest.main()
