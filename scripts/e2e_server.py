import os,tempfile,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'backend'))
with tempfile.TemporaryDirectory() as d:
 os.environ['DATABASE_URL']='sqlite:///'+d+'/test.db'
 from app.db import Base,engine
 from app.main import app
 from app.seed import seed as seed_data
 Base.metadata.create_all(engine)
 seed_data()
 import uvicorn
 uvicorn.run(app,host='127.0.0.1',port=8002,access_log=False)
