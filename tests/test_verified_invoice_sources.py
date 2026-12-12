import os
from pathlib import Path

import pytest
from openpyxl import load_workbook

from app.json_io import read_json
from app.services import batch_service as batches
from app.services import invoice_scan_service as scan
from app.services.invoice_adapters.mc_adapter import McAdapter
from app.services.invoice_content_merge_service import run_content_merge
from app.services.invoice_fast_merge_service import run_quick_merge
from app.services.invoice_prepare_service import run_prepare_merge
from app.services.invoice_second_scan_service import run_second_scan
from tests.test_invoice_country import country_address_book
from tests.test_invoice_sources import _write_meta_invoice


@pytest.fixture
def invoice(tmp_path, monkeypatch, country_address_book):
    monkeypatch.setattr(batches, "BATCH_ROOT", tmp_path / "batches")
    monkeypatch.setattr("app.services.invoice_fast_merge_service.QUICK_MERGE_ROOT", tmp_path / "quick")
    monkeypatch.setattr("app.services.merge_plan_service.MERGE_RESULT_ROOT", tmp_path / "out")
    monkeypatch.setattr("app.services.invoice_content_merge_service.LOCAL_TEMP_ROOT", tmp_path / "local")
    source = tmp_path / "input" / "one.xlsx"
    source.parent.mkdir()
    _write_meta_invoice(source, WarehouseCode="LGB8", CarrierCode="MC", CarrierName="迈创")
    book = load_workbook(source)
    sheet = book.active
    sheet.title = "迈创发票"
    sheet["F1"] = "否"
    sheet["A18"] = "FBA3U000001"
    sheet["R18"] = "https://example.com/image"
    sheet["A20"] = "FBA3U000001"
    sheet["H20"] = "第二行"
    sheet["I20"] = "=1+1"
    sheet["A29"] = "连续八个空行后不读取"
    book.save(source)
    book.close()
    return source


def first_scan(path):
    result = scan.scan_original_invoices("20260819", [path.parent], carrier_code="MC", country_code="US")
    assert result.passed, result.errors
    return batches.ensure_batch_after_first_scan("20260819", result)[0]


def change_bytes(path):
    stat = path.stat()
    data = bytearray(path.read_bytes())
    data[10] ^= 1  # ZIP 文件头的时间字段，不改变工作表内容或文件长度
    path.write_bytes(data)
    os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))


def test_reuse_bound_to_verified_bytes_and_current_batch(invoice, monkeypatch):
    batch = first_scan(invoice)
    digest = scan.sha256_file(invoice)
    assert batch.verified.mc_values[digest] == McAdapter()._read_source(invoice)
    assert len(batch.verified.mc_values[digest][1]) == 2
    assert "verified" not in read_json(batch.directory / "snapshot.json")
    assert not batches.load_batch(batch.directory).verified.metadata
    assert batches.reload_batch(batch).verified is batch.verified
    monkeypatch.setattr(scan, "read_system_meta", lambda *a, **kw: pytest.fail("重复解析元数据"))
    prepared = run_prepare_merge(batch)
    assert prepared.passed, prepared.errors
    captured = []

    def capture_group(self, group, output):
        paths = [Path(p) for p in group["input_files"]]
        captured.extend(group["verified_mc_sources"][p] for p in paths)
        Path(output).write_bytes(b"test")

    monkeypatch.setattr(McAdapter, "merge_group", capture_group)
    monkeypatch.setattr(McAdapter, "validate_output", lambda *a: [])
    merged = run_content_merge(batches.reload_batch(batch))
    assert merged.passed, merged.errors
    assert captured == [batch.verified.mc_values[digest]]


@pytest.mark.parametrize("broken", [False, True])
def test_second_scan_rejects_changes_even_with_unchanged_timestamp(invoice, broken):
    batch = first_scan(invoice)
    quick = run_quick_merge(batch)
    assert quick.passed
    path = next(Path(quick.root).rglob("*.xlsx"))
    if broken:
        path.write_bytes(b"broken")
    else:
        change_bytes(path)
    result = run_second_scan(batches.reload_batch(batch))
    assert not result.passed
    assert any(("Excel 无法读取" if broken else "SHA256") in err for err in result.errors)
    assert result.errors == run_second_scan(batches.load_batch(batch.directory)).errors


def test_content_merge_rechecks_copy_after_prepare(invoice):
    batch = first_scan(invoice)
    assert run_prepare_merge(batch).passed
    plan = read_json(batch.directory / "merge_plan.json")
    change_bytes(Path(plan["Groups"][0]["input_files"][0]))
    result = run_content_merge(batches.reload_batch(batch))
    assert not result.passed
    assert any("SHA256 已变化" in err for err in result.errors)
    assert not result.output_files


def test_restart_reparses_and_does_not_trust_snapshot(invoice):
    batch = first_scan(invoice)
    assert run_quick_merge(batch).passed
    restored = batches.load_batch(batch.directory)
    restored.snapshot["Files"][0]["date_id"] = "20261001"
    result = run_second_scan(restored)
    assert not result.passed
    assert any("DateID 不一致" in err for err in result.errors)


def test_budget_exhaustion_uses_original_reader(invoice):
    verified = scan.VerifiedSources(remaining_bytes=0)
    meta, error, digest = scan._scan_source(invoice, verified)
    assert error is None and not verified.metadata
    assert scan.read_verified_copy(invoice, verified) == (meta, None, digest)


def test_third_party_edit_during_scan_does_not_bind_old_metadata_to_new_file(invoice, monkeypatch):
    original = scan.read_system_meta

    def read_then_change(path, **kwargs):
        result = original(path, **kwargs)
        if not kwargs.get("read_only"):
            change_bytes(path)
        return result

    monkeypatch.setattr(scan, "read_system_meta", read_then_change)
    batch = first_scan(invoice)
    assert scan.sha256_file(invoice) not in batch.verified.metadata
    assert not run_quick_merge(batch).passed


def test_excel_cleanup_quits_even_if_alert_setting_fails(monkeypatch):
    from app.services.invoice_adapters import mc_adapter

    class Excel:
        @property
        def DisplayAlerts(self):
            return False

        def Quit(self):
            calls.append("quit")

    calls = []
    warnings = []
    monkeypatch.setattr(mc_adapter, "_mc_excel", Excel())
    monkeypatch.setattr(mc_adapter, "log_event", lambda *a, **kw: warnings.append(kw["detail"]))
    mc_adapter.close_mc_excel()
    mc_adapter.close_mc_excel()
    assert calls == ["quit"]
    assert mc_adapter._mc_excel is None
    assert len(warnings) == 1 and "DisplayAlerts" in warnings[0]


def test_slow_excel_release_is_measured_separately(monkeypatch):
    from app.services.invoice_adapters import mc_adapter
    from unittest.mock import Mock

    warnings = []
    monkeypatch.setattr(mc_adapter, "_mc_excel", Mock())
    monkeypatch.setattr(mc_adapter, "perf_counter", iter([1.0, 1.001, 61.001]).__next__)
    monkeypatch.setattr(mc_adapter, "log_event", lambda *a, **kw: warnings.append(kw["detail"]))
    mc_adapter.close_mc_excel()
    assert len(warnings) == 1
    assert "退出请求 0.001s" in warnings[0] and "释放引用 60.000s" in warnings[0]


def test_partial_excel_initialization_quits_private_instance(monkeypatch):
    from app.services.invoice_adapters import mc_adapter
    from unittest.mock import Mock
    import win32com.client

    class Excel:
        Quit = Mock()

        @property
        def ScreenUpdating(self):
            return True

    instance = Excel()
    monkeypatch.setattr(mc_adapter, "_mc_excel", None)
    monkeypatch.setattr(win32com.client, "DispatchEx", lambda name: instance)
    with pytest.raises(AttributeError):
        mc_adapter._mc_calculator()
    instance.Quit.assert_called_once()
    assert mc_adapter._mc_excel is None
