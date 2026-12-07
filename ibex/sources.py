"""Traction tabs the IBEX upload reads.

Only a blank cell whose header is IBEX is eligible. JS Sheet is linked from
the Direct Sourcing URL but is not one of the named tabs, so it is omitted.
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

# Shared with the connected Google account, but not with the service account,
# and none of its current tabs are in the upload list.
PARTNER_APPLICATIONS_ID = "1PYPebwsRPiO8y7ogsMegRpSFmR3E84gGPnJohcjm04o"

# Listed by the user. Neither the service account nor the connected Google
# account can open it, so its tabs are not guessed.
UNOPENED_SPREADSHEET_ID = "1VCTneWcGi78Ce2hQGhYOnB2lUK8Pj5sYCNN30Cr9vqU"

_DIRECT = dict(
    spreadsheet_id=DIRECT_SOURCING_ID,
    spreadsheet_name="DIRECT SOURCING TRACTION - EXPENSE",
    first_name="C",
    last_name="B",
    mobile="D",
    email="F",
    location="E",
    bpo="G",
    other_exp="H",
    education="I",
    ibex="N",
)


TABS: tuple[TabSpec, ...] = (
    TabSpec(tab="JOBSTREET 2", code="JOBSTREET 2", **_DIRECT),
    TabSpec(tab="BOSS JOB", code="BOSS JOB", **_DIRECT),
    TabSpec(tab="MYNIMO", code="MYNIMO", **_DIRECT),
    TabSpec(tab="FOUNDIT", code="FOUNDIT", **_DIRECT),
    TabSpec(
        spreadsheet_id=REFERRAL_ID,
        spreadsheet_name="Apply or Refer & EARN",
        tab="MODERN TRACTION",
        code="MT",
        ibex="Z",
        first_name="C",
        last_name="D",
        mobile="E",
        email="F",
        location="G",
        bpo="I",
        other_exp="J",
        education="K",
    ),
    TabSpec(
        spreadsheet_id=REFERRAL_ID,
        spreadsheet_name="Apply or Refer & EARN",
        tab="NEW AFFILIATE REFERRAL SYSTEM",
        code="NA",
        ibex="P",
        first_name="B",
        last_name="A",
        mobile="C",
        email="E",
        location="D",
        bpo="F",
        other_exp="G",
        education="H",
    ),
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
