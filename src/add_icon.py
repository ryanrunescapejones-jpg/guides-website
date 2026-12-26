"""Saves game icons for use in guides: python3 src/add_icon.py scurry protectFromMelee
Without a name that exists, it lists close matches. Needs npm. Icons come from the npm package @dava96/osrs-icons."""
import base64, os, re, subprocess, sys, tarfile, tempfile
VERSION = '1.0.34'
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons')
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(['npm', 'pack', f'@dava96/osrs-icons@{VERSION}', '--silent'], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
    with tarfile.open(os.path.join(tmp, os.listdir(tmp)[0])) as t:
        code = '\n'.join(t.extractfile(m).read().decode() for m in t if re.search(r'esm/generated/.*\.js$', m.name))
icons = dict(re.findall(r'const (\w+) = "[^"]*?base64,([A-Za-z0-9+/=]+)', code))
for name in sys.argv[1:]:
    if name in icons:
        open(os.path.join(out, name + '.png'), 'wb').write(base64.b64decode(icons[name])); print('Saved', name)
    else:
        print('No icon called', name + '. Close:', ', '.join([k for k in icons if name.lower() in k.lower()][:20]) or 'none')
