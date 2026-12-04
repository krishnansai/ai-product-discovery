from sqlalchemy import String,Integer,Boolean,Float,Text,ForeignKey,JSON
from sqlalchemy.orm import Mapped,mapped_column
from .db import Base
class User(Base):
    __tablename__='users'; id:Mapped[int]=mapped_column(primary_key=True); email:Mapped[str]=mapped_column(String(254),unique=True); password_hash:Mapped[str]=mapped_column(Text); role:Mapped[str]=mapped_column(String(20)); analytics_consent:Mapped[bool]=mapped_column(Boolean,default=False); created_at:Mapped[float]=mapped_column(Float)
class SessionToken(Base):
    __tablename__='sessions'; digest:Mapped[str]=mapped_column(String(64),primary_key=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id')); expires_at:Mapped[float]=mapped_column(Float)
class Developer(Base):
    __tablename__='developers'; id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id'),unique=True); display_name:Mapped[str]=mapped_column(String(80)); website:Mapped[str|None]=mapped_column(String(400),nullable=True)
class Product(Base):
    __tablename__='products'; id:Mapped[int]=mapped_column(primary_key=True); owner_id:Mapped[int]=mapped_column(ForeignKey('developers.id')); slug:Mapped[str]=mapped_column(String(100),unique=True); status:Mapped[str]=mapped_column(String(20),default='draft'); active_revision:Mapped[int|None]=mapped_column(Integer,nullable=True); created_at:Mapped[float]=mapped_column(Float); updated_at:Mapped[float]=mapped_column(Float)
class Revision(Base):
    __tablename__='revisions'; id:Mapped[int]=mapped_column(primary_key=True); product_id:Mapped[int]=mapped_column(ForeignKey('products.id')); version:Mapped[int]=mapped_column(Integer); data:Mapped[dict]=mapped_column(JSON); status:Mapped[str]=mapped_column(String(20)); submitted_at:Mapped[float|None]=mapped_column(Float,nullable=True); created_at:Mapped[float]=mapped_column(Float)
class Evidence(Base):
    __tablename__='evidence'; id:Mapped[int]=mapped_column(primary_key=True); revision_id:Mapped[int]=mapped_column(ForeignKey('revisions.id')); label:Mapped[str]=mapped_column(String(160)); url:Mapped[str]=mapped_column(String(500)); kind:Mapped[str]=mapped_column(String(40)); reviewed:Mapped[bool]=mapped_column(Boolean,default=False)
class Moderation(Base):
    __tablename__='moderation'; id:Mapped[int]=mapped_column(primary_key=True); revision_id:Mapped[int]=mapped_column(ForeignKey('revisions.id')); moderator_id:Mapped[int]=mapped_column(ForeignKey('users.id')); decision:Mapped[str]=mapped_column(String(20)); reason:Mapped[str]=mapped_column(String(500)); created_at:Mapped[float]=mapped_column(Float)
class Shortlist(Base):
    __tablename__='shortlists'; id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id')); product_id:Mapped[int]=mapped_column(ForeignKey('products.id')); created_at:Mapped[float]=mapped_column(Float)
class ContactRequest(Base):
    __tablename__='contact_requests'; id:Mapped[int]=mapped_column(primary_key=True); buyer_id:Mapped[int]=mapped_column(ForeignKey('users.id')); product_id:Mapped[int]=mapped_column(ForeignKey('products.id')); message:Mapped[str]=mapped_column(String(2000)); consent:Mapped[bool]=mapped_column(Boolean); status:Mapped[str]=mapped_column(String(20),default='local_only'); created_at:Mapped[float]=mapped_column(Float)
class AnalyticsEvent(Base):
    __tablename__='analytics_events'; id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int|None]=mapped_column(ForeignKey('users.id'),nullable=True); product_id:Mapped[int|None]=mapped_column(ForeignKey('products.id'),nullable=True); category:Mapped[str|None]=mapped_column(String(60),nullable=True); kind:Mapped[str]=mapped_column(String(20)); created_at:Mapped[float]=mapped_column(Float)
class DemandSignal(Base):
    __tablename__='demand_signals'; id:Mapped[int]=mapped_column(primary_key=True); category:Mapped[str]=mapped_column(String(60)); consenting_accounts:Mapped[int]=mapped_column(Integer); event_count:Mapped[int]=mapped_column(Integer); updated_at:Mapped[float]=mapped_column(Float)
