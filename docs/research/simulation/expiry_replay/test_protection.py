"""Use synthetic evidence and seal metadata only for protected-load tests."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch
import json

from .bar_snapshot import mixed_snapshot, snapshot
from .bars import BarTape, read_rows
from .cp_underlying import ParityBarTape, ParitySession
from .evidence import File, Tape
from .protection import REGISTER, allow_session, protected, protection
from .workflow import binding


class SealTests(TestCase):
    def test_register_matches_immutable_source_metadata(self):
        parent = REGISTER.parent.parent
        origin = parent / "2026-11-28-expiry-en574/session-register.json"
        native = parent / "2026-11-28-expiry-en564/session-index.json"
        seal = json.loads(REGISTER.read_bytes())
        self.assertEqual(sha256(origin.read_bytes()).hexdigest(), seal["register_sha256"])
        self.assertEqual(sha256(native.read_bytes()).hexdigest(), seal["native_index_sha256"])
        originals = json.loads(origin.read_bytes())["sessions"]
        self.assertEqual(set(seal["c1"]), {k[6:] for k, row in originals.items() if row["cohort"] == "C1"})
        for day, row in seal["c1"].items():
            key = f"NIFTY-{day}"
            for field in ("database_sha256", "manifest_sha256"):
                self.assertEqual(row[field], originals[key][field])
            self.assertEqual(row["native_manifest"], json.loads(native.read_bytes())[key])

    def test_identity_gate_rejects_relabel_and_swapped_index(self):
        for index in ("NIFTY", "SENSEX"):
            for exposure in ("EXPOSED", "PROSPECTIVE"):
                with self.subTest(index=index, exposure=exposure):
                    with self.assertRaises(PermissionError):
                        allow_session(SimpleNamespace(date="2024-01-11", underlying=index, exposure=exposure), True)
        self.assertTrue(protected("SENSEX", "2026-11-19"))
        self.assertTrue(protected("NIFTY", "2026-11-23"))
        self.assertFalse(protected("NIFTY", "2026-11-17"))

    def test_known_cache_hash_refused_before_file_open(self):
        metadata = json.loads(REGISTER.read_bytes())["c1"]["2024-01-11"]
        protection()
        for digest in metadata.values():
            with patch.object(Path, "open", side_effect=AssertionError("opened market data")):
                with self.assertRaises(PermissionError):
                    File(Path("renamed-copy.sqlite"), digest).verify()

    def test_snapshot_group_and_sql_rows_reject_before_query(self):
        spec = SimpleNamespace(underlying="NIFTY", date="2024-01-11", exposure="EXPOSED", native_seconds=1)
        connection = Mock()
        with self.assertRaises(PermissionError):
            read_rows(connection, spec)
        connection.execute.assert_not_called()
        with patch("docs.research.simulation.expiry_replay.bar_snapshot.permitted",
                   return_value=Path("uncreated-EN584-output.sqlite")), patch(
                       "docs.research.simulation.expiry_replay.bar_snapshot.sqlite3.connect",
                       side_effect=AssertionError("queried market data")):
            with self.assertRaises(PermissionError):
                snapshot("renamed.sqlite", "out.sqlite", [("SENSEX", "2026-11-05"),
                         ("NIFTY", spec.date)], 1, allow_prospective=True)
            with self.assertRaises(PermissionError):
                mixed_snapshot("renamed.sqlite", "out.sqlite", "NIFTY", spec.date,
                               allow_prospective=True)

    def test_tapes_and_freeze_check_before_evidence_payload(self):
        from .test_bars import breeze_fixture
        from .test_engine import synthetic, fixture_row
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as folder:
            directory = Path(folder)
            q = synthetic(directory, [fixture_row(100)])
            s = breeze_fixture(directory / "bars.sqlite")
            cp = ParitySession(**(vars(s) | dict(native_seconds=1, availability_lag=1, future_expiry=None)))
            sessions = [(Tape, q), (BarTape, s), (ParityBarTape, cp)]
            for tape, session in sessions:
                invalid = replace(session, date="2024-01-11", exposure="EXPOSED")
                with patch.object(File, "verify", side_effect=AssertionError("read evidence file")):
                    with self.assertRaises(PermissionError):
                        tape(invalid, allow_prospective=True)
                    with self.assertRaises(PermissionError):
                        binding((REGISTER, {"arms": {}}, [(REGISTER, q), (REGISTER, invalid)]),
                                allow_prospective=True)
