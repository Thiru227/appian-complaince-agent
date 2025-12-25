from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Document:
    policy_name: str
    policy_version: str
    description: str
    filename: str
    total_chunks: int
    created_at: Optional[datetime] = None
    
    def to_dict(self):
        return {
            'policy_name': self.policy_name,
            'policy_version': self.policy_version,
            'description': self.description,
            'filename': self.filename,
            'total_chunks': self.total_chunks,
            'created_at': self.created_at or datetime.utcnow()
        }


