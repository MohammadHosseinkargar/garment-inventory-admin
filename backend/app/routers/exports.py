from fastapi import APIRouter
from sqlmodel import Session, select
from ..db.database import engine
from ..models.sale import Sale
from io import StringIO, BytesIO
from fastapi.responses import StreamingResponse
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

router = APIRouter(prefix="/exports", tags=["exports"])

@router.get("/sales.csv")
def export_sales_csv():
    with Session(engine) as session:
        rows = session.exec(select(Sale)).all()
        df = pd.DataFrame([r.model_dump() for r in rows])
        out = StringIO(); df.to_csv(out, index=False); out.seek(0)
        return StreamingResponse(out, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=sales.csv"})

@router.get("/sales.pdf")
def export_sales_pdf():
    with Session(engine) as session:
        rows = session.exec(select(Sale)).all()
        buf = BytesIO()
        c = canvas.Canvas(buf, pagesize=A4)
        width, height = A4
        y = height - 50
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y, "Sales Report")
        y -= 30
        c.setFont("Helvetica", 10)
        for s in rows:
            line = f"ID {s.id} | Product {s.product_id} | Qty {s.quantity} | Total ${s.total_price:.2f} | {s.created_at.isoformat()}"
            c.drawString(50, y, line); y -= 14
            if y < 50:
                c.showPage(); y = height - 50; c.setFont("Helvetica", 10)
        c.showPage(); c.save()
        buf.seek(0)
        return StreamingResponse(buf, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=sales.pdf"})
