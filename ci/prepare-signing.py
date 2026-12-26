"""Write CI secrets to owner-only temporary files without logging values."""
import base64
import json
import os
from pathlib import Path
import plistlib
import secrets
import shlex
import subprocess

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

def security(*args):
    result = subprocess.run(['security', *args], capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(f'security {args[0]} failed: {result.stderr.strip()}')
    return result

# asc 7.14.0 signing run requires device-bound profiles, not App Store ones.
# Install this distribution identity in a disposable keychain instead.
original = shlex.split(security('list-keychains', '-d', 'user').stdout)
(root/'original-keychains.json').write_text(json.dumps(original))
keychain = str(root/'build.keychain-db')
keychain_password = secrets.token_urlsafe(32)
security('create-keychain', '-p', keychain_password, keychain)
security('set-keychain-settings', '-lut', '21600', keychain)
security('unlock-keychain', '-p', keychain_password, keychain)
security('import', str(root/'distribution.p12'), '-k', keychain,
         '-P', password, '-T', '/usr/bin/codesign', '-T', '/usr/bin/security')
security('set-key-partition-list', '-S', 'apple-tool:,apple:,codesign:',
         '-s', '-k', keychain_password, keychain)
security('list-keychains', '-d', 'user', '-s', keychain, *original)
profile = plistlib.loads(security('cms', '-D', '-i', str(root/'ObjectScanner.mobileprovision')).stdout.encode())
assert profile['TeamIdentifier'] == ['69X3GGKZBQ']
assert profile['Entitlements']['application-identifier'] == '69X3GGKZBQ.com.rutherfordgit.objectscanner'
profile_dir = Path.home()/'Library/Developer/Xcode/UserData/Provisioning Profiles'
profile_dir.mkdir(parents=True, exist_ok=True)
installed = profile_dir/(profile['UUID']+'.mobileprovision')
if installed.exists():
    raise SystemExit('Refusing to overwrite an existing provisioning profile')
(root/'installed-profile').write_text(str(installed))
installed.write_bytes((root/'ObjectScanner.mobileprovision').read_bytes())
print('Installed distribution identity and profile into isolated CI signing storage.')
