# Czech Real-Estate Due-Diligence Platform

A full-stack MVP for property due-diligence reports in the Czech Republic (ČR), built with FastAPI, PostgreSQL/PostGIS, and Next.js.

## Overview

This platform allows you to:
- Import real cadastral and planning data (GeoJSON, GeoPackage, Shapefile, WFS)
- Search properties by address or parcel number
- Generate structured due-diligence reports (JSON + PDF)
- Assess buildability based on zoning and territorial limits

All geometries are stored in **EPSG:5514 (S-JTSK)** with spatial GIST indexes.

## Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development)
- Node.js 20+ (for frontend development)

## Quick Start (Docker Compose)

```bash
# Clone repo and start all services
docker compose up --build

# The API will be available at:  http://localhost:8000
# The frontend will be at:       http://localhost:3000
# API docs (Swagger):             http://localhost:8000/docs
```

## Database Setup & Migrations

```bash
# Run migrations manually (inside API container)
docker compose exec api alembic upgrade head

# Or locally (requires DATABASE_URL in .env)
cp .env.example .env
alembic upgrade head
```

## Registering a Real GIS Data Source

```bash
# Register a local GeoJSON file
curl -X POST http://localhost:8000/api/v1/sources/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Prague Parcels 2024",
    "source_type": "GEOJSON",
    "local_path": "/data/sources/parcely_praha.geojson",
    "srid_source": 4326
  }'
```

## Importing Data

```bash
# Trigger import of a registered source (replace SOURCE_ID)
curl -X POST http://localhost:8000/api/v1/sources/SOURCE_ID/import
```

**Supported formats:**
- `GEOJSON` — GeoJSON FeatureCollection files
- `GEOPACKAGE` — OGC GeoPackage (.gpkg) files
- `SHAPEFILE` — ESRI Shapefile (.shp) files
- `WFS` — OGC Web Feature Service endpoints

## Creating a Report

```bash
# By parcel number
curl -X POST http://localhost:8000/api/v1/reports/ \
  -H "Content-Type: application/json" \
  -d '{"input_parcel_number": "1234/5", "input_cadastral_area": "Praha 1"}'

# By address
curl -X POST http://localhost:8000/api/v1/reports/ \
  -H "Content-Type: application/json" \
  -d '{"input_address": "Václavské náměstí 1, Praha 1"}'

# Get report status
curl http://localhost:8000/api/v1/reports/REPORT_ID

# Download JSON report
curl http://localhost:8000/api/v1/reports/REPORT_ID/json

# Download PDF report
curl -o report.pdf http://localhost:8000/api/v1/reports/REPORT_ID/pdf
```

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/sources/register` | Register a GIS data source |
| POST | `/api/v1/sources/{id}/import` | Trigger source import |
| GET | `/api/v1/municipalities` | List municipalities |
| GET | `/api/v1/search/address?q=` | Search address points |
| GET | `/api/v1/search/parcel?q=` | Search parcels |
| GET | `/api/v1/parcels/{id}` | Get parcel details |
| GET | `/api/v1/parcels/{id}/zoning` | Get zoning for parcel |
| GET | `/api/v1/parcels/{id}/limits` | Get planning limits |
| POST | `/api/v1/reports/` | Create report |
| GET | `/api/v1/reports/{id}` | Get report status |
| GET | `/api/v1/reports/{id}/json` | Download report JSON |
| GET | `/api/v1/reports/{id}/pdf` | Download report PDF |

Full interactive docs: http://localhost:8000/docs

## Architecture

```
app/
├── api/v1/endpoints/     FastAPI route handlers
├── connectors/           External service connectors (RÚIAN, ČÚZK)
├── core/                 Config, logging
├── db/                   SQLAlchemy base & session
├── gis/                  Reprojection (pyproj) & spatial queries (PostGIS)
├── importers/            GeoJSON / GeoPackage / Shapefile / WFS importers
├── models/               SQLAlchemy ORM models (GeoAlchemy2)
├── report/               Report engine, PDF generator
├── schemas/              Pydantic schemas
├── scoring/              Buildability & risk scoring
├── services/             Business logic services
└── tests/                Pytest test suite
frontend/                 Next.js 14 app (TypeScript + Tailwind CSS)
alembic/                  Database migrations
```

## Data Sources

### RÚIAN (Registr územní identifikace, adres a nemovitostí)

> **TODO**: RÚIAN connector is not yet implemented.
>
> Set `RUIAN_SERVICE_URL` in `.env` when access is available.
> See: https://www.cuzk.cz/Uvod/Produkty-a-sluzby/RUIAN/RUIAN.aspx

Alternatively, download RÚIAN data exports (VFR format) from:
https://vdp.cuzk.cz/vdp/ruian/vymennyformat/

### ČÚZK WFS (Český úřad zeměměřický a katastrální)

> **TODO**: ČÚZK WFS connector is not yet implemented.
>
> Set `CUZK_WFS_URL` in `.env` when access is available.
> See: https://www.cuzk.cz/Uvod/Produkty-a-sluzby/INSPIRE/Stahovaci-sluzby.aspx

The ČÚZK provides WFS services for cadastral parcels, buildings, and boundaries.

### Prague Open Data

Open GIS data for Prague is available at:
- https://opendata.iprpraha.cz/ (IPR Praha – metropolitan plan, land use)
- https://www.geoportalpraha.cz/ (Geoportal Praha)

## Running Tests

```bash
pip install -r requirements.txt
python -m pytest app/tests/ -v
```

Tests that require a PostgreSQL connection are automatically skipped when no DB is available.

## Environment Variables

See `.env.example` for all configuration options.
