from fastapi import HTTPException, Depends, status, FastAPI
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import Session, sessionmaker, declarative_base
from pydantic import BaseModel

app = FastAPI()

DB_URL = "mysql+pymysql://root:CongTruong2007@localhost:3306/student_db"

engine = create_engine(DB_URL)

LocalSession = sessionmaker(
    autoflush = False,
    bind = engine,
    expire_on_commit = False
)

def get_db():
    db = LocalSession()
    try:
        yield db
    finally:
        db.close()

Base = declarative_base()

class ShipmentModel(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True)
    tracking_code = Column(String(50), unique=True, nullable=False)
    receiver_name = Column(String(100), nullable=False)
    delivery_address = Column(String(255), nullable=False)

class ShipmentUpdate(BaseModel):
    receiver_name: str
    delivery_address: str

def update_shipment_service(db: Session, shipment_id: int, shipment_update: ShipmentUpdate):
    shipment = db.query(ShipmentModel).filter(ShipmentModel.id == shipment_id).first()
    if not shipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Không tìm thấy đơn giao hàng"
        )
    
    for key, value in shipment_update.model_dump().item():
        setattr(shipment, key, value)

    db.commit()
    db.refresh(shipment)
    return shipment

@app.put("/shipments/{shipment_id}")
def update_shipment(shipment_id: int, shipment_update: ShipmentUpdate, db: Session = Depends(get_db)):
    
    updated_shipment = update_shipment_service(db, shipment_id, shipment_update)
    
    return {
        "message": "Cập nhật đơn giao hàng thành công",
        "data": updated_shipment
    }