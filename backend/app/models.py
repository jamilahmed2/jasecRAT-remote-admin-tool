from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base
import datetime

class Organization(Base):
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True)
    api_key = Column(String(255), unique=True)
    contact_email = Column(String(255))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    clients = relationship("Client", back_populates="organization")

class Client(Base):
    __tablename__ = "clients"
    
    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    client_id = Column(String(255), unique=True, index=True)
    hostname = Column(String(255))
    platform = Column(String(100))
    last_seen = Column(DateTime, default=datetime.datetime.utcnow)
    is_online = Column(Boolean, default=False)
    
    organization = relationship("Organization", back_populates="clients")

class ClientSession(Base):
    __tablename__ = "client_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(String(255), index=True)
    organization_id = Column(String(255))
    hostname = Column(String(255))
    platform = Column(String(100))
    connected_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_heartbeat = Column(DateTime, default=datetime.datetime.utcnow)
    is_online = Column(Boolean, default=True)