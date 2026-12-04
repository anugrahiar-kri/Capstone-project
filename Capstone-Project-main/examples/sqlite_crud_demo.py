from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db import models
from app.db.database import Base
from app.db.models import DeviceRow


def main() -> None:
    with TemporaryDirectory() as directory:
        path = (Path(directory) / "crud.db").as_posix()
        engine = create_engine(f"sqlite:///{path}")
        try:
            Base.metadata.create_all(engine)
            with Session(engine) as session:
                row = DeviceRow(
                    device_id="DEMO-1", name="Demo", device_type="router",
                    ip_address="192.168.1.1", status="online",
                )
                session.add(row)
                session.commit()
                print("Create: added DEMO-1")
                row = session.get_one(DeviceRow, "DEMO-1")
                print(f"Read: {row.device_id} is {row.status}")
                row.status = "offline"
                session.commit()
                print(f"Update: {row.device_id} is {row.status}")
                session.delete(row)
                session.commit()
                assert session.get(DeviceRow, "DEMO-1") is None
                print("Delete: removed DEMO-1 from the temporary database")
        finally:
            engine.dispose()


if __name__ == "__main__":
    main()
