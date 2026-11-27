from sqlmodel import Session, select
from datetime import date
from app.models.loan import Loan
from app.models.device import Device
from app.schemas.device import DeviceCreate, DeviceUpdate

def create_device(session: Session, device_data: DeviceCreate) -> Device:
    existing_device = session.exec(
        select(Device).where(
            Device.inventory_number == device_data.inventory_number
        )
    ).first()

    if existing_device:
        raise ValueError("Diese Inventarnummer existiert bereits.")

    device = Device(
        name=device_data.name,
        description=device_data.description,
        inventory_number=device_data.inventory_number,
        icon=device_data.icon,
        status="available"
    )

    session.add(device)
    session.commit()
    session.refresh(device)

    return device

def get_all_devices(session: Session) -> list[Device]:
    return session.exec(select(Device)).all()

def get_device_by_id(session: Session, device_id: int) -> Device | None:
    return session.get(Device, device_id)

def update_device(
    session: Session,
    device_id: int,
    device_data: DeviceUpdate
) -> Device | None:
    device = session.get(Device, device_id)
    if not device:
        return None

    update_data = device_data.model_dump(exclude_unset=True)
    if "inventory_number" in update_data:
        existing_device = session.exec(
            select(Device).where(
                Device.inventory_number == update_data["inventory_number"],
                Device.id != device_id
            )
        ).first()

        if existing_device:
            raise ValueError("Diese Inventarnummer existiert bereits.")

    for key, value in update_data.items():
        setattr(device, key, value)

    session.add(device)
    session.commit()
    session.refresh(device)
    return device

def delete_device(session: Session, device_id: int) -> bool:
    device = session.get(Device, device_id)
    if not device:
        return False

    if device.loans:
        raise ValueError(
            "Das Gerät kann nicht gelöscht werden, da Ausleihen dazu existieren."
        )

    session.delete(device)
    session.commit()
    return True

def get_device_availability(session: Session, device: Device) -> str:
    if device.status == "unavailable":
        return "unavailable"

    today = date.today()
    active_loan = session.exec(
        select(Loan).where(
            Loan.device_id == device.id,
            Loan.status == "approved",
            Loan.start_date <= today,
            Loan.end_date >= today
        )
    ).first()

    if active_loan:
        return "loaned"

    return "available"