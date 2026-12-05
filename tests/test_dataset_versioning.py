"""
VisionForge AI Dataset Versioning & Export Tests

Tests for dataset versioning, reproducibility, and ZIP export functionality.
"""

import pytest
import tempfile
import zipfile
import json
from pathlib import Path
from backend.app.modules.dataset.versioning import (
    DatasetVersion,
    DatasetVersionManager,
    DatasetExporter,
    DatasetMigrator
)


class TestDatasetVersion:
    """Test DatasetVersion class."""

    def test_dataset_version_creation(self):
        """Test creating a dataset version."""
        dv = DatasetVersion(
            dataset_id="ds_test123",
            version="v1.0.0",
            seed=42,
            image_family="mechanical_assembly",
            num_scenes=10,
            difficulty="medium"
        )

        assert dv.dataset_id == "ds_test123"
        assert dv.version == "v1.0.0"
        assert dv.seed == 42
        assert dv.image_family == "mechanical_assembly"
        assert dv.num_scenes == 10
        assert dv.difficulty == "medium"
        assert dv.created_at is not None

    def test_dataset_version_to_dict(self):
        """Test converting version to dictionary."""
        dv = DatasetVersion(
            dataset_id="ds_test123",
            version="v1.0.0",
            seed=42,
            image_family="retail",
            num_scenes=5,
            difficulty="easy"
        )
        dv.checksum = "abc123def456"
        dv.file_count = 5

        result = dv.to_dict()

        assert result["dataset_id"] == "ds_test123"
        assert result["version"] == "v1.0.0"
        assert result["seed"] == 42
        assert result["checksum"] == "abc123def456"
        assert result["file_count"] == 5


class TestDatasetVersionManager:
    """Test DatasetVersionManager class."""

    def test_version_manager_creation(self):
        """Test creating a version manager."""
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = DatasetVersionManager(Path(tmpdir))
            assert manager.versions_catalog == {}

    def test_create_version(self):
        """Test creating a new dataset version."""
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = DatasetVersionManager(Path(tmpdir))

            dv = manager.create_version(
                dataset_id="ds_test123",
                seed=42,
                image_family="pcb_electronics",
                num_scenes=8,
                difficulty="hard",
                scene_ids=["sc_1", "sc_2", "sc_3", "sc_4", "sc_5", "sc_6", "sc_7", "sc_8"]
            )

            assert dv.dataset_id == "ds_test123"
            assert dv.version == "v1.0.0"
            assert dv.checksum is not None
            assert dv.file_count == 8

    def test_multiple_versions(self):
        """Test creating multiple versions of same dataset."""
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = DatasetVersionManager(Path(tmpdir))

            dv1 = manager.create_version(
                dataset_id="ds_test123",
                seed=42,
                image_family="retail",
                num_scenes=5,
                difficulty="easy",
                scene_ids=["sc_1", "sc_2", "sc_3", "sc_4", "sc_5"]
            )

            dv2 = manager.create_version(
                dataset_id="ds_test123",
                seed=123,
                image_family="retail",
                num_scenes=5,
                difficulty="medium",
                scene_ids=["sc_6", "sc_7", "sc_8", "sc_9", "sc_10"]
            )

            assert dv1.version == "v1.0.0"
            assert dv2.version == "v1.1.0"

    def test_get_version(self):
        """Test retrieving a specific version."""
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = DatasetVersionManager(Path(tmpdir))

            created_dv = manager.create_version(
                dataset_id="ds_test123",
                seed=42,
                image_family="aerospace",
                num_scenes=3,
                difficulty="hard",
                scene_ids=["sc_1", "sc_2", "sc_3"]
            )

            retrieved_dv = manager.get_version("ds_test123", "v1.0.0")

            assert retrieved_dv is not None
            assert retrieved_dv.version == "v1.0.0"
            assert retrieved_dv.seed == 42

    def test_get_latest_version(self):
        """Test getting latest version without specifying version."""
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = DatasetVersionManager(Path(tmpdir))

            dv1 = manager.create_version(
                dataset_id="ds_test123",
                seed=42,
                image_family="retail",
                num_scenes=2,
                difficulty="easy",
                scene_ids=["sc_1", "sc_2"]
            )

            dv2 = manager.create_version(
                dataset_id="ds_test123",
                seed=123,
                image_family="retail",
                num_scenes=2,
                difficulty="easy",
                scene_ids=["sc_3", "sc_4"]
            )

            latest = manager.get_version("ds_test123")  # No version specified

            assert latest is not None
            assert latest.version == "v1.1.0"

    def test_list_versions(self):
        """Test listing all versions of a dataset."""
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = DatasetVersionManager(Path(tmpdir))

            # Create 3 versions
            for i in range(3):
                manager.create_version(
                    dataset_id="ds_test123",
                    seed=42 + i,
                    image_family="retail",
                    num_scenes=5,
                    difficulty="medium",
                    scene_ids=[f"sc_{i}_{j}" for j in range(5)]
                )

            versions = manager.list_versions("ds_test123")

            assert len(versions) == 3
            assert versions[0].version == "v1.0.0"
            assert versions[1].version == "v1.1.0"
            assert versions[2].version == "v1.2.0"

    def test_compare_versions(self):
        """Test comparing two dataset versions."""
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = DatasetVersionManager(Path(tmpdir))

            dv1 = manager.create_version(
                dataset_id="ds_test123",
                seed=42,
                image_family="retail",
                num_scenes=5,
                difficulty="easy",
                scene_ids=["sc_1", "sc_2", "sc_3", "sc_4", "sc_5"]
            )

            dv2 = manager.create_version(
                dataset_id="ds_test123",
                seed=42,  # Same seed
                image_family="retail",
                num_scenes=5,
                difficulty="easy",  # Same difficulty
                scene_ids=["sc_1", "sc_2", "sc_3", "sc_4", "sc_5"]
            )

            comparison = manager.compare_versions("ds_test123", "v1.0.0", "v1.1.0")

            assert comparison["differences"]["seed_changed"] is False
            assert comparison["differences"]["difficulty_changed"] is False
            # Checksums should match for same seed and scenes
            assert comparison["differences"]["checksums_match"] is True


class TestDatasetExporter:
    """Test DatasetExporter class."""

    def test_exporter_creation(self):
        """Test creating an exporter."""
        with tempfile.TemporaryDirectory() as tmpdir:
            exporter = DatasetExporter(Path(tmpdir))
            assert exporter.storage_dir == Path(tmpdir)

    def test_export_dataset_to_zip_structure(self):
        """Test that exported ZIP has correct structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            exporter = DatasetExporter(tmpdir_path)

            # Create dummy PNG file
            dummy_png = tmpdir_path / "sc_test001.png"
            dummy_png.write_bytes(b"fake png data")

            zip_path = exporter.export_dataset_to_zip(
                dataset_id="ds_test123",
                scene_ids=["sc_test001"],
                version="v1.0.0",
                include_metadata=True,
                include_reports=False
            )

            # Verify ZIP was created
            assert Path(zip_path).exists()

            # Check ZIP contents
            with zipfile.ZipFile(zip_path, "r") as zf:
                files = zf.namelist()
                assert "metadata.json" in files

                # Verify metadata
                metadata_json = zf.read("metadata.json").decode()
                metadata = json.loads(metadata_json)
                assert metadata["dataset_id"] == "ds_test123"
                assert metadata["version"] == "v1.0.0"
                assert "scene_count" in metadata

    def test_verify_dataset_zip_valid(self):
        """Test verification of valid exported ZIP."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            exporter = DatasetExporter(tmpdir_path)

            # Create dummy PNG file
            dummy_png = tmpdir_path / "sc_test001.png"
            dummy_png.write_bytes(b"fake png data for testing")

            zip_path = exporter.export_dataset_to_zip(
                dataset_id="ds_test123",
                scene_ids=["sc_test001"],
                version="v1.0.0",
                include_metadata=True,
                include_reports=False
            )

            # Verify ZIP
            result = exporter.verify_dataset_zip(zip_path)

            assert result["valid"] is True
            assert len(result["errors"]) == 0
            assert result["metadata"] is not None
            assert result["metadata"]["dataset_id"] == "ds_test123"

    def test_verify_invalid_zip(self):
        """Test verification of invalid ZIP file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            exporter = DatasetExporter(tmpdir_path)

            # Create invalid file
            fake_zip = tmpdir_path / "fake.zip"
            fake_zip.write_text("not a zip file")

            result = exporter.verify_dataset_zip(str(fake_zip))

            assert result["valid"] is False
            assert len(result["errors"]) > 0


class TestDatasetMigrator:
    """Test DatasetMigrator class."""

    def test_migrator_unsupported_format(self):
        """Test that unsupported formats raise error."""
        with pytest.raises(ValueError, match="Unsupported format"):
            DatasetMigrator.export_for_external_tools(
                dataset_id="ds_test123",
                scene_ids=["sc_1"],
                format="unsupported_format"
            )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
