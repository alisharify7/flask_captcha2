# Google reCAPTCHA v2 and v3 example

Register separate keys for v2 and v3 on your development domain. From this directory:

```sh
pip install -r requirements.txt
export PUBLIC_KEY_V2='your-v2-site-key'
export PRIVATE_KEY_V2='your-v2-secret-key'
export PUBLIC_KEY_V3='your-v3-site-key'
export PRIVATE_KEY_V3='your-v3-secret-key'
python app.py
```

Open http://127.0.0.1:5000/. Each form uses its own namespace and verification route. Add `127.0.0.1` to your reCAPTCHA domain settings.
