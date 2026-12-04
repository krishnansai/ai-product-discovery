import re
from pydantic import BaseModel,ConfigDict,EmailStr,Field,HttpUrl,field_validator
class Strict(BaseModel):model_config=ConfigDict(extra='forbid')
class Register(Strict):email:EmailStr;password:str=Field(min_length=12,max_length=256);display_name:str=Field(min_length=2,max_length=80)
class Login(Strict):email:EmailStr;password:str=Field(min_length=1,max_length=256)
class ProductData(Strict):
 name:str=Field(min_length=2,max_length=100); problem_solved:str=Field(min_length=20,max_length=800); capabilities:list[str]=Field(min_length=1,max_length=12); limitations:list[str]=Field(min_length=1,max_length=12); deployment:str=Field(min_length=2,max_length=80); integrations:list[str]=Field(default=[],max_length=20); pricing_model:str=Field(min_length=2,max_length=80); documentation_url:HttpUrl; evidence:list[dict]=Field(default=[],max_length=10); categories:list[str]=Field(min_length=1,max_length=5)
 @field_validator('evidence')
 @classmethod
 def safe_evidence(cls,values):
  for item in values:
   if set(item)-{'label','url','kind'}:raise ValueError('Evidence accepts label, url and kind only')
   if not re.fullmatch(r'https://example\.test/[A-Za-z0-9_./-]{1,200}',item.get('url','')):raise ValueError('Evidence URLs must use the local synthetic example.test host')
   if len(item.get('label',''))>160:raise ValueError('Evidence label too long')
  return values
class ProductDraft(Strict):slug:str=Field(pattern=r'^[a-z0-9]+(?:-[a-z0-9]+)*$',max_length=100);data:ProductData
class Moderate(Strict):decision:str=Field(pattern='^(approve|reject)$');reason:str=Field(min_length=5,max_length=500)
class Search(Strict):problem:str=Field(min_length=3,max_length=500);categories:list[str]=Field(default=[],max_length=5);deployment:str|None=Field(default=None,max_length=80);integrations:list[str]=Field(default=[],max_length=20);limit:int=Field(default=20,ge=1,le=50)
class Contact(Strict):message:str=Field(min_length=10,max_length=2000);consent:bool
class Consent(Strict):analytics_consent:bool
class Event(Strict):kind:str=Field(pattern='^(impression|click)$');product_id:int=Field(gt=0)
