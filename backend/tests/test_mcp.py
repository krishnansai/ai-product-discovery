import asyncio,json,os,sys,tempfile
from pathlib import Path
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters
async def exercise():
 root=Path(__file__).resolve().parents[2]
 with tempfile.TemporaryDirectory() as tmp:
  env=os.environ.copy();env['DATABASE_URL']='sqlite:///'+tmp+'/mcp.db';env['PYTHONPATH']=str(root/'backend')
  from alembic.config import Config
  from alembic import command
  command.upgrade(Config(str(root/'backend/alembic.ini')),'head')
  import subprocess
  subprocess.run([str(root/'.venv/bin/python'),'-m','app.seed'],env=env,cwd=root,check=True,capture_output=True)
  params=StdioServerParameters(command=str(root/'.venv/bin/python'),args=['-m','app.mcp_server'],env=env,cwd=str(root))
  async with Client(params) as client:
    tools=await client.list_tools();assert {t.name for t in tools.tools}=={'search_products','get_product_details'}
    result=await client.call_tool('search_products',{'problem':'prevent unsafe AI agent actions in Kubernetes','limit':5});text=''.join(c.text for c in result.content if hasattr(c,'text'));data=json.loads(text);assert data['matches'] and len(data['matches'])<=5
    details=await client.call_tool('get_product_details',{'product_id':data['matches'][0]['product_id']});private=''.join(c.text for c in details.content if hasattr(c,'text'));assert 'contact_requests' not in private and 'email' not in private
    invalid=await client.call_tool('get_product_details',{'product_id':-1})
    rejected=invalid.is_error
    assert rejected
    return {'tool_count':len(tools.tools),'search_matches':len(data['matches']),'private_fields_excluded':True,'invalid_input_rejected':rejected}
def test_mcp_stdio_client_roundtrip():assert asyncio.run(exercise())['private_fields_excluded']
