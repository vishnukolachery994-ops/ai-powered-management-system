from sqlalchemy import Column, Integer, String, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from db.mysql_config import Base

class Role(Base):
    """
    Requirement 1: RBAC Roles (Admin, User)
    """
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)  # 'Admin' or 'User'

    # Relationship to users
    users = relationship("User", back_populates="role")

class User(Base):
    """
    Requirement 1 & 2: User Management with Role-based relationship
    """
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id"))
    
    # Relationships
    role = relationship("Role", back_populates="users")
    tasks = relationship("Task", back_populates="assigned_user")
    logs = relationship("ActivityLog", back_populates="user")
    documents = relationship("Document", back_populates="owner")

class Task(Base):
    """
    Requirement 5 & 6: Task Management with Dynamic Filtering.
    Note: 'assigned_to' is the column name in MySQL.
    """
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    
    # Status used for Filtering: 'Pending' or 'Completed'
    status = Column(String(50), default="Pending", index=True) 
    
    # This must match what you use in your Pydantic schemas and API payload
    assigned_to = Column(Integer, ForeignKey("users.id"), index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship back to the user it is assigned to
    assigned_user = relationship("User", back_populates="tasks")

class Document(Base):
    """
    Requirement 3: Document Metadata Storage.
    Requirement 2: Relational schema.
    """
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    metadata_info = Column(Text) # Stores AI summaries or extraction metadata
    upload_date = Column(DateTime, default=datetime.utcnow)
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    
    # Relationship to identify the Admin who uploaded the document
    owner = relationship("User", back_populates="documents")

class ActivityLog(Base):
    """
    Requirement 7 & 8: Mandatory Activity Logging and Analytics.
    Tracks: 'Login', 'Search', 'Task update', 'Document upload'.
    """
    __tablename__ = "activity_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    action = Column(String(100), nullable=False, index=True) 
    
    # Stores specific info, e.g., the search query string for Requirement 8
    details = Column(Text, nullable=True) 
    timestamp = Column(DateTime, default=datetime.utcnow)

    # Relationship to identify who performed the action
    user = relationship("User", back_populates="logs")