import os

import pytest

from rolematch.vectors import Encoder, checked, chunks


@pytest.mark.skipif(
    os.getenv("ROLEMATCH_REAL_MODEL") != "1", reason="opt-in offline model"
)
def test_real_offline(monkeypatch):
    import socket

    def deny(*args):
        raise AssertionError("network")

    monkeypatch.setattr(socket.socket, "connect", deny)
    m = Encoder()
    text = "Résumé café 東京. " + ("Cloud automation " * 440)
    rows = [
        dict(id=str(n), section="projects", text=t, start=18, locator="line 2")
        for n, t in enumerate([text, text, ""])
    ]
    parts = chunks(rows, m.tokenizer)
    for n in ["0", "1"]:
        assert "".join(c.text for c in parts if c.owner == n) == text
    for c in parts:
        assert len(m.tokenizer(c.input, add_special_tokens=True)["input_ids"]) <= 224
        assert c.text == text[c.start - 18 : c.end - 18]
    assert checked(m.encode(["synthetic"])[0]).shape == (384,)
