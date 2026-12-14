from datetime import datetime, timezone
import json

from app.extensions import db


# Existing rows contain plain descriptions. Only profiles with an address
# need a structured value in the existing TEXT column.
_PROFILE_PREFIX = "LendLink profile v1\n"


def encode_profile(description, address):
    if not address and not (description or "").startswith(_PROFILE_PREFIX):
        return description
    return _PROFILE_PREFIX + json.dumps(
        {"description": description, "business_address": address}, ensure_ascii=False
    )


def decode_profile(value):
    if value and value.startswith(_PROFILE_PREFIX):
        try:
            data = json.loads(value[len(_PROFILE_PREFIX):])
        except ValueError:
            return value, None
        if isinstance(data, dict) and set(data) == {"description", "business_address"}:
            if all(item is None or isinstance(item, str) for item in data.values()):
                return data["description"], data["business_address"]
    return value, None


class Lender(db.Model):
    __tablename__ = "lenders"

    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"

    VALID_STATUSES = {
        STATUS_PENDING,
        STATUS_APPROVED,
        STATUS_REJECTED,
    }

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    _profile_text = db.Column("description", db.Text, nullable=True)

    @property
    def description(self):
        return decode_profile(self._profile_text)[0]

    @description.setter
    def description(self, value):
        self._profile_text = encode_profile(value, self.business_address)

    @property
    def business_address(self):
        return decode_profile(self._profile_text)[1]

    @business_address.setter
    def business_address(self, value):
        self._profile_text = encode_profile(self.description, value)

    status = db.Column(
        db.String(20),
        nullable=False,
        default=STATUS_PENDING,
    )

    owner_user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    reviewed_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True,
    )

    reviewed_by_user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_lenders_reviewed_by_user",
        ),
        nullable=True,
    )

    rejection_reason = db.Column(
        db.Text,
        nullable=True,
    )

    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')",
            name="ck_lenders_valid_status",
        ),
    )

    owner = db.relationship(
        "User",
        back_populates="owned_lenders",
        foreign_keys=[owner_user_id],
    )

    reviewed_by = db.relationship(
        "User",
        foreign_keys=[reviewed_by_user_id],
    )

    loan_offerings = db.relationship(
        "LoanOffering",
        back_populates="lender",
    )
