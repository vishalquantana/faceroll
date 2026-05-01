"""Export routes: CSV and PDF report generation."""
from __future__ import annotations

import csv
import io
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.config import settings
from app.database import get_db
from app.main import get_current_user

router = APIRouter(tags=["export"])


def _get_db():
    conn = get_db(settings.DATABASE_PATH)
    try:
        yield conn
    finally:
        conn.close()


@router.post("/api/events/{event_id}/export/csv")
def export_csv(
    event_id: int,
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    """Generate a CSV of all persons at this event."""
    event = db.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    persons = db.execute(
        """SELECT p.*, pe.photo_count, pe.first_seen_at, pe.last_seen_at
           FROM persons p
           JOIN person_events pe ON pe.person_id=p.id
           WHERE pe.event_id=?
           ORDER BY p.name""",
        (event_id,),
    ).fetchall()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "id", "name", "category", "organization", "email", "phone",
        "notes", "photo_count", "first_seen_at", "last_seen_at",
    ])
    for p in persons:
        writer.writerow([
            p["id"], p["name"], p["category"], p["organization"] or "",
            p["email"] or "", p["phone"] or "", p["notes"] or "",
            p["photo_count"], p["first_seen_at"] or "", p["last_seen_at"] or "",
        ])

    output.seek(0)
    filename = f"event_{event_id}_people.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


def _build_pdf_html(event, persons, category_counts: dict) -> str:
    total = len(persons)
    rows_html = ""
    for p in persons:
        rows_html += f"""
        <tr>
            <td>{p['name']}</td>
            <td><span class="badge badge-{p['category']}">{p['category']}</span></td>
            <td>{p['organization'] or ''}</td>
            <td>{p['email'] or ''}</td>
            <td>{p['photo_count']}</td>
        </tr>"""

    categories_html = ""
    for cat, count in sorted(category_counts.items()):
        categories_html += f"<div class='stat'><span class='label'>{cat}</span><span class='value'>{count}</span></div>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<style>
  body {{ font-family: 'Helvetica Neue', Arial, sans-serif; margin: 0; padding: 40px; color: #222; }}
  h1 {{ color: #1a1a2e; font-size: 28px; margin-bottom: 4px; }}
  .subtitle {{ color: #555; font-size: 14px; margin-bottom: 32px; }}
  .event-meta {{ display: flex; gap: 24px; margin-bottom: 24px; }}
  .meta-item {{ background: #f0f4ff; border-radius: 8px; padding: 12px 20px; }}
  .meta-item .label {{ font-size: 11px; color: #666; text-transform: uppercase; letter-spacing: 0.5px; }}
  .meta-item .val {{ font-size: 20px; font-weight: 700; color: #1a1a2e; }}
  .section-title {{ font-size: 16px; font-weight: 700; color: #333; margin: 28px 0 12px; border-bottom: 2px solid #e0e7ff; padding-bottom: 6px; }}
  .stats {{ display: flex; gap: 16px; flex-wrap: wrap; margin-bottom: 24px; }}
  .stat {{ background: #fafafa; border: 1px solid #e5e7eb; border-radius: 6px; padding: 8px 16px; display: flex; align-items: center; gap: 12px; }}
  .stat .label {{ font-size: 12px; color: #777; }}
  .stat .value {{ font-size: 16px; font-weight: 600; color: #374151; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th {{ background: #1a1a2e; color: #fff; padding: 10px 12px; text-align: left; font-weight: 600; }}
  td {{ padding: 9px 12px; border-bottom: 1px solid #f0f0f0; }}
  tr:hover td {{ background: #f9fafb; }}
  .badge {{ display: inline-block; padding: 2px 10px; border-radius: 12px; font-size: 11px; font-weight: 600; text-transform: uppercase; }}
  .badge-attendee {{ background: #dbeafe; color: #1d4ed8; }}
  .badge-staff {{ background: #d1fae5; color: #065f46; }}
  .badge-speaker {{ background: #ede9fe; color: #5b21b6; }}
  .badge-vip {{ background: #fef3c7; color: #92400e; }}
  .badge-ignore {{ background: #f3f4f6; color: #6b7280; }}
  .footer {{ margin-top: 40px; font-size: 11px; color: #aaa; text-align: center; }}
</style>
</head>
<body>
  <h1>{event['name']}</h1>
  <div class="subtitle">Event Report &mdash; Generated {import_datetime()}</div>

  <div class="event-meta">
    <div class="meta-item">
      <div class="label">Date</div>
      <div class="val">{event['date'] or 'N/A'}</div>
    </div>
    <div class="meta-item">
      <div class="label">Location</div>
      <div class="val">{event['location'] or 'N/A'}</div>
    </div>
    <div class="meta-item">
      <div class="label">Total People</div>
      <div class="val">{total}</div>
    </div>
  </div>

  <div class="section-title">Category Breakdown</div>
  <div class="stats">{categories_html}</div>

  <div class="section-title">Attendees</div>
  <table>
    <thead>
      <tr>
        <th>Name</th>
        <th>Category</th>
        <th>Organization</th>
        <th>Email</th>
        <th>Photos</th>
      </tr>
    </thead>
    <tbody>{rows_html}</tbody>
  </table>

  <div class="footer">FaceRoll &bull; {event['name']} &bull; Confidential</div>
</body>
</html>"""


def import_datetime():
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M")


@router.post("/api/events/{event_id}/export/pdf")
def export_pdf(
    event_id: int,
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    """Generate a styled PDF report for the event."""
    event = db.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    persons = db.execute(
        """SELECT p.*, pe.photo_count
           FROM persons p
           JOIN person_events pe ON pe.person_id=p.id
           WHERE pe.event_id=?
           ORDER BY p.name""",
        (event_id,),
    ).fetchall()

    # Count by category
    category_counts: dict = {}
    for p in persons:
        cat = p["category"]
        category_counts[cat] = category_counts.get(cat, 0) + 1

    html_content = _build_pdf_html(event, persons, category_counts)

    try:
        import weasyprint
        pdf_bytes = weasyprint.HTML(string=html_content).write_pdf()
        return StreamingResponse(
            iter([pdf_bytes]),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=event_{event_id}_report.pdf"},
        )
    except ImportError:
        # WeasyPrint not available — return HTML instead
        return StreamingResponse(
            iter([html_content.encode()]),
            media_type="text/html",
            headers={"Content-Disposition": f"attachment; filename=event_{event_id}_report.html"},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {e}")
