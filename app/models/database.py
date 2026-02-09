from datetime import datetime
import hashlib
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()


class SearchHistory(Base):
    """Store search history with privacy protection"""
    __tablename__ = 'search_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_hash = Column(String(64), nullable=False, index=True)  # Hashed user ID
    text_hash = Column(String(64), nullable=False)  # Hashed text for privacy
    text_preview = Column(String(100))  # Optional: only first 100 chars
    
    result_type = Column(String(20))  # 'fake', 'real', 'uncertain'
    confidence = Column(Float)
    text_length = Column(Integer)
    word_count = Column(Integer)
    ai_enabled = Column(Boolean, default=False)
    verification_enabled = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<SearchHistory(id={self.id}, result={self.result_type}, confidence={self.confidence})>"


class DatabaseManager:
    """Manage database operations with privacy"""
    
    def __init__(self, db_path='sqlite:///truthlens.db'):
        """Initialize database connection"""
        self.engine = create_engine(db_path, echo=False)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
    
    @staticmethod
    def hash_data(data):
        """Hash sensitive data using SHA-256"""
        return hashlib.sha256(data.encode('utf-8')).hexdigest()
    
    def add_search(self, text, detection_result, metadata, user_id=None, store_preview=False):
        """
        Add search to history with privacy protection
        
        Args:
            text: Original text searched
            detection_result: ML detection results
            metadata: Additional metadata
            user_id: Optional user identifier (will be hashed)
            store_preview: Whether to store first 100 chars (default: False)
        """
        session = self.Session()
        try:
            # Hash user ID for privacy
            user_hash = self.hash_data(user_id) if user_id else self.hash_data('anonymous')
            
            # Hash the text content
            text_hash = self.hash_data(text)
            
            # Optional: Store preview (disabled by default)
            text_preview = text[:100] if store_preview else None
            
            record = SearchHistory(
                user_hash=user_hash,
                text_hash=text_hash,
                text_preview=text_preview,
                result_type=detection_result.get('result', 'unknown'),
                confidence=detection_result.get('confidence', 0.0),
                text_length=metadata.get('text_length', 0),
                word_count=metadata.get('word_count', 0),
                ai_enabled=metadata.get('ai_enabled', False),
                verification_enabled=metadata.get('verification_enabled', False)
            )
            
            session.add(record)
            session.commit()
            return record.id
            
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_user_history(self, user_id, limit=10):
        """Get user's search history (without original text)"""
        session = self.Session()
        try:
            user_hash = self.hash_data(user_id)
            records = session.query(SearchHistory)\
                .filter(SearchHistory.user_hash == user_hash)\
                .order_by(SearchHistory.created_at.desc())\
                .limit(limit)\
                .all()
            
            return [{
                'id': r.id,
                'result_type': r.result_type,
                'confidence': r.confidence,
                'text_length': r.text_length,
                'word_count': r.word_count,
                'ai_enabled': r.ai_enabled,
                'created_at': r.created_at.isoformat(),
                'preview': r.text_preview if r.text_preview else '[Privacy Protected]'
            } for r in records]
            
        finally:
            session.close()
    
    def get_statistics(self):
        """Get anonymous statistics"""
        session = self.Session()
        try:
            total = session.query(SearchHistory).count()
            fake = session.query(SearchHistory).filter(SearchHistory.result_type == 'fake').count()
            real = session.query(SearchHistory).filter(SearchHistory.result_type == 'real').count()
            
            return {
                'total_searches': total,
                'fake_detected': fake,
                'real_detected': real,
                'detection_rate': (fake / total) if total > 0 else 0
            }
        finally:
            session.close()
    
    def delete_user_data(self, user_id):
        """Delete all data for a user (GDPR compliance)"""
        session = self.Session()
        try:
            user_hash = self.hash_data(user_id)
            session.query(SearchHistory)\
                .filter(SearchHistory.user_hash == user_hash)\
                .delete()
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def delete_search_by_id(self, search_id):
        """Delete a specific search by ID"""
        session = self.Session()
        try:
            # Find the search record
            record = session.query(SearchHistory).filter(SearchHistory.id == search_id).first()
            
            if record is None:
                return False  # Search not found
            
            # Delete the search
            session.delete(record)
            session.commit()
            return True  # Successfully deleted
            
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()


# Global database instance
db_manager = None

def get_db():
    """Get or create database manager instance"""
    global db_manager
    if db_manager is None:
        db_manager = DatabaseManager()
    return db_manager