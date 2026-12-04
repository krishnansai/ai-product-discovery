"""Read-only local MCP tools; only approved public product fields leave the process."""
import re
from mcp.server import MCPServer
from typing import Annotated
from pydantic import Field
from sqlalchemy import select
from .db import Session
from .models import Product,Revision
from .search import rank
from .schemas import Search
server=MCPServer('Product Discovery (local, read-only)')
@server.tool()
def search_products(problem:Annotated[str,Field(min_length=3,max_length=500)],categories:list[str]|None=None,limit:Annotated[int,Field(ge=1,le=50)]=10)->dict:
 """Search approved public synthetic product profiles by problem; returns no contact data."""
 request=Search(problem=problem,categories=categories or [],limit=limit)
 with Session() as db:
  products=[]
  for p in db.scalars(select(Product).where(Product.status=='active')):
   r=db.get(Revision,p.active_revision) if p.active_revision else None
   if not r:continue
   data={k:r.data[k] for k in ('name','problem_solved','capabilities','limitations','deployment','integrations','pricing_model','documentation_url','categories','evidence') if k in r.data}
   products.append({'product_id':p.id,'slug':p.slug,'data':data})
  matches=rank(request.problem,products,request.categories)[:request.limit]
  return {'ranking_mode':'lexical weighted fields; no sponsorship','matches':matches,'no_match':not bool(matches)}
@server.tool()
def get_product_details(product_id:Annotated[int,Field(gt=0)])->dict:
 """Fetch one approved product's public listing fields. Private contacts and analytics are never included."""
 with Session() as db:
  p=db.get(Product,product_id)
  if not p or p.status!='active' or not p.active_revision:raise ValueError('Approved product not found')
  r=db.get(Revision,p.active_revision)
  return {'product_id':p.id,'slug':p.slug,'data':{k:r.data[k] for k in ('name','problem_solved','capabilities','limitations','deployment','integrations','pricing_model','documentation_url','categories','evidence') if k in r.data}}
if __name__=='__main__':server.run(transport='stdio')
