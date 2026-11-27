
"""Insurance premium calculator and policy management utilities."""

import math
import os
import secrets
import tarfile
from datetime import date, datetime
from pathlib import Path, PurePosixPath, PureWindowsPath
from urllib.parse import urlsplit
from http.client import HTTPSConnection
from defusedxml import ElementTree as ET
from defusedxml.common import DefusedXmlException


# Global quote book and application configuration.
quotes = {}
HOST = "127.0.0.1"
UNDERWRITER_TOKEN = os.environ.get("UNDERWRITER_TOKEN")
LOG_FILE = Path(__file__).resolve().parent / "premium_quotes.log"
BASE_RATES = {"health": 5000, "motor": 3000, "life": 8000}


def import_claim_documents(archive_path):
    """Safely extract regular files and directories from a TAR archive."""
    destination = Path("claims_docs").resolve()
    destination.mkdir(parents=True, exist_ok=True)

    with tarfile.open(archive_path, "r:*") as archive:
        safe_members = []
        seen_targets = set()
        total_size = 0
        members = archive.getmembers()

        if len(members) > 1000:
            raise ValueError("Archive contains too many entries.")

        for member in members:
            member_path = PurePosixPath(member.name)
            windows_path = PureWindowsPath(member.name)

            if member_path.is_absolute():
                raise ValueError(f"Unsafe archive path: {member.name}")

            if windows_path.is_absolute() or windows_path.drive:
                raise ValueError(f"Unsafe archive path: {member.name}")

            if ".." in member_path.parts or "\\" in member.name:
                raise ValueError(f"Unsafe archive path: {member.name}")

            if not member_path.parts:
                raise ValueError(f"Unsafe archive path: {member.name}")

            target = (
                destination / Path(*member_path.parts)
            ).resolve()

            if not target.is_relative_to(destination):
                raise ValueError(
                    f"Archive path escapes destination: {member.name}"
                )

            if not (member.isfile() or member.isdir()):
                raise ValueError(
                    f"Unsafe archive member type: {member.name}"
                )

            if target in seen_targets:
                raise ValueError(
                    f"Duplicate archive destination: {member.name}"
                )

            seen_targets.add(target)
            total_size += member.size

            if total_size > 100 * 1024 * 1024:
                raise ValueError("Archive exceeds the 100 MiB limit.")

            safe_members.append(member)

        # Validate every entry before extracting any of them.
        archive.extractall(
            path=destination,
            members=safe_members,
            filter="data",
        )


def calculate_premium(
    policy_type, age, sum_insured, smoker, claims, discounts=None
):  # pylint: disable=too-many-arguments,too-many-positional-arguments
    """Calculate a premium using the configured rates and adjustments."""
    if discounts is None:
        discounts = []

    if policy_type not in BASE_RATES:
        raise ValueError(f"Unsupported policy type: {policy_type}")

    if age < 0 or sum_insured < 0 or claims < 0:
        raise ValueError("Age, sum insured, and claims cannot be negative.")

    if any(discount < 0 for discount in discounts):
        raise ValueError("Discounts cannot be negative.")

    premium = BASE_RATES[policy_type] + sum_insured * 0.002

    if age > 45:
        premium *= 1.5

    if smoker:
        premium *= 1.3

    premium += claims * 1000

    for discount in discounts:
        premium -= discount

    return max(0, premium)


def age_from_dob(dob):
    """Calculate age accurately from a date in DD-MM-YYYY format."""
    if isinstance(dob, str):
        dob = datetime.strptime(dob, "%d-%m-%Y").date()

    if dob > date.today():
        raise ValueError("Date of birth cannot be in the future.")

    today = date.today()
    return today.year - dob.year - (
        (today.month, today.day) < (dob.month, dob.day)
    )


def policy_number():
    """Generate a six-digit policy reference using a secure random source."""
    while True:
        number = f"POL-{secrets.randbelow(900000) + 100000}"
        if number not in quotes:
            return number


def save_quote(name, premium):
    """Save a quote in memory and append it to the quote log."""
    number = policy_number()
    quotes[number] = {"name": name, "premium": premium}

    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(f"{number},{name},{premium:.2f}\n")

    return number


def import_policies(xml_text):
    """Import valid policy records from untrusted XML text."""
    result = []

    try:
        root = ET.fromstring(xml_text)
    except (ET.ParseError, DefusedXmlException, TypeError, ValueError):
        return result

    for policy in root.findall("policy"):
        try:
            policy_type = policy.get("type")
            age = int(policy.get("age"))
            sum_insured = int(policy.get("sum"))

            if (
                policy_type not in BASE_RATES
                or age < 0
                or sum_insured < 0
            ):
                continue

            result.append((policy_type, age, sum_insured))
        except (TypeError, ValueError):
            continue

    return result


def fetch_rates(url):
    """Fetch rate data over HTTPS with certificate verification enabled."""

    parsed_url = urlsplit(url)

    if (
        parsed_url.scheme.lower() != "https"
        or not parsed_url.hostname
        or parsed_url.username
        or parsed_url.password
        or parsed_url.port not in (None, 443)
    ):
        raise ValueError("Only valid HTTPS URLs on port 443 are permitted.")

    connection = HTTPSConnection(parsed_url.hostname, timeout=5)

    try:
        path = parsed_url.path or "/"
        if parsed_url.query:
            path += "?" + parsed_url.query

        connection.request("GET", path)
        response = connection.getresponse()

        if response.status != 200:
            raise OSError(f"Rate server returned HTTP {response.status}")

        return response.read()
    finally:
        connection.close()


def monthly_instalment(premium, months=12):
    """Calculate a whole-unit monthly instalment."""
    if months <= 0:
        raise ValueError("Months must be greater than zero.")

    if premium < 0:
        raise ValueError("Premium cannot be negative.")

    return math.floor(premium / months)


def is_authorised(token):
    """Check the supplied token against the configured secret."""
    if not UNDERWRITER_TOKEN or not token:
        return False

    return secrets.compare_digest(token, UNDERWRITER_TOKEN)


def renewal_due(start, years=1):
    """Calculate the renewal date in YYYY-MM-DD format."""
    start_date = datetime.strptime(start, "%Y-%m-%d").date()

    if years < 0:
        raise ValueError("Years cannot be negative.")

    try:
        renewal_date = start_date.replace(
            year=start_date.year + years
        )
    except ValueError:
        # Handle 29 February when the target year is not a leap year.
        renewal_date = start_date.replace(
            year=start_date.year + years, day=28
        )

    return renewal_date.strftime("%Y-%m-%d")


def print_quotes():
    """Print all quotes stored in the current session."""
    print("===== Quote Book =====")

    for index, (number, quote) in enumerate(quotes.items(), start=1):
        print(
            index,
            number,
            quote["name"],
            "Rs.",
            quote["premium"],
        )


def main():
    """Run the insurance calculator demonstration."""
    first_quote = calculate_premium(
        "health", 30, 500000, False, 0
    )
    second_quote = calculate_premium(
        "health", 30, 500000, False, 0
    )
    senior_quote = calculate_premium(
        "motor", 50, 800000, False, 0
    )
    discounted_quote = calculate_premium(
        "life", 25, 100000, False, 0, [3000, 3000, 3000]
    )

    print("Quote 1:", first_quote)
    print("Quote 2 (same customer details):", second_quote)
    print("Non-smoker aged 50:", senior_quote)
    print("Life with stacked discounts:", discounted_quote)
    print("Age from DOB 31-12-1990:", age_from_dob("31-12-1990"))
    print("Monthly instalment:", monthly_instalment(senior_quote))
    print("Renewal due:", renewal_due("2025-03-15"))

    xml_text = (
        "<policies>"
        "<policy type='health' age='40' sum='300000'/>"
        "<policy type='motor' age='abc' sum='1'/>"
        "</policies>"
    )
    print("Imported:", import_policies(xml_text))
    print("Saved as:", save_quote("Kiran", first_quote))
    print("Authorised:", is_authorised("uw-7f3a9c2e1b"))
    print("Server would listen on", HOST)
    print_quotes()


if __name__ == "__main__":
    main()
