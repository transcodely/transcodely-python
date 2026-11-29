from buf.validate import validate_pb2 as _validate_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from transcodely.v1 import common_pb2 as _common_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class OrganizationStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    ORGANIZATION_STATUS_UNSPECIFIED: _ClassVar[OrganizationStatus]
    ORGANIZATION_STATUS_ACTIVE: _ClassVar[OrganizationStatus]
    ORGANIZATION_STATUS_SUSPENDED: _ClassVar[OrganizationStatus]
    ORGANIZATION_STATUS_DELETED: _ClassVar[OrganizationStatus]
ORGANIZATION_STATUS_UNSPECIFIED: OrganizationStatus
ORGANIZATION_STATUS_ACTIVE: OrganizationStatus
ORGANIZATION_STATUS_SUSPENDED: OrganizationStatus
ORGANIZATION_STATUS_DELETED: OrganizationStatus

class Organization(_message.Message):
    __slots__ = ("id", "slug", "display_name", "billing_email", "currency", "status", "created_at", "updated_at", "plan_id", "plan_name", "payment_method_required", "grandfathered_at", "billing_standing", "grace_until", "standing_reason", "in_dunning", "consecutive_dunned_cycles", "billing_treatment")
    ID_FIELD_NUMBER: _ClassVar[int]
    SLUG_FIELD_NUMBER: _ClassVar[int]
    DISPLAY_NAME_FIELD_NUMBER: _ClassVar[int]
    BILLING_EMAIL_FIELD_NUMBER: _ClassVar[int]
    CURRENCY_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    PLAN_ID_FIELD_NUMBER: _ClassVar[int]
    PLAN_NAME_FIELD_NUMBER: _ClassVar[int]
    PAYMENT_METHOD_REQUIRED_FIELD_NUMBER: _ClassVar[int]
    GRANDFATHERED_AT_FIELD_NUMBER: _ClassVar[int]
    BILLING_STANDING_FIELD_NUMBER: _ClassVar[int]
    GRACE_UNTIL_FIELD_NUMBER: _ClassVar[int]
    STANDING_REASON_FIELD_NUMBER: _ClassVar[int]
    IN_DUNNING_FIELD_NUMBER: _ClassVar[int]
    CONSECUTIVE_DUNNED_CYCLES_FIELD_NUMBER: _ClassVar[int]
    BILLING_TREATMENT_FIELD_NUMBER: _ClassVar[int]
    id: str
    slug: str
    display_name: str
    billing_email: str
    currency: str
    status: OrganizationStatus
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    plan_id: str
    plan_name: str
    payment_method_required: bool
    grandfathered_at: _timestamp_pb2.Timestamp
    billing_standing: _common_pb2.BillingStanding
    grace_until: _timestamp_pb2.Timestamp
    standing_reason: str
    in_dunning: bool
    consecutive_dunned_cycles: int
    billing_treatment: _common_pb2.BillingTreatment
    def __init__(self, id: _Optional[str] = ..., slug: _Optional[str] = ..., display_name: _Optional[str] = ..., billing_email: _Optional[str] = ..., currency: _Optional[str] = ..., status: _Optional[_Union[OrganizationStatus, str]] = ..., created_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., plan_id: _Optional[str] = ..., plan_name: _Optional[str] = ..., payment_method_required: bool = ..., grandfathered_at: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., billing_standing: _Optional[_Union[_common_pb2.BillingStanding, str]] = ..., grace_until: _Optional[_Union[_timestamp_pb2.Timestamp, _Mapping]] = ..., standing_reason: _Optional[str] = ..., in_dunning: bool = ..., consecutive_dunned_cycles: _Optional[int] = ..., billing_treatment: _Optional[_Union[_common_pb2.BillingTreatment, str]] = ...) -> None: ...

class CheckSlugRequest(_message.Message):
    __slots__ = ("slug",)
    SLUG_FIELD_NUMBER: _ClassVar[int]
    slug: str
    def __init__(self, slug: _Optional[str] = ...) -> None: ...

class CheckSlugResponse(_message.Message):
    __slots__ = ("available", "normalized_slug", "reason", "message")
    AVAILABLE_FIELD_NUMBER: _ClassVar[int]
    NORMALIZED_SLUG_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    available: bool
    normalized_slug: str
    reason: str
    message: str
    def __init__(self, available: bool = ..., normalized_slug: _Optional[str] = ..., reason: _Optional[str] = ..., message: _Optional[str] = ...) -> None: ...

class CreateOrganizationRequest(_message.Message):
    __slots__ = ("slug", "display_name", "billing_email", "currency", "signup_attribution")
    SLUG_FIELD_NUMBER: _ClassVar[int]
    DISPLAY_NAME_FIELD_NUMBER: _ClassVar[int]
    BILLING_EMAIL_FIELD_NUMBER: _ClassVar[int]
    CURRENCY_FIELD_NUMBER: _ClassVar[int]
    SIGNUP_ATTRIBUTION_FIELD_NUMBER: _ClassVar[int]
    slug: str
    display_name: str
    billing_email: str
    currency: str
    signup_attribution: SignupAttribution
    def __init__(self, slug: _Optional[str] = ..., display_name: _Optional[str] = ..., billing_email: _Optional[str] = ..., currency: _Optional[str] = ..., signup_attribution: _Optional[_Union[SignupAttribution, _Mapping]] = ...) -> None: ...

class CreateOrganizationResponse(_message.Message):
    __slots__ = ("organization",)
    ORGANIZATION_FIELD_NUMBER: _ClassVar[int]
    organization: Organization
    def __init__(self, organization: _Optional[_Union[Organization, _Mapping]] = ...) -> None: ...

class GetOrganizationRequest(_message.Message):
    __slots__ = ("id_or_slug",)
    ID_OR_SLUG_FIELD_NUMBER: _ClassVar[int]
    id_or_slug: str
    def __init__(self, id_or_slug: _Optional[str] = ...) -> None: ...

class GetOrganizationResponse(_message.Message):
    __slots__ = ("organization",)
    ORGANIZATION_FIELD_NUMBER: _ClassVar[int]
    organization: Organization
    def __init__(self, organization: _Optional[_Union[Organization, _Mapping]] = ...) -> None: ...

class UpdateOrganizationRequest(_message.Message):
    __slots__ = ("id", "display_name", "billing_email")
    ID_FIELD_NUMBER: _ClassVar[int]
    DISPLAY_NAME_FIELD_NUMBER: _ClassVar[int]
    BILLING_EMAIL_FIELD_NUMBER: _ClassVar[int]
    id: str
    display_name: str
    billing_email: str
    def __init__(self, id: _Optional[str] = ..., display_name: _Optional[str] = ..., billing_email: _Optional[str] = ...) -> None: ...

class UpdateOrganizationResponse(_message.Message):
    __slots__ = ("organization",)
    ORGANIZATION_FIELD_NUMBER: _ClassVar[int]
    organization: Organization
    def __init__(self, organization: _Optional[_Union[Organization, _Mapping]] = ...) -> None: ...

class ListOrganizationsRequest(_message.Message):
    __slots__ = ("pagination", "include_inactive")
    PAGINATION_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_INACTIVE_FIELD_NUMBER: _ClassVar[int]
    pagination: _common_pb2.PaginationRequest
    include_inactive: bool
    def __init__(self, pagination: _Optional[_Union[_common_pb2.PaginationRequest, _Mapping]] = ..., include_inactive: bool = ...) -> None: ...

class ListOrganizationsResponse(_message.Message):
    __slots__ = ("organizations", "pagination")
    ORGANIZATIONS_FIELD_NUMBER: _ClassVar[int]
    PAGINATION_FIELD_NUMBER: _ClassVar[int]
    organizations: _containers.RepeatedCompositeFieldContainer[Organization]
    pagination: _common_pb2.PaginationResponse
    def __init__(self, organizations: _Optional[_Iterable[_Union[Organization, _Mapping]]] = ..., pagination: _Optional[_Union[_common_pb2.PaginationResponse, _Mapping]] = ...) -> None: ...

class SignupAttribution(_message.Message):
    __slots__ = ("utm_source", "utm_medium", "utm_campaign", "landing_path", "referrer_host")
    UTM_SOURCE_FIELD_NUMBER: _ClassVar[int]
    UTM_MEDIUM_FIELD_NUMBER: _ClassVar[int]
    UTM_CAMPAIGN_FIELD_NUMBER: _ClassVar[int]
    LANDING_PATH_FIELD_NUMBER: _ClassVar[int]
    REFERRER_HOST_FIELD_NUMBER: _ClassVar[int]
    utm_source: str
    utm_medium: str
    utm_campaign: str
    landing_path: str
    referrer_host: str
    def __init__(self, utm_source: _Optional[str] = ..., utm_medium: _Optional[str] = ..., utm_campaign: _Optional[str] = ..., landing_path: _Optional[str] = ..., referrer_host: _Optional[str] = ...) -> None: ...
