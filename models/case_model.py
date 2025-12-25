from dataclasses import dataclass
from typing import Optional

@dataclass
class Case:
    claim_type: str
    state: str
    policy_category: str
    additional_context: Optional[str] = None
    
    def to_dict(self):
        return {
            'claim_type': self.claim_type,
            'state': self.state,
            'policy_category': self.policy_category,
            'additional_context': self.additional_context
        }


