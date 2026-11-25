# Google reCAPTCHA v3 example

Register a v3 site key and secret key for your development domain. From this directory:

```sh
pip install -r requirements.txt
export PUBLIC_KEY_V3='your-site-key'
export PRIVATE_KEY_V3='your-secret-key'
python app.py
```

Open http://127.0.0.1:5000/. The POST route verifies the response and requires a score of at least 0.5. Add `127.0.0.1` to your reCAPTCHA domain settings.
