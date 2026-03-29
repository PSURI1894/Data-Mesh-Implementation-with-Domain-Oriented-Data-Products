from __future__ import annotations

import pytest
from pydantic import ValidationError

from datamesh.spec.models import Classification, DataProduct, PiiLevel, PortType


def test_valid_product_parses(valid_product: DataProduct) -> None:
    assert valid_product.id == "sales.orders"
    assert valid_product.primary_port().type == PortType.iceberg
    assert valid_product.slas.freshness_human == "1h"


def test_id_must_match_domain_and_name(valid_payload) -> None:
    valid_payload["id"] = "sales.wrong"
    with pytest.raises(ValidationError, match="must equal"):
        DataProduct.model_validate(valid_payload)


def test_domain_must_be_snake_case(valid_payload) -> None:
    valid_payload["domain"] = "Sales"
    valid_payload["id"] = "Sales.orders"
    with pytest.raises(ValidationError):
        DataProduct.model_validate(valid_payload)


def test_owner_must_be_email(valid_payload) -> None:
    valid_payload["owner"] = "not-an-email"
    with pytest.raises(ValidationError, match="contact email"):
        DataProduct.model_validate(valid_payload)


def test_output_port_uri_must_pin_version(valid_payload) -> None:
    valid_payload["output_ports"][0]["uri"] = "iceberg://sales.orders"
    with pytest.raises(ValidationError, match="must pin version"):
        DataProduct.model_validate(valid_payload)


def test_at_least_one_output_port(valid_payload) -> None:
    valid_payload["output_ports"] = []
    with pytest.raises(ValidationError):
        DataProduct.model_validate(valid_payload)


def test_contract_must_reference_real_port(valid_payload) -> None:
    valid_payload["contracts"][0]["port"] = "ghost"
    with pytest.raises(ValidationError, match="unknown output port"):
        DataProduct.model_validate(valid_payload)


def test_contract_version_is_semver(valid_payload) -> None:
    valid_payload["contracts"][0]["version"] = "v1"
    with pytest.raises(ValidationError, match="semver"):
        DataProduct.model_validate(valid_payload)


def test_sensitivity_flag(make_product) -> None:
    p = make_product(classification="confidential", tags=["privacy-reviewed"])
    assert p.is_sensitive
    assert p.classification == Classification.confidential
    q = make_product(pii="direct", tags=["privacy-reviewed"])
    assert q.is_sensitive and q.pii == PiiLevel.direct


def test_extra_fields_forbidden(valid_payload) -> None:
    valid_payload["surprise"] = True
    with pytest.raises(ValidationError):
        DataProduct.model_validate(valid_payload)
