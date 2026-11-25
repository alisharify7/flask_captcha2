"""Behavior checks for the documented public API."""

from unittest.mock import Mock

import pytest
from flask import Flask

from flask_captcha2 import FlaskCaptcha


def manager():
    app = Flask(__name__)
    app.config.update(TESTING=True, SECRET_KEY="test-only-secret")
    return app, FlaskCaptcha(app)


def config(**changes):
    return {
        "captcha_public_key": "site-key",
        "captcha_private_key": "secret-key",
        "captcha_enabled": True,
        **changes,
    }


def test_google_v2_render_and_verify(monkeypatch):
    app, captcha_manager = manager()
    captcha = captcha_manager.generate_google_captcha_v2("signup", conf=config())
    with app.test_request_context():
        assert 'data-sitekey="site-key"' in captcha_manager.render_captcha(namespace="signup")
    with app.test_request_context("/", method="POST"):
        assert captcha.is_verify() is False
    response = Mock(status_code=200)
    response.json.return_value = {"success": True}
    call = Mock(return_value=response)
    monkeypatch.setattr("flask_captcha2.google_captcha.captcha2.requests.post", call)
    with app.test_request_context("/", method="POST", data={"g-recaptcha-response": "token"}):
        assert captcha.is_verify() is True
    assert call.call_args.kwargs["data"] == {"secret": "secret-key", "response": "token"}
    assert call.call_args.kwargs["timeout"] == 5
    call.side_effect = __import__("requests").Timeout()
    with app.test_request_context("/", method="POST", data={"g-recaptcha-response": "token"}):
        assert captcha.is_verify() is False


def test_google_v3_score_and_verification(monkeypatch):
    app, captcha_manager = manager()
    captcha = captcha_manager.generate_google_captcha_v3("signin", conf=config(captcha_score=0.7))
    assert captcha.SCORE == 0.7
    response = Mock(status_code=200)
    response.json.return_value = {"success": True, "score": 0.6}
    monkeypatch.setattr("flask_captcha2.google_captcha.captcha3.requests.post", Mock(return_value=response))
    with app.test_request_context("/", method="POST", data={"g-recaptcha-response": "token"}):
        assert captcha.is_verify() is False
        response.json.return_value = {"success": True, "score": 0.8}
        assert captcha.is_verify() is True
        response.json.return_value = {"success": True}
        assert captcha.is_verify() is False
    with pytest.raises(ValueError, match="captcha_score"):
        captcha_manager.generate_google_captcha_v3("invalid", conf=config(captcha_score=1.5))


def test_local_image_answer_is_single_use_and_names_are_unique():
    app, captcha_manager = manager()
    image = captcha_manager.generate_session_image_captcha("image")
    assert image.NAMESPACE == "image"
    with pytest.raises(ValueError, match="duplicated"):
        captcha_manager.generate_session_image_captcha("image")
    with app.test_request_context():
        captcha_manager.render_captcha(namespace="image")
        assert image.get_answer()
        assert len(image.get_answer()["digest"]) == 64
        image.set_answer("known-answer")
        assert "known-answer" not in str(image.get_answer())
        assert image.is_verify("known-answer") is True
        assert image.is_verify("known-answer") is False


def test_factory_dispatch():
    _, captcha_manager = manager()
    captcha = captcha_manager.create("google-captcha-v2", namespace="signup", conf=config())
    assert captcha.NAMESPACE == "signup"
    with pytest.raises(RuntimeError, match="invalid captcha type"):
        captcha_manager.create("unknown", namespace="other")


@pytest.mark.parametrize("directory", ["google_captcha2", "google_captcha3", "google-both-v2andv3", "image-session-captcha"])
def test_example_homepages_render(directory, monkeypatch):
    import importlib.util
    from pathlib import Path

    for version in ("V2", "V3"):
        monkeypatch.setenv(f"PUBLIC_KEY_{version}", "test-site-key")
        monkeypatch.setenv(f"PRIVATE_KEY_{version}", "test-secret-key")
    monkeypatch.setenv("FLASK_SECRET_KEY", "test-only-secret")
    path = Path(__file__).resolve().parents[1] / "example" / directory / "app.py"
    spec = importlib.util.spec_from_file_location(f"example_{directory}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.app.config["TESTING"] = True
    module.app.template_folder = str(path.parent / "templates")
    response = module.app.test_client().get("/")
    assert response.status_code == 200
    assert b"<form" in response.data
