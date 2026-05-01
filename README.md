# FaceRoll

```
    ______                ____        ____
   / ____/___ ________  / __ \____  / / /
  / /_  / __ `/ ___/ _ \/ /_/ / __ \/ / /
 / __/ / /_/ / /__/  __/ _, _/ /_/ / / /
/_/    \__,_/\___/\___/_/ |_|\____/_/_/
```

**Event Face Recognition & Attendance Tracker**

Upload event photos. Detect faces. Tag attendees. Generate reports.

## Features

- Automatic face detection and clustering using InsightFace
- Semi-supervised review for uncertain matches
- Collaborative face tagging with rich metadata
- Cross-event identity tracking
- Face quality scoring with auto-selected profile photos
- PDF reports and CSV exports
- Role-based access (admin / editor / viewer) with audit trail
- Runs on a $20/month VPS

## Quick Start

```bash
# Clone
git clone https://github.com/YOUR_USERNAME/faceroll.git
cd faceroll

# Setup
make setup

# Create admin user
make create-admin

# Run (in separate terminals)
make backend
make frontend
```

Open http://localhost:5173

## Tech Stack

- **Backend:** Python + FastAPI
- **Frontend:** SvelteKit
- **Face Recognition:** InsightFace (ArcFace)
- **Database:** SQLite
- **Storage:** S3 + local thumbnails

## License

MIT
