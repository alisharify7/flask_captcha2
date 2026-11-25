"""
example :
    google captcha version 2 and version 3 together
"""

import os

from flask import Flask, render_template

from flask_captcha2 import FlaskCaptcha

app = Flask(__name__)


# creating each captcha object config
google_captcha2_config_list = {
    "captcha_private_key": os.environ.get("PRIVATE_KEY_V2", ""),
    "captcha_public_key": os.environ.get("PUBLIC_KEY_V2", ""),
    "captcha_enabled": True,  # captcha status <True, False> True: Production , False: development
    "captcha_log": True,  # show captcha logs in console
    "captcha_language": "en",  # captcha language
}

google_captcha3_config_list = {
    "captcha_private_key": os.environ.get("PRIVATE_KEY_V3", ""),
    "captcha_public_key": os.environ.get("PUBLIC_KEY_V3", ""),
    "captcha_enabled": True,  # captcha status <True, False> True: Production , False: development
    "captcha_score": 0.5,  # google captcha version3 works with scores
    "captcha_log": True,  # show captcha requests and logs in terminal > stdout
}

Master_captcha = FlaskCaptcha(app=app)  # app is required
google_captcha2 = Master_captcha.generate_google_captcha_v2(
    namespace="g-captcha2", conf=google_captcha2_config_list
)  # pass config directly to method
google_captcha3 = Master_captcha.generate_google_captcha_v3(
    namespace="g-captcha3", conf=google_captcha3_config_list
)  # pass config directly to method


@app.post("/v3")
def submit_captcha_version3_post():
    """validate a google-captcha version3"""
    if google_captcha3.is_verify():
        return "google captcha version3 is ok"
    else:
        return "invalid captcha"


@app.post("/v2")
def submit_captcha_version2_post():
    """validate a google-captcha version2"""
    if google_captcha2.is_verify():
        return "google captcha version2 is ok"
    else:
        return "invalid captcha"


@app.get("/")
def index_get():
    """index view: get method"""
    return render_template("login.html")


if __name__ == "__main__":
    app.run(debug=True)
