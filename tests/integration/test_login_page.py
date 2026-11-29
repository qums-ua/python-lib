from qums_fetch import Client


def test_login_page_returns_a_challenge():
    client = Client("unused", "unused", auto_login=False)
    challenge = client.fetch_login_challenge()

    assert isinstance(challenge.token, str)
    assert challenge.token
    assert isinstance(challenge.image_mime, str)
    assert challenge.image_mime.startswith("image/")
    assert isinstance(challenge.image_bytes, bytes)
    assert challenge.image_bytes
