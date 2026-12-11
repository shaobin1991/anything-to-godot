"""Opt-in native headless checks of the effective-settings probe."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

EDITOR = os.environ.get("ANYTHING_TO_GODOT_TEST_GODOT")
PROBE = Path(__file__).resolve().parent / "engine/check_project_settings.gd"


@unittest.skipUnless(EDITOR, "Set ANYTHING_TO_GODOT_TEST_GODOT for native headless settings checks")
class SettingsProbeTests(unittest.TestCase):
    @unittest.skipUnless(os.name == 'nt', 'Windows feature override')
    def test_active_platform_override_cannot_pass_base_expectation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'project.godot').write_text('config_version=5\n[application]\nconfig/name="Base"\nconfig/name.windows="Windows"\n')
            expected = root / 'expected.json'
            for index, (value, code) in enumerate([('Base', 1), ('Windows', 0)]):
                expected.write_text(json.dumps({'application/config/name': value}))
                command = [EDITOR, '--headless', '--path', str(root), '--script', str(PROBE), '--', str(expected), str(root / f'report{index}.json')]
                result = subprocess.run(command, capture_output=True, timeout=30, creationflags=subprocess.CREATE_NO_WINDOW)
                self.assertEqual(result.returncode, code, (result.stdout + result.stderr).decode(errors='replace'))

    def test_comments_effective_values_and_report_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            expected=root/"expected.json"
            expected.write_text(json.dumps({"display/window/size/viewport_width":960,
                "rendering/environment/defaults/default_clear_color":{"$type":"Color","values":[0,0,0,1]},
                "probe/later_value":123}),encoding="utf-8")
            for comment,code in [("; correct comment",0),("# wrong comment",1)]:
                project=root/("valid" if code==0 else "invalid");project.mkdir()
                (project/"project.godot").write_text('config_version=5\n[display]\nwindow/size/viewport_width=960\n[rendering]\n'+comment+'\nenvironment/defaults/default_clear_color=Color(0,0,0,1)\n[probe]\nlater_value=123\n',encoding="utf-8")
                report=root/(project.name+".json")
                command=[EDITOR,"--headless","--path",str(project),"--script",str(PROBE),"--",str(expected),str(report)]
                flags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0
                run=subprocess.run(command,capture_output=True,timeout=30,creationflags=flags)
                self.assertEqual(run.returncode,code,(run.stdout+run.stderr).decode(errors="replace"))
                data=json.loads(report.read_text(encoding="utf-8"))
                self.assertEqual(data["passed"],code==0)
                self.assertTrue(data["details"][2]["passed"])
                if code==0:
                    before=report.read_bytes()
                    repeat=subprocess.run(command,capture_output=True,timeout=30,creationflags=flags)
                    self.assertEqual(repeat.returncode,2)
                    self.assertEqual(report.read_bytes(),before)


if __name__ == "__main__": unittest.main()
