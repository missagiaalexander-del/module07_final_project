# tools.py
# Author: Alexander R. Missagia

import database


class AircraftTools:
    """Database tools available to the aircraft assistant."""

    def __init__(self, db_file):
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may request."""
        return [
            self.lookup_aircraft,
            self.request_lead_status_change,
            self.check_request,
        ]

    def lookup_aircraft(
        self,
        aircraft_type=None,
        min_year=None,
        min_seats=None,
        min_range_nm=None,
        max_price_usd=None,
    ):
        """Look up aircraft matching recorded specifications.

        Args:
            aircraft_type: Light, midsize, or heavy jet category.
            min_year: Minimum acceptable aircraft year.
            min_seats: Minimum number of seats.
            min_range_nm: Minimum range in nautical miles.
            max_price_usd: Maximum listed price in US dollars.
        """
        matches = database.lookup_aircraft(
            self.db_file,
            aircraft_type,
            min_year,
            min_seats,
            min_range_nm,
            max_price_usd,
        )

        if not matches:
            return "No recorded aircraft matches those specifications."

        lines = ["Recorded aircraft (sample data; verify real listings):"]
        for aircraft in matches:
            lines.append(
                f"{aircraft['listing_id']}: {aircraft['model']}, "
                f"{aircraft['year']}, {aircraft['seats']} seats, "
                f"{aircraft['range_nm']} nm range, "
                f"${aircraft['price_usd']:,}, "
                f"availability: {aircraft['availability']}."
            )
        return "\n".join(lines)

    def request_lead_status_change(self, lead_id, new_status):
        """Request a lead-status change for staff approval.

        Args:
            lead_id: The lookup request ID, such as L100.
            new_status: The proposed new lead status.
        """
        if database.find_lead(self.db_file, lead_id) is None:
            return f"No lookup request {lead_id} was found."

        number = database.add_change_request(self.db_file, lead_id, new_status)
        return (
            f"Request {number} sent to staff for approval. "
            f"Lead {lead_id} has not changed yet."
        )

    def check_request(self, number):
        """Check the decision on a status-change request.

        Args:
            number: The request number, such as 1.
        """
        try:
            number = int(number)
        except (ValueError, TypeError, OverflowError):
            return "Request numbers must be whole numbers."

        request = database.find_request(self.db_file, number)
        if request is None:
            return f"There is no request {number}."

        return f"Request {number} for lead {request['lead_id']} is {request['status']}."

    def run(self, name, arguments, history):
        """Validate a model's tool request before running it."""
        if not isinstance(arguments, dict):
            return "Tool arguments are missing."

        if name == "lookup_aircraft":
            criteria = {}
            fields = (
                "aircraft_type",
                "min_year",
                "min_seats",
                "min_range_nm",
                "max_price_usd",
            )

            for field in fields:
                value = arguments.get(field)
                if value == "":
                    value = None

                if field == "aircraft_type" and isinstance(value, str):
                    aliases = {
                        "light": "light jet",
                        "midsize": "midsize jet",
                        "heavy": "heavy jet",
                    }
                    value = aliases.get(
                        value.strip().lower(),
                        value.strip().lower(),
                    )

                if value is not None and not self.customer_said(history, str(value)):
                    return f"The customer has not provided {field}. Ask them for it."

                criteria[field] = value

            if all(value is None for value in criteria.values()):
                return "Ask the customer for aircraft specifications."

            try:
                for field in fields[1:]:
                    if criteria[field] is not None:
                        criteria[field] = int(criteria[field])
            except (ValueError, TypeError, OverflowError):
                return "Aircraft specification numbers must be whole numbers."

            return self.lookup_aircraft(**criteria)

        if name == "request_lead_status_change":
            lead_id = self.clean(arguments, "lead_id").upper()
            new_status = self.clean(arguments, "new_status").lower()

            if lead_id == "" or new_status == "":
                return "The lead ID and new status are both required."

            if not self.customer_said(history, lead_id):
                return "The customer has not given that lead ID."

            if not self.customer_said(history, new_status):
                return "The customer has not requested that status."

            return self.request_lead_status_change(lead_id, new_status)

        if name == "check_request":
            number = self.clean(arguments, "number")

            if number == "":
                return "Ask the customer for the request number."

            if not self.customer_said(history, number):
                return "The customer has not given that request number."

            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return a trimmed argument or an empty string."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Convert text to lower-case whole words."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Check whether the customer supplied the value."""
        wanted = self.words(text)

        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
