"""Database models for the Park Assist application."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db


class User(db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    checkpoint_id: Mapped[int] = mapped_column(ForeignKey("checkpoints.id"), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    checkpoint: Mapped[Checkpoint] = relationship(
        back_populates="stationed_users", foreign_keys=[checkpoint_id]
    )


class Estate(db.Model):
    __tablename__ = "estates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    courts: Mapped[list[Court]] = relationship(back_populates="estate")
    checkpoints: Mapped[list[Checkpoint]] = relationship(back_populates="estate")


class Court(db.Model):
    __tablename__ = "courts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    estate_id: Mapped[int] = mapped_column(ForeignKey("estates.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    estate: Mapped[Estate] = relationship(back_populates="courts")
    checkpoints: Mapped[list[Checkpoint]] = relationship(back_populates="court")
    residents: Mapped[list[Resident]] = relationship(back_populates="court")
    parking_slots: Mapped[list[ParkingSlot]] = relationship(back_populates="court")
    parking_records: Mapped[list[ParkingRecord]] = relationship(back_populates="court")


class Checkpoint(db.Model):
    __tablename__ = "checkpoints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    estate_id: Mapped[int] = mapped_column(ForeignKey("estates.id"), nullable=False)
    court_id: Mapped[int | None] = mapped_column(ForeignKey("courts.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    estate: Mapped[Estate] = relationship(back_populates="checkpoints")
    court: Mapped[Court | None] = relationship(back_populates="checkpoints")
    stationed_users: Mapped[list[User]] = relationship(
        back_populates="checkpoint", foreign_keys="User.checkpoint_id"
    )
    registration_vehicles: Mapped[list[Vehicle]] = relationship(
        back_populates="registered_at_checkpoint",
        foreign_keys="Vehicle.registered_at_checkpoint_id",
    )
    logs: Mapped[list[CheckpointLog]] = relationship(back_populates="checkpoint")
    movement_history: Mapped[list[MovementHistory]] = relationship(back_populates="checkpoint")


class Resident(db.Model):
    __tablename__ = "residents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    unit_number: Mapped[str] = mapped_column(String(50), nullable=False)
    court_id: Mapped[int] = mapped_column(ForeignKey("courts.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    court: Mapped[Court] = relationship(back_populates="residents")
    visitors: Mapped[list[Visitor]] = relationship(back_populates="host_resident")
    vehicles: Mapped[list[Vehicle]] = relationship(back_populates="owner_resident")
    notifications: Mapped[list[Notification]] = relationship(back_populates="recipient_resident")


class Visitor(db.Model):
    __tablename__ = "visitors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str] = mapped_column(String(50), nullable=False)
    id_number: Mapped[str] = mapped_column(String(100), nullable=False)
    host_resident_id: Mapped[int] = mapped_column(ForeignKey("residents.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    host_resident: Mapped[Resident] = relationship(back_populates="visitors")
    vehicles: Mapped[list[Vehicle]] = relationship(back_populates="owner_visitor")
    notifications: Mapped[list[Notification]] = relationship(back_populates="recipient_visitor")


class Vehicle(db.Model):
    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plate_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    make: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    color: Mapped[str] = mapped_column(String(50), nullable=False)
    vehicle_category: Mapped[str] = mapped_column(String(50), nullable=False)
    owner_resident_id: Mapped[int | None] = mapped_column(ForeignKey("residents.id"))
    owner_visitor_id: Mapped[int | None] = mapped_column(ForeignKey("visitors.id"))
    registered_at_checkpoint_id: Mapped[int] = mapped_column(ForeignKey("checkpoints.id"), nullable=False)
    registered_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    owner_resident: Mapped[Resident | None] = relationship(back_populates="vehicles")
    owner_visitor: Mapped[Visitor | None] = relationship(back_populates="vehicles")
    registered_at_checkpoint: Mapped[Checkpoint] = relationship(
        back_populates="registration_vehicles", foreign_keys=[registered_at_checkpoint_id]
    )
    registered_by: Mapped[User] = relationship(foreign_keys=[registered_by_user_id])
    checkpoint_logs: Mapped[list[CheckpointLog]] = relationship(back_populates="vehicle")
    parking_records: Mapped[list[ParkingRecord]] = relationship(back_populates="vehicle")
    movement_history: Mapped[list[MovementHistory]] = relationship(back_populates="vehicle")


class CheckpointLog(db.Model):
    __tablename__ = "checkpoint_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), nullable=False)
    checkpoint_id: Mapped[int] = mapped_column(ForeignKey("checkpoints.id"), nullable=False)
    verified_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    action: Mapped[str] = mapped_column(String(20), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    notes: Mapped[str | None] = mapped_column(String(500))

    vehicle: Mapped[Vehicle] = relationship(back_populates="checkpoint_logs")
    checkpoint: Mapped[Checkpoint] = relationship(back_populates="logs")
    verified_by: Mapped[User] = relationship(foreign_keys=[verified_by_user_id])


class ParkingSlot(db.Model):
    __tablename__ = "parking_slots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    court_id: Mapped[int] = mapped_column(ForeignKey("courts.id"), nullable=False)
    slot_number: Mapped[str] = mapped_column(String(50), nullable=False)
    is_occupied: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    court: Mapped[Court] = relationship(back_populates="parking_slots")
    parking_records: Mapped[list[ParkingRecord]] = relationship(back_populates="parking_slot")


class ParkingRecord(db.Model):
    __tablename__ = "parking_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), nullable=False)
    court_id: Mapped[int] = mapped_column(ForeignKey("courts.id"), nullable=False)
    parking_slot_id: Mapped[int | None] = mapped_column(ForeignKey("parking_slots.id"))
    location_description: Mapped[str] = mapped_column(String(500), nullable=False)
    parked_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    left_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(20), nullable=False)

    vehicle: Mapped[Vehicle] = relationship(back_populates="parking_records")
    court: Mapped[Court] = relationship(back_populates="parking_records")
    parking_slot: Mapped[ParkingSlot | None] = relationship(back_populates="parking_records")
    blocking_incidents: Mapped[list[BlockingIncident]] = relationship(
        back_populates="blocking_parking_record"
    )
    movement_history: Mapped[list[MovementHistory]] = relationship(back_populates="parking_record")


class BlockingIncident(db.Model):
    __tablename__ = "blocking_incidents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    blocking_vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), nullable=False)
    blocked_vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), nullable=False)
    blocking_parking_record_id: Mapped[int] = mapped_column(ForeignKey("parking_records.id"), nullable=False)
    reported_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    reported_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(20), nullable=False)

    blocking_vehicle: Mapped[Vehicle] = relationship(foreign_keys=[blocking_vehicle_id])
    blocked_vehicle: Mapped[Vehicle] = relationship(foreign_keys=[blocked_vehicle_id])
    blocking_parking_record: Mapped[ParkingRecord] = relationship(back_populates="blocking_incidents")
    reported_by: Mapped[User] = relationship(foreign_keys=[reported_by_user_id])
    notifications: Mapped[list[Notification]] = relationship(back_populates="blocking_incident")


class Notification(db.Model):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    blocking_incident_id: Mapped[int] = mapped_column(ForeignKey("blocking_incidents.id"), nullable=False)
    recipient_resident_id: Mapped[int | None] = mapped_column(ForeignKey("residents.id"))
    recipient_visitor_id: Mapped[int | None] = mapped_column(ForeignKey("visitors.id"))
    channel: Mapped[str] = mapped_column(String(20), nullable=False)
    message: Mapped[str] = mapped_column(String(1_000), nullable=False)
    sent_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)

    blocking_incident: Mapped[BlockingIncident] = relationship(back_populates="notifications")
    recipient_resident: Mapped[Resident | None] = relationship(back_populates="notifications")
    recipient_visitor: Mapped[Visitor | None] = relationship(back_populates="notifications")


class MovementHistory(db.Model):
    __tablename__ = "movement_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), nullable=False)
    checkpoint_id: Mapped[int | None] = mapped_column(ForeignKey("checkpoints.id"))
    parking_record_id: Mapped[int | None] = mapped_column(ForeignKey("parking_records.id"))
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    performed_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    vehicle: Mapped[Vehicle] = relationship(back_populates="movement_history")
    checkpoint: Mapped[Checkpoint | None] = relationship(back_populates="movement_history")
    parking_record: Mapped[ParkingRecord | None] = relationship(back_populates="movement_history")
    performed_by: Mapped[User] = relationship(foreign_keys=[performed_by_user_id])
