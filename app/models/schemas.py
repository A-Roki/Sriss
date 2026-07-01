"""统一数据模型 (USDM)"""
from datetime import datetime
from enum import Enum


class AlertSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class AlertStatus(str, Enum):
    NEW = "new"
    ANALYZING = "analyzing"
    CONFIRMED = "confirmed"
    FALSE_POSITIVE = "false_positive"
    RESOLVED = "resolved"


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    VERIFIED = "verified"
    REOPENED = "reopened"


class StandardAlert:
    def __init__(
        self,
        alert_id: str,
        timestamp: datetime,
        source_ip: str,
        target_ip: str,
        alert_type: str,
        severity: AlertSeverity,
        raw_data: dict,
        source_device: str = "",
        description: str = "",
    ):
        self.alert_id = alert_id
        self.timestamp = timestamp
        self.source_ip = source_ip
        self.target_ip = target_ip
        self.alert_type = alert_type
        self.severity = severity
        self.status = AlertStatus.NEW
        self.raw_data = raw_data
        self.source_device = source_device
        self.description = description

    def to_dict(self):
        return {
            "alert_id": self.alert_id,
            "timestamp": self.timestamp.isoformat(),
            "source_ip": self.source_ip,
            "target_ip": self.target_ip,
            "alert_type": self.alert_type,
            "severity": self.severity.value,
            "status": self.status.value,
            "source_device": self.source_device,
            "description": self.description,
        }
