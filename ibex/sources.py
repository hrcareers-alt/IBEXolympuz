"""Workbooks the IBEX upload reads.

A tab is in scope when its header row has a column named IBEX. The column
letter is discovered from that header, not from a fixed list of tab names.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TabSpec:
    spreadsheet_id: str
    spreadsheet_name: str
    tab: str
    code: str
    ibex: str
    first_name: str
    last_name: str
    mobile: str
    email: str
    location: str
    bpo: str
    other_exp: str
    education: str


DIRECT_SOURCING_ID = "12B9N-5AGpWBT8R1ePXBZIwnFmBC7MadIPo5NESUbAuw"
REFERRAL_ID = "1NoRX955F0dpxMReiC-6lcd3hgxFDccS3H9hzabTQghE"

PARTNER_APPLICATIONS_ID = "1PYPebwsRPiO8y7ogsMegRpSFmR3E84gGPnJohcjm04o"
WEBHUB_ID = "1VCTneWcGi78Ce2hQGhYOnB2lUK8Pj5sYCNN30Cr9vqU"

WORKBOOKS: tuple[tuple[str, str], ...] = (
    (DIRECT_SOURCING_ID, "DIRECT SOURCING TRACTION - EXPENSE"),
    (WEBHUB_ID, "WebHub"),
    (PARTNER_APPLICATIONS_ID, "Apply For A Job Across All Partners"),
    (REFERRAL_ID, "Apply or Refer & EARN"),
)

BATCH_LIMIT = 10

FORM_URL = (
    "https://docs.google.com/forms/d/e/"
    "1FAIpQLSdxw6nizkhs3hUXEj2maOdIw_BhcoGA0SoegKceCIbNo9CppQ/viewform"
)

REFERRER_XID = "BHL-XTRA-178"
REFERRER_NAME = "Edward Belacse"
REFERRER_MOBILE = "9422642828"
REMARK = "Executive Team"
CONSENT = "I agree and give my consent"
MODE = "Virtual Express Lobby (VEL)"
SECRET_ENV = "GOOGLE_SERVICE_ACCOUNT_JSON"
SERVICE_ACCOUNT_EMAIL = "jobstreet@olympuz-cnx.iam.gserviceaccount.com"
