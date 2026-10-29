#!/usr/bin/env python3
"""
Unit tests for Task B80: Matched-Cohort Supplied-Transcript Extension (Stage S0)
SPEC: paper_upgrade/artifacts/media_matched/SPEC_V3.md
"""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from test_task_b80_media_matched import *

if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
