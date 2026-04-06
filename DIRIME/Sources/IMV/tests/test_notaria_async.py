"""Tests async sin TestClient - RAM-seguro"""
import asyncio
import pytest
from api.notaria_router import (
    get_archivo_status, export_notaria_report, 
    certifica, health_deep, DocumentoInput
)

class TestArchivoAsync:
    def test_archivo_retorna_scalar_s(self):
        result = asyncio.run(get_archivo_status())
        assert "scalar_s" in str(result)

class TestExportAsync:
    def test_export_tiene_timestamp(self):
        result = asyncio.run(export_notaria_report())
        assert "report_timestamp" in str(result)

class TestCertificaAsync:
    def test_certifica_retorna_doc_id(self):
        doc = DocumentoInput(contenido="test", tipo="DOCUMENTO")
        result = asyncio.run(certifica(doc))
        assert "doc_id" in str(result)

class TestHealthDeepAsync:
    def test_health_deep_status_field(self):
        result = asyncio.run(health_deep())
        assert "status" in str(result)
