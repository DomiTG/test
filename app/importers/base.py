from __future__ import annotations

import hashlib
import os
from abc import ABC, abstractmethod
from typing import Any
from sqlalchemy.orm import Session
from app.core.logging import get_logger

logger = get_logger(__name__)


class BaseImporter(ABC):
    """Abstract base class for all GIS data importers."""

    def __init__(self, db: Session | None) -> None:
        self.db = db

    def compute_file_hash(self, path: str) -> str:
        """Compute SHA256 hash of a file."""
        sha256 = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    def validate_file_exists(self, path: str) -> None:
        """Raise ImportError if file does not exist."""
        if not os.path.exists(path):
            raise ImportError(f"File not found: {path}")
        if not os.path.isfile(path):
            raise ImportError(f"Path is not a file: {path}")

    @abstractmethod
    def import_file(self, path: str, source_id: Any | None) -> int:
        """
        Import a file into the database.

        Args:
            path: Absolute path to the file.
            source_id: Optional SourceDocument UUID to associate records with.

        Returns:
            Number of features imported.

        Raises:
            ImportError: If file does not exist, is invalid, or import fails.
        """
        ...
