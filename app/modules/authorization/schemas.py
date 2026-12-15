from dataclasses import dataclass
from uuid import UUID

from app.modules.memberships.models import OrganizationMember
from app.modules.users.models import User


@dataclass
class OrganizationAccess:
    user: User
    membership: OrganizationMember

    @property
    def organization_id(self) -> UUID:
        return self.membership.organization_id

    @property
    def role(self) -> str:
        return self.membership.role