"""Verify the actual exported app, not just Xcode's exit status."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import plistlib
import subprocess
import tempfile
import zipfile

ipa = Path('build/ObjectScanner.ipa')
with tempfile.TemporaryDirectory(dir=os.environ['RUNNER_TEMP']) as temp:
    with zipfile.ZipFile(ipa) as archive:
        archive.extractall(temp)
    apps = list((Path(temp)/'Payload').glob('*.app'))
    assert len(apps) == 1, 'Expected exactly one application'
    app = apps[0]
    info = plistlib.loads((app/'Info.plist').read_bytes())
    cms = subprocess.run(['security', 'cms', '-D', '-i', str(app/'embedded.mobileprovision')], capture_output=True, check=True)
    profile = plistlib.loads(cms.stdout)
    entitlements = profile['Entitlements']
    assert info['CFBundleIdentifier'] == 'com.rutherfordgit.objectscanner'
    assert info['CFBundleVersion'] == f"{os.environ['GITHUB_RUN_NUMBER']}.{os.environ['GITHUB_RUN_ATTEMPT']}"
    assert info['CFBundleShortVersionString'] == '0.1'
    assert info.get('ITSAppUsesNonExemptEncryption') is False
    assert profile['TeamIdentifier'] == ['69X3GGKZBQ']
    assert entitlements['application-identifier'] == '69X3GGKZBQ.com.rutherfordgit.objectscanner'
    assert not entitlements.get('get-task-allow', False)
    assert not profile.get('ProvisionedDevices')
    assert not profile.get('ProvisionsAllDevices', False)
    assert profile['ExpirationDate'].replace(tzinfo=timezone.utc) > datetime.now(timezone.utc)
    assert list(app.rglob('NOTICE.txt')), 'Missing upstream attribution'
    assert list(app.rglob('LICENSE.txt')), 'Missing upstream license'
    subprocess.run(['codesign', '--verify', '--deep', '--strict', '--verbose=2', str(app)], check=True)
    evidence = {
        'app_id': '6852465558', 'bundle_id': info['CFBundleIdentifier'],
        'version': info['CFBundleShortVersionString'], 'build': info['CFBundleVersion'],
        'source_commit': os.environ['GITHUB_SHA'], 'profile_uuid': profile['UUID'],
        'profile_expires': profile['ExpirationDate'].isoformat(),
        'sha256': hashlib.sha256(ipa.read_bytes()).hexdigest(),
        'signature_verified': True, 'device_runtime_tested': False,
    }
    Path('build/build-info.json').write_text(json.dumps(evidence, indent=2)+'\n')
    print(json.dumps(evidence, indent=2))
