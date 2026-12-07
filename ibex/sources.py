"""Traction tabs the IBEX upload reads.

Only a blank cell whose header is IBEX is eligible. The Direct Sourcing link
opens JS Sheet (IBEX in column M). That tab, and the other IBEX columns found
on 8 December 2026, stay out of this list until they are named in the upload
rules. The named Direct Sourcing tabs are JOBSTREET 2, BOSS JOB, MYNIMO, and
FOUNDIT.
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

# Service account can read this. The URL gid 705267338 is not a current tab.
# The only IBEX header is IBEX - Imus, column V. Not in the upload list.
PARTNER_APPLICATIONS_ID = "1PYPebwsRPiO8y7ogsMegRpSFmR3E84gGPnJohcjm04o"

# WebHub. Service account can read it. The URL opens Foundever - Cebu City,
# whose column V is Foundever, not IBEX. IBEX site tabs use column V and are
# not in the upload list.
WEBHUB_ID = "1VCTneWcGi78Ce2hQGhYOnB2lUK8Pj5sYCNN30Cr9vqU"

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
