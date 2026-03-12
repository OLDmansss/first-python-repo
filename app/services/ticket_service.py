from datetime import timedelta

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import BusinessException, PermissionDenied, ResourceNotFound
from app.models.device import Device
from app.models.ticket import Ticket
from app.models.ticket_attachment import TicketAttachment
from app.models.ticket_comment import TicketComment
from app.models.ticket_record import TicketRecord
from app.models.user import User
from app.schemas.record import TicketRecordCreateRequest
from app.schemas.ticket import (
    TicketActionRequest,
    TicketAssignRequest,
    TicketCommentRequest,
    TicketCreateRequest,
    TicketUpdateRequest,
)
from app.services.notification_service import NotificationService
from app.utils.enums import NotificationEvent, RecordAction, RoleType, TicketPriority, TicketStatus
from app.utils.ticket_no import generate_ticket_no
from app.utils.time_utils import utcnow


class TicketService:
    STATUS_TRANSITIONS: dict[RecordAction, tuple[set[TicketStatus], TicketStatus | None]] = {
        RecordAction.ACCEPT: ({TicketStatus.PENDING_ACCEPT}, TicketStatus.PENDING_ASSIGN),
        RecordAction.ASSIGN: ({TicketStatus.PENDING_ASSIGN}, TicketStatus.PROCESSING),
        RecordAction.TAKE: ({TicketStatus.PROCESSING}, None),
        RecordAction.FINISH: ({TicketStatus.PROCESSING}, TicketStatus.PENDING_CONFIRM),
        RecordAction.CONFIRM: ({TicketStatus.PENDING_CONFIRM}, TicketStatus.COMPLETED),
        RecordAction.REOPEN: ({TicketStatus.PENDING_CONFIRM, TicketStatus.COMPLETED}, TicketStatus.PROCESSING),
        RecordAction.CANCEL: ({TicketStatus.PENDING_ACCEPT, TicketStatus.PENDING_ASSIGN}, TicketStatus.CANCELLED),
    }

    @staticmethod
    def _base_query():
        return select(Ticket).options(
            selectinload(Ticket.records),
            selectinload(Ticket.attachments),
            selectinload(Ticket.comment),
        )

    @staticmethod
    def get_ticket(db: Session, ticket_id: int) -> Ticket:
        ticket = db.scalar(TicketService._base_query().where(Ticket.id == ticket_id))
        if not ticket:
            raise ResourceNotFound("Ticket not found")
        return ticket

    @staticmethod
    def _ensure_access(ticket: Ticket, actor: User) -> None:
        if actor.role.name == RoleType.ADMIN.value:
            return
        if actor.role.name == RoleType.CUSTOMER.value and ticket.customer_id != actor.id:
            raise PermissionDenied("Ticket is not owned by current customer")
        if actor.role.name == RoleType.ENGINEER.value and ticket.assigned_engineer_id != actor.id:
            raise PermissionDenied("Ticket is not assigned to current engineer")

    @staticmethod
    def _append_record(
        db: Session,
        ticket_id: int,
        operator_id: int,
        action: RecordAction,
        from_status: TicketStatus | None,
        to_status: TicketStatus | None,
        content: str | None,
    ) -> TicketRecord:
        record = TicketRecord(
            ticket_id=ticket_id,
            operator_id=operator_id,
            action=action,
            from_status=from_status,
            to_status=to_status,
            content=content,
        )
        db.add(record)
        return record

    @staticmethod
    def _transition_ticket(
        db: Session,
        ticket: Ticket,
        actor: User,
        action: RecordAction,
        content: str | None,
        assigned_engineer_id: int | None = None,
    ) -> Ticket:
        if action not in TicketService.STATUS_TRANSITIONS:
            raise BusinessException(f"Unsupported action: {action.value}")

        allowed, target = TicketService.STATUS_TRANSITIONS[action]
        if ticket.status not in allowed:
            raise BusinessException(f"Action {action.value} is not allowed from status {ticket.status.value}")

        previous = ticket.status
        if action == RecordAction.ASSIGN:
            if assigned_engineer_id is None:
                raise BusinessException("Engineer is required for assignment")
            ticket.assigned_engineer_id = assigned_engineer_id

        if target is not None:
            ticket.status = target

        now = utcnow()
        if action == RecordAction.TAKE:
            ticket.accepted_at = now
        elif action == RecordAction.FINISH:
            ticket.finished_at = now
        elif action == RecordAction.CANCEL:
            ticket.closed_at = now
        elif action == RecordAction.REOPEN:
            ticket.closed_at = None

        TicketService._append_record(db, ticket.id, actor.id, action, previous, ticket.status, content)
        return ticket

    @staticmethod
    def create_ticket(db: Session, payload: TicketCreateRequest, actor: User) -> Ticket:
        if actor.role.name not in {RoleType.CUSTOMER.value, RoleType.ADMIN.value}:
            raise PermissionDenied("Only customer/admin can create ticket")

        if payload.device_id:
            device = db.get(Device, payload.device_id)
            if not device:
                raise ResourceNotFound("Device not found")
            if actor.role.name == RoleType.CUSTOMER.value and device.owner_user_id != actor.id:
                raise PermissionDenied("You can only submit tickets for your own devices")

        ticket = Ticket(
            ticket_no=generate_ticket_no(),
            title=payload.title,
            description=payload.description,
            ticket_type=payload.ticket_type,
            priority=payload.priority,
            status=TicketStatus.PENDING_ACCEPT,
            customer_id=actor.id,
            device_id=payload.device_id,
        )
        db.add(ticket)
        db.flush()

        TicketService._append_record(
            db,
            ticket_id=ticket.id,
            operator_id=actor.id,
            action=RecordAction.CREATE,
            from_status=None,
            to_status=ticket.status,
            content=payload.description,
        )

        # Notify customer-service users and customer.
        csr_ids = list(
            db.scalars(select(User.id).where(User.role.has(name=RoleType.CUSTOMER_SERVICE.value), User.is_active.is_(True)))
        )
        NotificationService.notify_ticket_created(db, ticket.id, ticket.customer_id, csr_ids)

        db.commit()
        return TicketService.get_ticket(db, ticket.id)

    @staticmethod
    def list_tickets(
        db: Session,
        actor: User,
        page: int = 1,
        page_size: int = 10,
        keyword: str | None = None,
        status: TicketStatus | None = None,
        ticket_type: str | None = None,
        priority: str | None = None,
        customer_id: int | None = None,
        assigned_engineer_id: int | None = None,
    ) -> dict:
        query = TicketService._base_query()
        count_query = select(func.count(Ticket.id))

        conditions = []
        if actor.role.name == RoleType.CUSTOMER.value:
            conditions.append(Ticket.customer_id == actor.id)
        elif actor.role.name == RoleType.ENGINEER.value:
            conditions.append(Ticket.assigned_engineer_id == actor.id)

        if keyword:
            conditions.append(or_(Ticket.title.ilike(f"%{keyword}%"), Ticket.ticket_no.ilike(f"%{keyword}%")))
        if status:
            conditions.append(Ticket.status == status)
        if ticket_type:
            conditions.append(Ticket.ticket_type == ticket_type)
        if priority:
            conditions.append(Ticket.priority == priority)
        if customer_id and actor.role.name in {RoleType.ADMIN.value, RoleType.CUSTOMER_SERVICE.value}:
            conditions.append(Ticket.customer_id == customer_id)
        if assigned_engineer_id and actor.role.name in {RoleType.ADMIN.value, RoleType.CUSTOMER_SERVICE.value}:
            conditions.append(Ticket.assigned_engineer_id == assigned_engineer_id)

        if conditions:
            condition = and_(*conditions)
            query = query.where(condition)
            count_query = count_query.where(condition)

        total = db.scalar(count_query) or 0
        items = list(
            db.scalars(query.order_by(Ticket.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).unique()
        )
        return {"items": items, "total": total, "page": page, "page_size": page_size}

    @staticmethod
    def update_ticket(db: Session, ticket_id: int, payload: TicketUpdateRequest, actor: User) -> Ticket:
        ticket = TicketService.get_ticket(db, ticket_id)
        TicketService._ensure_access(ticket, actor)

        if ticket.status not in {TicketStatus.PENDING_ACCEPT, TicketStatus.PENDING_ASSIGN}:
            raise BusinessException("Ticket cannot be edited in current status")

        updates = payload.model_dump(exclude_unset=True)
        if "device_id" in updates and updates["device_id"] is not None:
            device = db.get(Device, updates["device_id"])
            if not device:
                raise ResourceNotFound("Device not found")
            if actor.role.name == RoleType.CUSTOMER.value and device.owner_user_id != actor.id:
                raise PermissionDenied("Cannot bind ticket to another user's device")

        for field, value in updates.items():
            setattr(ticket, field, value)

        TicketService._append_record(
            db,
            ticket_id=ticket.id,
            operator_id=actor.id,
            action=RecordAction.UPDATE,
            from_status=ticket.status,
            to_status=ticket.status,
            content=payload.description,
        )

        db.commit()
        return TicketService.get_ticket(db, ticket.id)

    @staticmethod
    def cancel_ticket(db: Session, ticket_id: int, actor: User, payload: TicketActionRequest) -> Ticket:
        ticket = TicketService.get_ticket(db, ticket_id)
        if actor.role.name != RoleType.ADMIN.value and ticket.customer_id != actor.id:
            raise PermissionDenied("Only ticket owner can cancel")

        TicketService._transition_ticket(db, ticket, actor, RecordAction.CANCEL, payload.content)
        NotificationService.create_notification(
            db,
            user_id=ticket.customer_id,
            title="Ticket cancelled",
            content=f"Ticket {ticket.ticket_no} has been cancelled.",
            event_type=NotificationEvent.TICKET_UPDATED,
            related_ticket_id=ticket.id,
        )
        db.commit()
        return TicketService.get_ticket(db, ticket.id)

    @staticmethod
    def accept_ticket(db: Session, ticket_id: int, actor: User, payload: TicketActionRequest) -> Ticket:
        if actor.role.name not in {RoleType.CUSTOMER_SERVICE.value, RoleType.ADMIN.value}:
            raise PermissionDenied("Only customer service/admin can accept")

        ticket = TicketService.get_ticket(db, ticket_id)
        TicketService._transition_ticket(db, ticket, actor, RecordAction.ACCEPT, payload.content)

        NotificationService.create_notification(
            db,
            user_id=ticket.customer_id,
            title="Ticket accepted",
            content=f"Ticket {ticket.ticket_no} has been accepted and waiting for assignment.",
            event_type=NotificationEvent.TICKET_UPDATED,
            related_ticket_id=ticket.id,
        )
        db.commit()
        return TicketService.get_ticket(db, ticket.id)

    @staticmethod
    def assign_ticket(db: Session, ticket_id: int, actor: User, payload: TicketAssignRequest) -> Ticket:
        if actor.role.name not in {RoleType.CUSTOMER_SERVICE.value, RoleType.ADMIN.value}:
            raise PermissionDenied("Only customer service/admin can assign")

        engineer = db.get(User, payload.engineer_id)
        if not engineer or engineer.role.name != RoleType.ENGINEER.value:
            raise BusinessException("Assigned user must be an engineer")
        if not engineer.is_active:
            raise BusinessException("Assigned engineer is inactive")

        ticket = TicketService.get_ticket(db, ticket_id)
        TicketService._transition_ticket(
            db,
            ticket,
            actor,
            RecordAction.ASSIGN,
            payload.content,
            assigned_engineer_id=engineer.id,
        )

        NotificationService.create_notification(
            db,
            user_id=engineer.id,
            title="New ticket assigned",
            content=f"Ticket {ticket.ticket_no} has been assigned to you.",
            event_type=NotificationEvent.TICKET_ASSIGNED,
            related_ticket_id=ticket.id,
        )

        NotificationService.create_notification(
            db,
            user_id=ticket.customer_id,
            title="Ticket assigned",
            content=f"Ticket {ticket.ticket_no} has been assigned to an engineer.",
            event_type=NotificationEvent.TICKET_UPDATED,
            related_ticket_id=ticket.id,
        )

        db.commit()
        return TicketService.get_ticket(db, ticket.id)

    @staticmethod
    def take_ticket(db: Session, ticket_id: int, actor: User, payload: TicketActionRequest) -> Ticket:
        ticket = TicketService.get_ticket(db, ticket_id)
        if actor.role.name != RoleType.ADMIN.value and ticket.assigned_engineer_id != actor.id:
            raise PermissionDenied("Ticket is not assigned to current engineer")

        TicketService._transition_ticket(db, ticket, actor, RecordAction.TAKE, payload.content)
        db.commit()
        return TicketService.get_ticket(db, ticket.id)

    @staticmethod
    def finish_ticket(db: Session, ticket_id: int, actor: User, payload: TicketActionRequest) -> Ticket:
        ticket = TicketService.get_ticket(db, ticket_id)
        if actor.role.name != RoleType.ADMIN.value and ticket.assigned_engineer_id != actor.id:
            raise PermissionDenied("Ticket is not assigned to current engineer")

        TicketService._transition_ticket(db, ticket, actor, RecordAction.FINISH, payload.content)
        NotificationService.create_notification(
            db,
            user_id=ticket.customer_id,
            title="Ticket pending confirmation",
            content=f"Ticket {ticket.ticket_no} is finished and waiting for your confirmation.",
            event_type=NotificationEvent.TICKET_FINISHED,
            related_ticket_id=ticket.id,
        )
        db.commit()
        return TicketService.get_ticket(db, ticket.id)

    @staticmethod
    def confirm_ticket(db: Session, ticket_id: int, actor: User, payload: TicketActionRequest) -> Ticket:
        ticket = TicketService.get_ticket(db, ticket_id)
        if actor.role.name != RoleType.ADMIN.value and ticket.customer_id != actor.id:
            raise PermissionDenied("Only ticket owner can confirm")

        TicketService._transition_ticket(db, ticket, actor, RecordAction.CONFIRM, payload.content)
        NotificationService.create_notification(
            db,
            user_id=ticket.customer_id,
            title="Please rate your ticket",
            content=f"Ticket {ticket.ticket_no} is completed. You can submit a comment now.",
            event_type=NotificationEvent.TICKET_PENDING_COMMENT,
            related_ticket_id=ticket.id,
        )
        db.commit()
        return TicketService.get_ticket(db, ticket.id)

    @staticmethod
    def reopen_ticket(db: Session, ticket_id: int, actor: User, payload: TicketActionRequest) -> Ticket:
        ticket = TicketService.get_ticket(db, ticket_id)
        if actor.role.name != RoleType.ADMIN.value and ticket.customer_id != actor.id:
            raise PermissionDenied("Only ticket owner can reopen")

        TicketService._transition_ticket(db, ticket, actor, RecordAction.REOPEN, payload.content)

        if ticket.assigned_engineer_id:
            NotificationService.create_notification(
                db,
                user_id=ticket.assigned_engineer_id,
                title="Ticket reopened",
                content=f"Ticket {ticket.ticket_no} has been reopened by customer.",
                event_type=NotificationEvent.TICKET_UPDATED,
                related_ticket_id=ticket.id,
            )

        db.commit()
        return TicketService.get_ticket(db, ticket.id)

    @staticmethod
    def add_record(db: Session, ticket_id: int, actor: User, payload: TicketRecordCreateRequest) -> TicketRecord:
        ticket = TicketService.get_ticket(db, ticket_id)
        if actor.role.name not in {RoleType.ENGINEER.value, RoleType.CUSTOMER_SERVICE.value, RoleType.ADMIN.value}:
            raise PermissionDenied("Insufficient permission for record writing")

        if actor.role.name == RoleType.ENGINEER.value and ticket.assigned_engineer_id != actor.id:
            raise PermissionDenied("Ticket is not assigned to current engineer")

        record = TicketService._append_record(
            db,
            ticket_id=ticket.id,
            operator_id=actor.id,
            action=RecordAction.ADD_RECORD,
            from_status=ticket.status,
            to_status=ticket.status,
            content=payload.content,
        )
        db.commit()
        db.refresh(record)
        return record

    @staticmethod
    def list_records(db: Session, ticket_id: int, actor: User) -> list[TicketRecord]:
        ticket = TicketService.get_ticket(db, ticket_id)
        TicketService._ensure_access(ticket, actor)
        return list(
            db.scalars(select(TicketRecord).where(TicketRecord.ticket_id == ticket_id).order_by(TicketRecord.id.asc()))
        )

    @staticmethod
    def create_comment(db: Session, ticket_id: int, actor: User, payload: TicketCommentRequest) -> TicketComment:
        ticket = TicketService.get_ticket(db, ticket_id)
        if actor.role.name != RoleType.ADMIN.value and ticket.customer_id != actor.id:
            raise PermissionDenied("Only ticket owner can comment")

        if ticket.status not in {TicketStatus.COMPLETED, TicketStatus.CLOSED}:
            raise BusinessException("Ticket can only be commented after completion")

        exists = db.scalar(select(TicketComment).where(TicketComment.ticket_id == ticket_id))
        if exists:
            raise BusinessException("Ticket already has a comment")

        comment = TicketComment(
            ticket_id=ticket_id,
            user_id=actor.id,
            score=payload.score,
            content=payload.content,
            is_resolved=payload.is_resolved,
        )
        db.add(comment)

        if ticket.status == TicketStatus.COMPLETED:
            previous = ticket.status
            ticket.status = TicketStatus.CLOSED
            ticket.closed_at = utcnow()
            TicketService._append_record(
                db,
                ticket_id=ticket.id,
                operator_id=actor.id,
                action=RecordAction.UPDATE,
                from_status=previous,
                to_status=TicketStatus.CLOSED,
                content="Closed after customer comment",
            )

        db.commit()
        db.refresh(comment)
        return comment

    @staticmethod
    def add_attachment(
        db: Session,
        ticket_id: int,
        actor: User,
        file_name: str,
        file_path: str,
        file_url: str,
        content_type: str,
    ) -> TicketAttachment:
        ticket = TicketService.get_ticket(db, ticket_id)
        TicketService._ensure_access(ticket, actor)

        attachment = TicketAttachment(
            ticket_id=ticket.id,
            file_name=file_name,
            file_path=file_path,
            file_url=file_url,
            content_type=content_type,
            uploaded_by=actor.id,
        )
        db.add(attachment)
        db.commit()
        db.refresh(attachment)
        return attachment

    @staticmethod
    def list_attachments(db: Session, ticket_id: int, actor: User) -> list[TicketAttachment]:
        ticket = TicketService.get_ticket(db, ticket_id)
        TicketService._ensure_access(ticket, actor)
        return list(
            db.scalars(select(TicketAttachment).where(TicketAttachment.ticket_id == ticket_id).order_by(TicketAttachment.id.asc()))
        )

    @staticmethod
    def estimate_sla_hours(ticket: Ticket) -> int:
        if ticket.priority == TicketPriority.URGENT:
            return 2
        return 24

    @staticmethod
    def is_sla_timeout(ticket: Ticket) -> bool:
        if ticket.status in {TicketStatus.COMPLETED, TicketStatus.CLOSED, TicketStatus.CANCELLED}:
            return False
        deadline = ticket.created_at + timedelta(hours=TicketService.estimate_sla_hours(ticket))
        return utcnow() > deadline
