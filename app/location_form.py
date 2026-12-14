from flask_wtf import FlaskForm
from wtforms import StringField
from wtforms.validators import DataRequired, InputRequired, Length, ValidationError

from app.models.lender import encode_profile


class BorrowerAddressForm(FlaskForm):
    address = StringField(
        "Residential address",
        filters=[lambda value: (value or "").strip()],
        validators=[DataRequired(message="Enter your residential address."), Length(max=255)],
    )


class BusinessLocationForm(FlaskForm):
    business_address = StringField(
        "Business address",
        filters=[lambda value: (value or "").strip() or None],
        validators=[
            InputRequired(message="Enter your business address."),
            DataRequired(message="Enter your business address."),
            Length(max=300),
        ],
    )

    def validate_business_address(self, field):
        profile = encode_profile((self.description.data or "").strip() or None, field.data)
        if len((profile or "").encode("utf-8")) > 65535:
            raise ValidationError("Shorten the description or address to fit the business profile.")
