"""initial schema

Revision ID: 0001
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import geoalchemy2

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    op.create_table(
        "municipalities",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("code", sa.String(20), nullable=True),
        sa.Column("geom", geoalchemy2.Geometry("POLYGON", srid=5514), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("idx_municipalities_geom", "municipalities", ["geom"], postgresql_using="gist")

    op.create_table(
        "cadastral_areas",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("municipality_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("municipalities.id"), nullable=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("code", sa.String(20), nullable=True),
        sa.Column("geom", geoalchemy2.Geometry("POLYGON", srid=5514), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("idx_cadastral_areas_geom", "cadastral_areas", ["geom"], postgresql_using="gist")

    op.create_table(
        "address_points",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("cadastral_area_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("cadastral_areas.id"), nullable=True),
        sa.Column("street", sa.String(255), nullable=True),
        sa.Column("house_number", sa.String(20), nullable=True),
        sa.Column("orientation_number", sa.String(20), nullable=True),
        sa.Column("city", sa.String(255), nullable=True),
        sa.Column("postal_code", sa.String(10), nullable=True),
        sa.Column("ruian_id", sa.BigInteger, nullable=True),
        sa.Column("geom", geoalchemy2.Geometry("POINT", srid=5514), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("idx_address_points_geom", "address_points", ["geom"], postgresql_using="gist")

    op.create_table(
        "parcels",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("cadastral_area_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("cadastral_areas.id"), nullable=True),
        sa.Column("parcel_number", sa.String(50), nullable=False),
        sa.Column("parcel_type", sa.String(50), nullable=True),
        sa.Column("land_use", sa.String(255), nullable=True),
        sa.Column("land_use_code", sa.String(20), nullable=True),
        sa.Column("area_m2", sa.Numeric(12, 2), nullable=True),
        sa.Column("geom", geoalchemy2.Geometry("GEOMETRY", srid=5514), nullable=True),
        sa.Column("ruian_id", sa.BigInteger, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("idx_parcels_geom", "parcels", ["geom"], postgresql_using="gist")

    op.create_table(
        "buildings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("parcel_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("parcels.id"), nullable=True),
        sa.Column("cadastral_area_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("cadastral_areas.id"), nullable=True),
        sa.Column("building_number", sa.String(50), nullable=True),
        sa.Column("building_type", sa.String(100), nullable=True),
        sa.Column("floors_above_ground", sa.Integer, nullable=True),
        sa.Column("floors_below_ground", sa.Integer, nullable=True),
        sa.Column("area_m2", sa.Numeric(12, 2), nullable=True),
        sa.Column("geom", geoalchemy2.Geometry("POLYGON", srid=5514), nullable=True),
        sa.Column("ruian_id", sa.BigInteger, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("idx_buildings_geom", "buildings", ["geom"], postgresql_using="gist")

    op.create_table(
        "units",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("building_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("buildings.id"), nullable=True),
        sa.Column("unit_number", sa.String(50), nullable=True),
        sa.Column("unit_type", sa.String(100), nullable=True),
        sa.Column("floor", sa.Integer, nullable=True),
        sa.Column("area_m2", sa.Numeric(12, 2), nullable=True),
        sa.Column("ruian_id", sa.BigInteger, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.execute("CREATE TYPE source_type_enum AS ENUM ('GEOJSON','GEOPACKAGE','SHAPEFILE','WFS','RUIAN','CUZK')")
    op.execute("CREATE TYPE source_status_enum AS ENUM ('REGISTERED','DOWNLOADING','DOWNLOADED','IMPORTING','IMPORTED','ERROR')")
    op.create_table(
        "source_documents",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("source_type", sa.Enum("GEOJSON","GEOPACKAGE","SHAPEFILE","WFS","RUIAN","CUZK", name="source_type_enum"), nullable=False),
        sa.Column("url", sa.Text, nullable=True),
        sa.Column("local_path", sa.Text, nullable=True),
        sa.Column("file_hash", sa.String(64), nullable=True),
        sa.Column("status", sa.Enum("REGISTERED","DOWNLOADING","DOWNLOADED","IMPORTING","IMPORTED","ERROR", name="source_status_enum"), nullable=False, server_default="REGISTERED"),
        sa.Column("error_message", sa.Text, nullable=True),
        sa.Column("layer_name", sa.String(255), nullable=True),
        sa.Column("srid_source", sa.Integer, nullable=True),
        sa.Column("metadata", postgresql.JSONB, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "planning_layers",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("layer_type", sa.String(100), nullable=True),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("source_document_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("source_documents.id"), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "zoning_areas",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("planning_layer_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("planning_layers.id"), nullable=True),
        sa.Column("zone_code", sa.String(50), nullable=True),
        sa.Column("zone_name", sa.String(255), nullable=True),
        sa.Column("zone_category", sa.String(100), nullable=True),
        sa.Column("allowed_uses", postgresql.JSONB, nullable=True),
        sa.Column("prohibited_uses", postgresql.JSONB, nullable=True),
        sa.Column("geom", geoalchemy2.Geometry("GEOMETRY", srid=5514), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("idx_zoning_areas_geom", "zoning_areas", ["geom"], postgresql_using="gist")

    op.execute("CREATE TYPE limit_severity_enum AS ENUM ('INFO','WARNING','CRITICAL')")
    op.create_table(
        "planning_limits",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("planning_layer_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("planning_layers.id"), nullable=True),
        sa.Column("limit_type", sa.String(100), nullable=True),
        sa.Column("limit_name", sa.String(255), nullable=True),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("severity", sa.Enum("INFO","WARNING","CRITICAL", name="limit_severity_enum"), nullable=False, server_default="INFO"),
        sa.Column("geom", geoalchemy2.Geometry("GEOMETRY", srid=5514), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index("idx_planning_limits_geom", "planning_limits", ["geom"], postgresql_using="gist")

    op.create_table(
        "zoning_regulations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("zoning_area_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("zoning_areas.id"), nullable=True),
        sa.Column("regulation_key", sa.String(100), nullable=True),
        sa.Column("raw_text", sa.Text, nullable=True),
        sa.Column("structured_rules", postgresql.JSONB, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.execute("CREATE TYPE report_status_enum AS ENUM ('PENDING','PROCESSING','COMPLETED','ERROR')")
    op.create_table(
        "reports",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("input_address", sa.Text, nullable=True),
        sa.Column("input_parcel_number", sa.String(100), nullable=True),
        sa.Column("input_cadastral_area", sa.String(255), nullable=True),
        sa.Column("parcel_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("parcels.id"), nullable=True),
        sa.Column("status", sa.Enum("PENDING","PROCESSING","COMPLETED","ERROR", name="report_status_enum"), nullable=False, server_default="PENDING"),
        sa.Column("report_json", postgresql.JSONB, nullable=True),
        sa.Column("error_message", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("reports")
    op.execute("DROP TYPE IF EXISTS report_status_enum")
    op.drop_table("zoning_regulations")
    op.drop_table("planning_limits")
    op.execute("DROP TYPE IF EXISTS limit_severity_enum")
    op.drop_table("zoning_areas")
    op.drop_table("planning_layers")
    op.drop_table("source_documents")
    op.execute("DROP TYPE IF EXISTS source_status_enum")
    op.execute("DROP TYPE IF EXISTS source_type_enum")
    op.drop_table("units")
    op.drop_table("buildings")
    op.drop_table("parcels")
    op.drop_table("address_points")
    op.drop_table("cadastral_areas")
    op.drop_table("municipalities")
