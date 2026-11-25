# Google reCAPTCHA v2 example

Register a v2 site key and secret key for your development domain. From this directory:

```sh
pip install -r requirements.txt
export PUBLIC_KEY_V2='your-site-key'
export PRIVATE_KEY_V2='your-secret-key'
python app.py
```

Open http://127.0.0.1:5000/. The page shows a checkbox and an invisible v2 example. The secret stays in the environment; both form routes verify the submitted response on the server. Add `127.0.0.1` to your reCAPTCHA domain settings.
