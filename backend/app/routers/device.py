from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from app.database.session import get_session
from app.core.dependencies import get_current_user, require_admin
from app.models.user import User
from app.models.device import Device
from app.schemas.device import DeviceCreate, DeviceRead, DeviceUpdate
from app.services.device_service import (
    create_device,
    get_all_devices,
    get_device_by_id,
    update_device,
    delete_device,
    get_device_availability
)

router = APIRouter()

def prepare_device_response(session: Session, device: Device):
    return {
        "id": device.id,
        "name": device.name,
        "description": device.description,
        "inventory_number": device.inventory_number,
        "icon": device.icon,
        "status": device.status,
        "availability": get_device_availability(session, device)
    }

@router.get("/", response_model=list[DeviceRead])
def read_devices(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    devices = get_all_devices(session)
    return [
        prepare_device_response(session, device)
        for device in devices
    ]

@router.get("/{device_id}", response_model=DeviceRead)
def read_device(
    device_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    device = get_device_by_id(session, device_id)

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Gerät wurde nicht gefunden."
        )
    return prepare_device_response(session, device)

@router.post(
    "/",
    response_model=DeviceRead,
    status_code=status.HTTP_201_CREATED
)
def add_device(
    device_data: DeviceCreate,
    session: Session = Depends(get_session),
    admin: User = Depends(require_admin)
):
    try:
        device = create_device(session, device_data)
        return prepare_device_response(session, device)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

@router.put("/{device_id}", response_model=DeviceRead)
def edit_device(
    device_id: int,
    device_data: DeviceUpdate,
    session: Session = Depends(get_session),
    admin: User = Depends(require_admin)
):
    try:
        device = update_device(session, device_id, device_data)

        if not device:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Gerät wurde nicht gefunden."
            )

        return prepare_device_response(session, device)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

@router.delete("/{device_id}")
def remove_device(
    device_id: int,
    session: Session = Depends(get_session),
    admin: User = Depends(require_admin)
):
    try:
        deleted = delete_device(session, device_id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Gerät wurde nicht gefunden."
            )
        return {"message": "Gerät wurde erfolgreich gelöscht."}

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )