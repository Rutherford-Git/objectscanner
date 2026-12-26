"""Write CI secrets to owner-only temporary files without logging values."""
import base64
import os
from pathlib import Path

os.umask(0o077)
root = Path(os.environ['RUNNER_TEMP'])/'objectscanner-signing'
root.mkdir(mode=0o700)
for env, name in [('P12_BASE64', 'distribution.p12'),
                  ('PROFILE_BASE64', 'ObjectScanner.mobileprovision')]:
    value = os.environ.get(env, '')
    if not value:
        raise SystemExit(f'Missing required secret: {env}')
    (root/name).write_bytes(base64.b64decode(value, validate=True))
password = os.environ.get('P12_PASSWORD', '')
if not password:
    raise SystemExit('Missing required secret: P12_PASSWORD')
(root/'password').write_text(password)
print('Prepared restricted signing files.')
