from django.db.models import QuerySet
from rest_framework.exceptions import NotFound

from identities.domain.users import Role
from identities.models import Organization, User


def local_schedule_assignees(organization: Organization) -> QuerySet[User]:
    return organization.users.filter(
        role__in=(Role.ADMIN.value, Role.COACH.value),
        is_active=True,
    )


def superadmin_self(actor: User) -> QuerySet[User]:
    return User.objects.filter(pk=actor.pk, is_superuser=True, is_active=True)


def schedule_assignee(organization: Organization, actor: User, assignee_id: int) -> User:
    if actor.is_superuser and assignee_id == actor.pk:
        assignee = superadmin_self(actor).first()
        if assignee is not None:
            return assignee
    assignee = local_schedule_assignees(organization).filter(pk=assignee_id).first()
    if assignee is None:
        raise NotFound("Le responsable n’est pas admissible dans cette organisation.")
    return assignee


def eligible_schedule_assignees(organization: Organization, actor: User) -> QuerySet[User]:
    candidates = local_schedule_assignees(organization)
    if actor.is_superuser:
        candidates = candidates | superadmin_self(actor)
    return candidates.exclude(email="").order_by("username", "pk").distinct()
