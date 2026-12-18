# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.

from pathlib import Path

LICENSE_HEADER = """\
# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. 
# If a copy of the MPL was not distributed with this file, you can obtain one at https://mozilla.org/MPL/2.0/.
"""

ROOT_DIR = Path(__file__).parent.parent

if ROOT_DIR.name == "mutants":
    ROOT_DIR = ROOT_DIR.parent

IGNORE = ROOT_DIR / ".gitignore"
    
with open(IGNORE) as f:
    GIT_IGNORE_RE = f.read().splitlines()
GIT_IGNORE_RE = [line for line in GIT_IGNORE_RE if line and not line.startswith("#")]

def test_license_headers():
	
    
    files = list(ROOT_DIR.rglob("*.py"))

    for file in files:
        rel_path = file.relative_to(ROOT_DIR)
		
        if any(rel_path.match(pattern) or (pattern in str(rel_path)) for pattern in GIT_IGNORE_RE):
            continue
        with open(file) as f:
            content = f.read()
        assert content.startswith(LICENSE_HEADER), f"Missing license header in {file}"