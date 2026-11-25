# Local image CAPTCHA example

From this directory:

```sh
pip install flask-captcha2
export FLASK_SECRET_KEY='a-long-random-secret-for-local-testing'
python app.py
```

Open http://127.0.0.1:5000/. A keyed answer digest is stored in Flask's signed session and consumed after one verification attempt. Set `FLASK_SECRET_KEY` to a stable, private random value in any deployed app.
