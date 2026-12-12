from openpyxl import Workbook

from app.json_io import write_json
from app.services import batch_service, invoice_result_check_service as result_check
from app.services import sensitive_word_service as sensitive
from app.services.invoice_adapters import mc_adapter
from tests.test_batch_service import make_record, make_result


def test_mc_checks_structure_and_sensitive_words_with_one_open(tmp_path, monkeypatch):
    monkeypatch.setattr(batch_service, "BATCH_ROOT", tmp_path / "batches")
    monkeypatch.setattr(sensitive, "SENSITIVE_WORDS_PATH", tmp_path / "words.json")
    write_json(
        sensitive.SENSITIVE_WORDS_PATH,
        {"keywords": [{"keyword": "液体", "fields": ["ProductCN"], "enabled": True}]},
    )
    item = make_record(carrier_code="MC", warehouse_code="LGB8", country_code="US")
    batch, _ = batch_service.ensure_batch_after_first_scan("20260819", make_result([item]))
    path = tmp_path / "MC_LGB8_1箱.xlsx"
    group = {
        "carrier_code": "MC", "country_code": "US", "template_version": "1.0",
        "warehouse_code": "LGB8", "planned_output_path": str(path),
        "machine_keys": [[item.source_id, item.carton_number]],
        "carton_numbers": [item.carton_number],
    }
    write_json(batch.directory / "merge_plan.json", {"CountryCode": "US", "Groups": [group]})
    book = Workbook()
    sheet = book.active
    sheet.title = "模板"
    book.create_sheet("渠道列表")
    book.create_sheet("地址库")
    sheet["B2"] = "测试渠道"
    sheet["B3"] = "LGB8"
    sheet["B4"] = "=B3"
    sheet["B16"] = 1
    sheet["H17"] = "产品中文品名*"
    sheet["A18"] = item.carton_number
    sheet["H18"] = "液体"
    sheet["R18"] = "https://example.com/product.jpg"
    book.save(path)
    expected = sensitive.scan_output_files([path])
    assert expected.hit_count == 1

    opens = []
    real_open = mc_adapter.load_workbook

    def tracked_open(file, **kwargs):
        opens.append(file)
        return real_open(file, **kwargs)

    for module in (sensitive, mc_adapter):
        monkeypatch.setattr(module, "load_workbook", tracked_open)

    result = result_check.run_result_check(batch)
    assert result.passed
    assert result.warning_count == expected.hit_count
    assert result.warnings == expected.warning_messages
    assert opens == [path]

    sheet["B4"] = "公式已被覆盖"
    book.save(path)
    result = result_check.run_result_check(batch)
    assert not result.passed
    assert result.errors == [f"{path.name}：B4 必须保留公式"]
    assert result.warnings == []
    assert result.warning_count == 0
    assert opens == [path, path]
    book.close()
