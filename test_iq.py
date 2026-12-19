import unittest
from unittest.mock import patch
import core


class Workflow(unittest.TestCase):
    def setUp(self):
        self.db = core.connect(":memory:")
        self.addCleanup(self.db.close)
        core.update(self.db, "INSERT INTO incidents(title) VALUES(?)", "API")

    def test_approval(self):
        with self.assertRaises(ValueError):
            core.approve(self.db,1,"","rollback")
        with self.assertRaises(ValueError):
            core.finish(self.db,1,"Success","healthy")
        aid = core.approve(self.db,1,"Lee","rollback")
        with self.assertRaises(ValueError):
            core.approve(self.db,1,"Lee","retry")
        core.finish(self.db,aid,"Failure","still failing")
        with self.assertRaises(ValueError):
            core.finish(self.db,aid,"Success","overwrite")
        core.finish(self.db,core.approve(self.db,1,"Lee","scale"),"Success","healthy")
        self.assertEqual(self.db.execute("SELECT count(*) FROM actions WHERE synced=0").fetchone()[0],2)

    def test_ui(self):
        from streamlit.testing.v1 import AppTest
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            original = core.connect
            with patch.object(core,"connect",lambda:original(Path(tmp)/"test.db")):
                app = AppTest.from_file(str(core.ROOT/"app.py"),default_timeout=45).run()
                self.assertFalse(app.exception)
                app.selectbox[0].select("Gateway / TLS failure").run()
                app.button[0].click().run()
                app.sidebar.radio[0].set_value("Investigate Incident").run()
                app.text_area[-1].input("Restored certificate").run()
                next(b for b in app.button if b.label.startswith("Close")).click().run()
                app.sidebar.radio[0].set_value("Incident History").run()
                self.assertIn("Restored certificate",app.text[-1].value)
                app.sidebar.radio[0].set_value("Memory Explorer").run()
                self.assertFalse(app.exception)
                import console
                for page in console.pages:
                    app.sidebar.radio[0].set_value(page).run()
                    self.assertFalse(app.exception,page)
                app.sidebar.radio[0].set_value("Teach Agent").run()
                app.button[0].click().run()
                app.sidebar.radio[0].set_value("Recovery Center").run()
                def click(prefix):
                    next(b for b in app.button if b.label.startswith(prefix)).click().run()
                    self.assertFalse(app.exception)
                for decision in ["Reject","Approve"]:
                    app.text_input[0].input("Reviewer")
                    app.text_area[0].input("Nginx restart")
                    click(decision)
                app.checkbox[0].check().run()
                app.main.radio[0].set_value("Failure")
                app.text_area[0].input("Still full")
                click("Record locally")
                app.sidebar.radio[0].set_value("Overview").run()
                self.assertEqual(len(app.get("plotly_chart")),5)
                app.sidebar.radio[0].set_value("Memory Explorer").run()
                self.assertTrue(any("Still full" in t.value for t in app.text))
