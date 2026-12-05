"""
VisionForge AI Dataset Versioning & Export Module
Implements dataset versioning, reproducibility guarantees, and ZIP export.
"""

import json
import zipfile
import hashlib
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from pathlib import Path
import os
from backend.app.core.config import ARTIFACTS_DIR, REPORTS_DIR, BASE_DIR


class DatasetVersion:
    """Represents a versioned dataset snapshot."""

    def __init__(
        self,
        dataset_id: str,
        version: str,
        seed: int,
        image_family: str,
        num_scenes: int,
        difficulty: str,
        created_at: Optional[str] = None
    ):
        self.dataset_id = dataset_id
        self.version = version
        self.seed = seed
        self.image_family = image_family
        self.num_scenes = num_scenes
        self.difficulty = difficulty
        self.created_at = created_at or datetime.now(timezone.utc).isoformat()
        self.checksum = None
        self.file_count = 0
        self.total_size_bytes = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "dataset_id": self.dataset_id,
            "version": self.version,
            "seed": self.seed,
            "image_family": self.image_family,
            "num_scenes": self.num_scenes,
            "difficulty": self.difficulty,
            "created_at": self.created_at,
            "checksum": self.checksum,
            "file_count": self.file_count,
            "total_size_bytes": self.total_size_bytes
        }


class DatasetVersionManager:
    """Manages dataset versioning and reproducibility."""

    # Version catalog storage
    VERSIONS_CATALOG_FILE = "dataset_versions.json"

    def __init__(self, storage_dir: Path = ARTIFACTS_DIR):
        self.storage_dir = storage_dir
        self.versions_file = storage_dir / self.VERSIONS_CATALOG_FILE
        self.versions_catalog = self._load_versions_catalog()

    def _load_versions_catalog(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load versions catalog from disk."""
        if self.versions_file.exists():
            with open(self.versions_file, "r") as f:
                return json.load(f)
        return {}

    def _save_versions_catalog(self):
        """Save versions catalog to disk."""
        with open(self.versions_file, "w") as f:
            json.dump(self.versions_catalog, f, indent=2)

    def create_version(
        self,
        dataset_id: str,
        seed: int,
        image_family: str,
        num_scenes: int,
        difficulty: str,
        scene_ids: List[str]
    ) -> DatasetVersion:
        """
        Create a new dataset version.

        Args:
            dataset_id: Dataset identifier
            seed: Random seed for reproducibility
            image_family: Image family (retail, mechanical, pcb, aerospace)
            num_scenes: Number of scenes
            difficulty: Difficulty level (easy, medium, hard)
            scene_ids: List of scene IDs in this version

        Returns:
            DatasetVersion object
        """
        # Generate version string: v{major}.{minor}.{patch}
        if dataset_id not in self.versions_catalog:
            self.versions_catalog[dataset_id] = []

        version_count = len(self.versions_catalog[dataset_id])
        version = f"v1.{version_count}.0"

        dv = DatasetVersion(
            dataset_id=dataset_id,
            version=version,
            seed=seed,
            image_family=image_family,
            num_scenes=num_scenes,
            difficulty=difficulty
        )

        # Calculate checksum of scene metadata
        scenes_str = json.dumps({"scene_ids": scene_ids, "seed": seed}, sort_keys=True)
        dv.checksum = hashlib.sha256(scenes_str.encode()).hexdigest()[:16]
        dv.file_count = num_scenes

        # Store version metadata
        self.versions_catalog[dataset_id].append(dv.to_dict())
        self._save_versions_catalog()

        return dv

    def get_version(self, dataset_id: str, version: Optional[str] = None) -> Optional[DatasetVersion]:
        """
        Retrieve a specific dataset version.

        Args:
            dataset_id: Dataset identifier
            version: Version string (e.g., "v1.0.0"). If None, returns latest.

        Returns:
            DatasetVersion or None if not found
        """
        if dataset_id not in self.versions_catalog:
            return None

        versions = self.versions_catalog[dataset_id]
        if not versions:
            return None

        # Get latest if version not specified
        if version is None:
            version_dict = versions[-1]
        else:
            version_dict = next(
                (v for v in versions if v["version"] == version),
                None
            )

        if not version_dict:
            return None

        dv = DatasetVersion(
            dataset_id=version_dict["dataset_id"],
            version=version_dict["version"],
            seed=version_dict["seed"],
            image_family=version_dict["image_family"],
            num_scenes=version_dict["num_scenes"],
            difficulty=version_dict["difficulty"],
            created_at=version_dict["created_at"]
        )
        dv.checksum = version_dict.get("checksum")
        dv.file_count = version_dict.get("file_count", 0)
        dv.total_size_bytes = version_dict.get("total_size_bytes", 0)

        return dv

    def list_versions(self, dataset_id: str) -> List[DatasetVersion]:
        """List all versions of a dataset."""
        if dataset_id not in self.versions_catalog:
            return []

        versions = []
        for version_dict in self.versions_catalog[dataset_id]:
            dv = DatasetVersion(
                dataset_id=version_dict["dataset_id"],
                version=version_dict["version"],
                seed=version_dict["seed"],
                image_family=version_dict["image_family"],
                num_scenes=version_dict["num_scenes"],
                difficulty=version_dict["difficulty"],
                created_at=version_dict["created_at"]
            )
            dv.checksum = version_dict.get("checksum")
            dv.file_count = version_dict.get("file_count", 0)
            dv.total_size_bytes = version_dict.get("total_size_bytes", 0)
            versions.append(dv)

        return versions

    def compare_versions(
        self,
        dataset_id: str,
        version1: str,
        version2: str
    ) -> Dict[str, Any]:
        """
        Compare two dataset versions.

        Returns diff report with additions, deletions, modifications.
        """
        v1 = self.get_version(dataset_id, version1)
        v2 = self.get_version(dataset_id, version2)

        if not v1 or not v2:
            return {"error": "Version not found"}

        return {
            "version1": v1.to_dict(),
            "version2": v2.to_dict(),
            "differences": {
                "seed_changed": v1.seed != v2.seed,
                "num_scenes_changed": v1.num_scenes != v2.num_scenes,
                "difficulty_changed": v1.difficulty != v2.difficulty,
                "checksum1": v1.checksum,
                "checksum2": v2.checksum,
                "checksums_match": v1.checksum == v2.checksum
            }
        }


class DatasetExporter:
    """Exports datasets to ZIP format with metadata and verification."""

    def __init__(self, storage_dir: Path = ARTIFACTS_DIR):
        self.storage_dir = storage_dir
        self.version_manager = DatasetVersionManager(storage_dir)

    def export_dataset_to_zip(
        self,
        dataset_id: str,
        scene_ids: List[str],
        version: Optional[str] = None,
        include_metadata: bool = True,
        include_reports: bool = False
    ) -> str:
        """
        Export dataset scenes to ZIP file.

        Args:
            dataset_id: Dataset identifier
            scene_ids: List of scene IDs to export
            version: Dataset version (optional)
            include_metadata: Include scene metadata JSON
            include_reports: Include evaluation reports if any

        Returns:
            Path to created ZIP file
        """
        # Create export directory structure
        export_id = str(uuid.uuid4())[:8]
        zip_filename = f"{dataset_id}_v{version or 'latest'}_{export_id}.zip"
        zip_path = self.storage_dir / zip_filename

        # Create metadata
        metadata = {
            "dataset_id": dataset_id,
            "version": version or "latest",
            "export_date": datetime.now(timezone.utc).isoformat(),
            "export_id": export_id,
            "scene_count": len(scene_ids),
            "scenes": scene_ids,
            "checksum_algorithm": "sha256"
        }

        # Create ZIP file
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            # Add dataset metadata
            metadata_json = json.dumps(metadata, indent=2)
            zf.writestr("metadata.json", metadata_json)

            # Add version info if available
            dv = self.version_manager.get_version(dataset_id, version)
            if dv:
                version_info = dv.to_dict()
                version_json = json.dumps(version_info, indent=2)
                zf.writestr("version_info.json", version_json)

            # Add scene files
            file_checksums = {}
            for scene_id in scene_ids:
                # Look for PNG files matching this scene
                scene_pattern = f"{scene_id}.png"
                for file_path in self.storage_dir.glob("*.png"):
                    if scene_id in file_path.name:
                        # Add file to ZIP
                        arcname = f"scenes/{file_path.name}"
                        zf.write(file_path, arcname)

                        # Calculate checksum
                        with open(file_path, "rb") as f:
                            file_hash = hashlib.sha256(f.read()).hexdigest()
                            file_checksums[file_path.name] = file_hash

            # Add checksum manifest
            if file_checksums:
                checksums = {
                    "algorithm": "sha256",
                    "files": file_checksums,
                    "checksum_date": datetime.now(timezone.utc).isoformat()
                }
                checksums_json = json.dumps(checksums, indent=2)
                zf.writestr("checksums.json", checksums_json)

            # Add optional reports
            if include_reports:
                reports_dir = REPORTS_DIR
                if reports_dir.exists():
                    for report_file in reports_dir.glob(f"{dataset_id}_*"):
                        if report_file.is_file():
                            arcname = f"reports/{report_file.name}"
                            zf.write(report_file, arcname)

        return str(zip_path)

    def export_filtered_dataset(
        self,
        dataset_id: str,
        scene_ids: List[str],
        difficulty_filter: Optional[str] = None,
        category_filter: Optional[str] = None,
        version: Optional[str] = None
    ) -> str:
        """
        Export filtered subset of dataset.

        Args:
            dataset_id: Dataset identifier
            scene_ids: Available scene IDs
            difficulty_filter: Filter by difficulty (easy, medium, hard)
            category_filter: Filter by question category
            version: Dataset version

        Returns:
            Path to created ZIP file
        """
        filtered_scenes = scene_ids  # In practice, would apply filters here

        return self.export_dataset_to_zip(
            dataset_id=dataset_id,
            scene_ids=filtered_scenes,
            version=version,
            include_metadata=True,
            include_reports=True
        )

    def verify_dataset_zip(self, zip_path: str) -> Dict[str, Any]:
        """
        Verify integrity of exported dataset ZIP.

        Returns verification report with checksums, counts, etc.
        """
        result = {
            "zip_path": zip_path,
            "valid": False,
            "errors": [],
            "warnings": [],
            "metadata": None,
            "file_count": 0,
            "checksum_verification": "pending"
        }

        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                # Check for required files
                file_list = zf.namelist()
                result["file_count"] = len(file_list)

                if "metadata.json" not in file_list:
                    result["errors"].append("Missing metadata.json")
                else:
                    # Load and validate metadata
                    metadata_json = zf.read("metadata.json").decode()
                    result["metadata"] = json.loads(metadata_json)

                if "checksums.json" not in file_list:
                    result["warnings"].append("Missing checksums.json - cannot verify file integrity")
                else:
                    # Verify file checksums
                    checksums_json = zf.read("checksums.json").decode()
                    checksums = json.loads(checksums_json)

                    all_match = True
                    for filename, expected_hash in checksums.get("files", {}).items():
                        if f"scenes/{filename}" in file_list:
                            file_data = zf.read(f"scenes/{filename}")
                            actual_hash = hashlib.sha256(file_data).hexdigest()
                            if actual_hash != expected_hash:
                                result["errors"].append(
                                    f"Checksum mismatch: {filename} "
                                    f"(expected {expected_hash}, got {actual_hash})"
                                )
                                all_match = False

                    result["checksum_verification"] = "passed" if all_match else "failed"

                result["valid"] = len(result["errors"]) == 0

        except zipfile.BadZipFile:
            result["errors"].append("Invalid ZIP file")
        except Exception as e:
            result["errors"].append(f"Verification error: {str(e)}")

        return result


class DatasetMigrator:
    """Handles dataset migration between formats and storage backends."""

    @staticmethod
    def export_for_external_tools(
        dataset_id: str,
        scene_ids: List[str],
        format: str = "coco"  # coco, yolo, csv
    ) -> str:
        """
        Export dataset in format compatible with external ML tools.

        Supported formats:
        - coco: Microsoft COCO format for object detection
        - yolo: YOLO format for object detection
        - csv: Simple CSV with metadata
        """
        exporter = DatasetExporter()

        if format == "coco":
            return exporter._export_coco_format(dataset_id, scene_ids)
        elif format == "yolo":
            return exporter._export_yolo_format(dataset_id, scene_ids)
        elif format == "csv":
            return exporter._export_csv_format(dataset_id, scene_ids)
        else:
            raise ValueError(f"Unsupported format: {format}")

    @staticmethod
    def _export_coco_format(dataset_id: str, scene_ids: List[str]) -> str:
        """Export to Microsoft COCO format."""
        # Placeholder: would implement full COCO format export
        pass

    @staticmethod
    def _export_yolo_format(dataset_id: str, scene_ids: List[str]) -> str:
        """Export to YOLO format."""
        # Placeholder: would implement full YOLO format export
        pass

    @staticmethod
    def _export_csv_format(dataset_id: str, scene_ids: List[str]) -> str:
        """Export to CSV format."""
        # Placeholder: would implement CSV export
        pass
