# Flask-captcha2

A Flask extension for Google reCAPTCHA v2, reCAPTCHA v3, and a session-backed image CAPTCHA. Requires Python 3.10 or newer.

[Documentation](https://alisharify7.github.io/flask_captcha2/) · [Examples](./example) · [PyPI](https://pypi.org/project/Flask-captcha2/)

## Install

```sh
pip install flask-captcha2
```

## Google reCAPTCHA v2

Create [reCAPTCHA keys](https://www.google.com/recaptcha/admin/create) for your site's domain. Keep the secret key on the server; pass it through an environment variable or secret manager.

```python
import os
from flask import Flask, render_template, request
from flask_captcha2 import FlaskCaptcha

app = Flask(__name__)
manager = FlaskCaptcha(app)
recaptcha = manager.generate_google_captcha_v2(
    namespace="signup",
    conf={
        "captcha_public_key": os.environ["RECAPTCHA_SITE_KEY"],
        "captcha_private_key": os.environ["RECAPTCHA_SECRET_KEY"],
        "captcha_enabled": True,
    },
)

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        if not recaptcha.is_verify():
            return "CAPTCHA verification failed", 400
        return "Verified"
    return render_template("signup.html")
```

In `templates/signup.html`:

```html
<form method="post">
  {{ captcha.render_captcha(namespace="signup") }}
  <button type="submit">Continue</button>
</form>
```

The CAPTCHA must be checked on the server before processing the form. `captcha_enabled=False` bypasses verification and should only be used intentionally in development or tests.

## Other modes

- **v3:** call `generate_google_captcha_v3` with the same key settings and `captcha_score` between 0 and 1 (default 0.5). Render with `{{ captcha.render_captcha(namespace="signup", parent_form_id="signup-form", button_text="Continue") }}` inside `<form id="signup-form" method="post">`. The widget supplies the submit button.
- **Local image:** set a stable Flask `SECRET_KEY`, call `generate_session_image_captcha(namespace="image")`, render with `{{ captcha.render_captcha(namespace="image") }}`, and check `image.is_verify(captcha_answer=request.form.get("captcha", ""))`. The answer is single use and stored as a keyed digest in the session. See the [image example](./example/image-session-captcha/).

Each CAPTCHA instance needs a distinct namespace. For full runnable apps, see [v2](./example/google_captcha2/), [v3](./example/google_captcha3/), and [combined](./example/google-both-v2andv3/).

## Documentation site

The static site lives in [`docs/index.html`](./docs/index.html). The [Pages workflow](./.github/workflows/pages.yml) deploys it on pushes to `main`. In repository **Settings → Pages**, select **GitHub Actions** as the build and deployment source. The site will be available at `https://alisharify7.github.io/flask_captcha2/` after the first successful run.

## Development

```sh
uv run pytest -q
```

For a single example, install its `requirements.txt`, set the keys listed in its README, then run `python app.py` from that example directory.

MIT license.
