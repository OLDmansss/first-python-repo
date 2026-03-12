from enum import Enum


class RoleType(str, Enum):
    CUSTOMER = "customer"
    CUSTOMER_SERVICE = "customer_service"
    ENGINEER = "engineer"
    ADMIN = "admin"


# Stage enum aliases for explicit naming requirements.
UserRoleEnum = RoleType


class OnlineStatus(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    UNKNOWN = "unknown"


class DeviceStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    RETIRED = "retired"


class TicketType(str, Enum):
    REPAIR = "repair"
    INSTALL = "install"
    CONSULT = "consult"
    COMPLAINT = "complaint"


class TicketPriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


TicketPriorityEnum = TicketPriority


class TicketStatus(str, Enum):
    PENDING_ACCEPT = "pending_accept"
    PENDING_ASSIGN = "pending_assign"
    PROCESSING = "processing"
    PENDING_CONFIRM = "pending_confirm"
    COMPLETED = "completed"
    CLOSED = "closed"
    CANCELLED = "cancelled"


TicketStatusEnum = TicketStatus


class RecordAction(str, Enum):
    CREATE = "create"
    ACCEPT = "accept"
    ASSIGN = "assign"
    TAKE = "take"
    ADD_RECORD = "add_record"
    FINISH = "finish"
    CONFIRM = "confirm"
    REOPEN = "reopen"
    CANCEL = "cancel"
    UPDATE = "update"


class NotificationEvent(str, Enum):
    TICKET_CREATED = "ticket_created"
    TICKET_ASSIGNED = "ticket_assigned"
    TICKET_UPDATED = "ticket_updated"
    TICKET_FINISHED = "ticket_finished"
    TICKET_PENDING_COMMENT = "ticket_pending_comment"
    TICKET_SLA_TIMEOUT = "ticket_sla_timeout"


NotificationTypeEnum = NotificationEvent
