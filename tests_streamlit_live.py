from pathlib import Path
from streamlit.testing.v1 import AppTest
at=AppTest.from_file(str(Path(__file__).resolve().parent / "app.py"),default_timeout=45).run()
assert not at.exception,at.exception
assert at.metric[3].value=="Connected",at.metric
at.button(key="example_0").click().run()
assert "roll back" in at.text_area[0].value
next(b for b in at.button if b.label=="Ask policy assistant →").click().run(timeout=45)
assert not at.exception,at.exception
assert any("2%" in str(m.value) for m in at.markdown),[m.value for m in at.markdown]
assert len(at.get("progress"))>=1
at.text_area[0].set_value("What is the weather in Lahore?").run()
next(b for b in at.button if b.label=="Ask policy assistant →").click().run(timeout=45)
assert any("Insufficient evidence" in str(w.value) for w in at.warning),at.warning
assert not at.exception
print("Streamlit AppTest passed: live Railway connection, example input, live retrieval with exact evidence, unsupported question abstention.")
