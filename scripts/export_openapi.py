import json
from app.main import app
from pathlib import Path
Path('docs/openapi.json').write_text(json.dumps(app.openapi(),indent=2)+'\n')
