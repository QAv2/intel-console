#!/usr/bin/env python3
"""
WTES Books I-III & Nov. 25, 2026 Master Truth Table Forensic Patch for Intel Console.

Idempotent migration applied to data/intel.db on 2026-12-08.
Audited against:
  - ~/octopus-book/outline/FORENSIC-LEDGER.md (WTES Book I)
  - ~/musk-book/outline/FORENSIC-LEDGER.md (WTES Book II)
  - ~/four-doors-book/outline/FORENSIC-LEDGER.md (WTES Book III)
  - ~/war-for-machine/research/book-prep-audit/00-MASTER-MANIFEST.md (Nov. 25, 2026)

Usage:
  python3 seed/patch_wtes_2026_12.py --dry-run
  python3 seed/patch_wtes_2026_12.py
"""

import argparse
import json
import os
import re
import sqlite3
import sys

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "intel.db")

# =============================================================================
# 1. ENTITY NAME UPDATES
# =============================================================================
ENTITY_NAME_UPDATES = {
    210: "Edwin Feulner",
}

# =============================================================================
# 2. ENTITY METADATA MERGES (always preserves photo_url and existing keys)
# =============================================================================
ENTITY_META_MERGE = {
    # Pack 1 — Deceased & Roles
    19: {"birth_year": 1929, "death_date": "1999-10-29", "status": "deceased"},
    20: {"birth_date": "1922-05-14", "death_date": "1995-08-05", "nationality": "Pakistani", "status": "deceased"},
    25: {"nationality": "American", "status": "alive"},
    201: {"birth_date": "1924-06-12", "death_date": "2018-11-30", "nationality": "American", "status": "deceased"},
    526: {"birth_date": "1939-07-17", "death_date": "2023-09-05", "nationality": "Israeli", "status": "deceased"},
    559: {"birth_date": "1934-02-11", "death_date": "2017-05-29", "nationality": "Panamanian", "status": "deceased"},
    695: {"birth_date": "1950-01-04", "death_date": "2025-01-28", "nationality": "Saudi", "status": "deceased"},
    792: {"birth_date": "1926-10-31", "death_date": "2011-10-29", "nationality": "British", "status": "deceased"},
    883: {"birth_date": "1951-03-23", "death_date": "2000-03-22", "status": "deceased"},
    948: {
        "birth_date": "1974-08-06",
        "nationality": "American",
        "status": "alive",
        "role": "U.S. Attorney General (Aug 2026-present)",
        "prior_role": "Deputy Attorney General (2025-2026); Acting AG (Apr-Aug 2026)",
    },
    952: {"date": "2026-02-09", "location": "Washington, D.C."},
    # Pack 2 — Deceased & Roles
    433: {"birth_date": "1942-12-12", "death_date": "2013-07-20", "nationality": "American", "status": "deceased"},
    434: {"birth_date": "1922-03-25", "death_date": "2014-07-09", "nationality": "American", "status": "deceased"},
    435: {"death_year": 2009, "nationality": "French", "status": "deceased"},
    461: {"death_date": "2019-11-19", "nationality": "American", "status": "deceased"},
    471: {"nationality": "American", "born": "1955-10-28", "role": "Microsoft co-founder; Chair, Gates Foundation", "status": "alive"},
    819: {"status": "alive", "role": "Former WEF President/CEO (2017-Feb 2026)"},
    934: {
        "nationality": "American",
        "born": "1965-11-17",
        "role": "Former United States Attorney General (Feb 2025-Apr 2026)",
        "prior_role": "Attorney General of Florida (2011-2019)",
        "status": "alive",
    },
    938: {"status": "alive"},
    953: {"status": "alive"},
    # Pack 3 — Deceased, Roles & Geopolitics
    206: {"birth_date": "1917-08-18", "death_date": "2006-03-28", "nationality": "American", "status": "deceased"},
    305: {"status": "alive"},
    347: {"founded": 2013, "status": "dissolved (succeeded by Storm-1516 / Doppelganger networks)"},
    356: {"status": "deceased"},
    384: {"birth_date": "1882-06-16", "death_date": "1967-03-05", "nationality": "Iranian", "status": "deceased"},
    499: {"birth_year": 1939, "death_year": 2026, "death_date": "2026-02-28", "nationality": "Iranian", "status": "deceased", "role": "Supreme Leader of Iran (1989-2026)"},
    500: {"birth_year": 1955, "death_year": 2026, "death_date": "2026-02-28", "nationality": "Iranian", "status": "deceased"},
    501: {"death_year": 2026, "death_date": "2026-02-28", "nationality": "Iranian", "status": "deceased", "role": "Commander-in-Chief of the IRGC (June 2025-Feb 2026)"},
    502: {"death_year": 2026, "death_date": "2026-02-28", "nationality": "Iranian", "status": "deceased", "role": "Minister of Defence of Iran (2024-2026)"},
    503: {"death_year": 2026, "death_date": "2026-02-28", "nationality": "Iranian", "status": "deceased", "role": "Chief of Staff of the Iranian Armed Forces (2025-2026)"},
    504: {"status": "alive"},
    558: {"birth_date": "1943-10-07", "status": "alive"},
    560: {"birth_date": "1941-05-31", "nationality": "Cuban-American", "status": "alive"},
    678: {"birth_date": "1952-10-07", "nationality": "Russian", "status": "alive", "role": "President of the Russian Federation (2000-2008, 2012-present)"},
    753: {"status": "alive"},
    876: {"nationality": "French", "birth_date": "1955-01-28", "status": "alive", "legal_status": "convicted (appealing to Court of Cassation)"},
    913: {"status": "detained (federal custody, Brooklyn, NY)"},
    926: {"nationality": "Israeli", "born": "1949-10-21", "status": "alive", "role": "Caretaker Prime Minister of Israel (PM 1996-99, 2009-21, 2022-2026)"},
    935: {"nationality": "South African-American", "born": "1971-06-28", "status": "alive", "role": "CEO of Tesla and SpaceX; owner of X; former Senior Advisor / SGE leading DOGE (Jan-May 2025)"},
    936: {"status": "sunset (July 4, 2026)", "established": "2025-01-20", "authority": "EO 14158 (90 FR 8441)"},
    939: {"nationality": "American", "born": "1983-06-21", "status": "alive", "role": "Chairman & CEO, Skydance (formerly Paramount Skydance)"},
    940: {"status": "alive"},
    944: {"nationality": "American", "born": "1984-03-25", "status": "alive", "role": "Editor-in-Chief, CBS News (Oct 2025-present)"},
    945: {"status": "alive"},
    970: {"status": "alive"},
    972: {"status": "alive"},
    # Pack 4 — Deceased, Roles & Program Meta
    13: {"nationality": "American", "status": "deceased", "death_date": "1989-11-10", "role": "lobbyist"},
    164: {"status": "deceased", "death_date": "2001-09-11"},
    165: {"status": "deceased", "death_date": "2001-09-11"},
    203: {"nationality": "American", "status": "deceased", "birth_date": "1941-01-30", "death_date": "2025-11-03"},
    237: {"status": "deceased", "death_date": "2017-08-02"},
    254: {"status": "deceased", "death_date": "2013-01-31"},
    256: {"role": "physicist / SRI co-director", "years_active": "1972-1995", "status": "deceased", "death_date": "2026-11-16"},
    328: {"status": "deceased", "death_date": "1940-06-21"},
    358: {"nationality": "American", "born": "1940-08-24", "died": "1998-03-20", "status": "deceased", "role": "inventor (water fuel cell)"},
    361: {"nationality": "American", "born": "1947-06-09", "died": "2004-05-14", "status": "deceased", "role": "science writer, cold fusion advocate"},
    373: {"type": "adjudicated fraud / alternative energy lore", "years_active": "1990-1998"},
    385: {"status": "deceased", "death_date": "1971-01-27"},
    393: {"status": "deceased", "death_date": "2004-02-05"},
    448: {"status": "deceased", "death_date": "1959-02-08"},
    529: {"status": "deceased", "death_date": "1969-01-29"},
    530: {"status": "deceased", "death_date": "1991-02-14"},
    531: {"status": "deceased", "death_date": "1988-07-07"},
    532: {"status": "deceased", "death_date": "2007-01-23"},
    533: {"status": "deceased", "death_date": "1963-11-24"},
    534: {"status": "deceased", "death_date": "1967-01-03"},
    535: {"status": "deceased", "death_date": "1974-08-15"},
    536: {"status": "deceased", "death_date": "1967-02-22"},
    537: {"status": "deceased", "death_date": "1964-06-06"},
    538: {"status": "deceased", "death_date": "1992-10-21"},
    539: {"status": "deceased", "death_date": "1977-03-29"},
    540: {"status": "deceased", "death_date": "1993-03-03"},
    541: {"status": "deceased", "death_date": "1987-03-17"},
    542: {"status": "deceased", "death_date": "1975-06-19"},
    543: {"status": "deceased", "death_date": "1965-11-08"},
    552: {"status": "deceased", "death_date": "1968-06-06"},
    554: {"status": "alive"},
    571: {"status": "deceased", "death_date": "1965-10-29"},
    591: {"type": "legislation", "year": 2013, "statute": "P.L. 112-239, §1078"},
    612: {"date": "2018-present"},
    665: {"status": "alive", "birth_year": 1944},
    667: {"status": "deceased", "death_date": "2017-07-28"},
    673: {"type": "commune / investigated group", "founded": 1971},
    757: {"nationality": "American", "status": "alive", "role": "former NRO UAPTF representative & NGA UAP co-lead"},
    760: {"nationality": "American", "status": "alive", "role": "U.S. Senate Minority Leader (D-NY)"},
    1025: {"nationality": "American", "status": "alive", "role": "NASA Administrator (Dec 2025-present)"},
    # Pack 5 — Deceased, Roles & Program Meta
    184: {"role": "Fort Detrick scientist", "years_active": "1943-1953", "born": "1910-07-17", "died": "1953-11-28", "status": "deceased"},
    209: {"born": "1926-03-06", "died": "2026-06-22", "status": "deceased", "role": "Federal Reserve Chairman (1987-2006)"},
    210: {"born": "1941-08-12", "died": "2025-07-18", "status": "deceased", "role": "Heritage Foundation co-founder & president"},
    236: {"years_active": "1978-present", "status": "alive"},
    242: {"role": "military remote viewer / PSI Tech founder", "years_active": "1983-2026", "died": "2026-03-27", "status": "deceased"},
    243: {"role": "Army Medical Corps physician / parapsychologist", "years_active": "1947-1995", "born": "1918-02-19", "died": "1995-01-03", "status": "deceased"},
    257: {"role": "remote viewer", "years_active": "1973-1975", "died": "1975-07-13", "status": "deceased"},
    261: {"born": "1930-02-06", "died": "2017-02-06", "status": "deceased"},
    263: {"born": "1915-10-30", "died": "1995-03-17", "status": "deceased"},
    268: {"type": "consciousness program", "years_active": "1983 (INSCOM assessment); 1974-present (Monroe Institute)"},
    325: {"born": "1891-11-15", "died": "1986-07-26", "status": "deceased"},
    326: {"born": "1895-05-15", "died": "1972-10-08", "status": "deceased"},
    416: {"role": "farmer / seed rights activist", "years_active": "1998-2020", "born": "1931-01-05", "died": "2020-10-13", "status": "deceased"},
    472: {"role": "Former EcoHealth Alliance president", "status": "alive"},
    474: {"status": "deceased"},
    475: {"status": "deceased"},
    476: {"status": "deceased"},
    658: {"date_range": "2012-2015"},
}

# =============================================================================
# 3. FULL ENTITY DESCRIPTION REPLACEMENTS (100% idempotent)
# =============================================================================
ENTITY_FULL_DESC = {
    # --- PACK 1 ---
    1: (
        "Jeffrey Edward Epstein (1953-2019). Financier and convicted sex offender whose network connected "
        "Wall Street, academia, and political figures across multiple countries, and whose alleged intelligence "
        "ties remain unproven in primary records.\n\n"
        "EARLY CAREER: Hired in 1974 to teach calculus and physics at the Dalton School in Manhattan by headmaster "
        "Donald Barr (OSS veteran, father of future AG William Barr) despite lacking a college degree. Joined Bear "
        "Stearns in 1976, recruited by CEO Ace Greenberg, rising to limited partner before departing in 1981 under "
        "unclear circumstances.\n\n"
        "FINANCIAL ENIGMA: Established J. Epstein & Co. with Les Wexner as his only publicly confirmed early major "
        "client. Granted broad power of attorney over Wexner's finances and a $46M Manhattan mansion (9 East 71st St, "
        "transferred for $0 in 1998). Later received $158M-$170M in personal tax and estate-planning fees from Leon "
        "Black (2012-2017).\n\n"
        "INTELLIGENCE CLAIMS & OFFICIAL RECORD: An unverified October 2020 FBI Confidential Human Source (CHS) tip "
        "alleged Epstein was a 'co-opted Mossad agent,' and Epstein maintained extensive post-conviction ties with "
        "former Israeli PM Ehud Barak (investing $3-$3.5M in Barak-cofounded Carbyne per controller Richard Kahn's "
        "March 11, 2026 sworn House Oversight testimony; Axon Enterprise acquired the remaining 89.3% of Carbyne on "
        "February 18, 2026 for $625.0M into Axon 911 per SEC filings). However, DOJ's Office of Professional "
        "Responsibility (Nov. 2020, p. 169 & n.244) found zero documentary or testimonial proof that Epstein was an "
        "intelligence asset or federal informant, and the November 2026 House Oversight Majority Report (pp. 103-105) "
        "confirmed that 0 of 14 witnesses questioned on intelligence ties testified to direct knowledge or suspicion "
        "of formal intelligence affiliation. Separate secondary claims linking Epstein to Robert Maxwell's alleged "
        "PROMIS distribution are unproven in primary records.\n\n"
        "2007 NON-PROSECUTION AGREEMENT: Palm Beach police investigation led to a draft federal indictment, but SDFL "
        "U.S. Attorney Alexander Acosta approved an NPA shielding four named associates and unnamed potential "
        "co-conspirators without notifying victims. A 2019 Daily Beast report alleged Acosta told Trump transition "
        "officials Epstein 'belonged to intelligence'; DOJ OPR explicitly offered Acosta a classified setting, "
        "recorded his unequivocal 'the answer is no,' and Acosta denied making the remark in his September 19, 2025 "
        "unsworn transcribed House Oversight interview (18 U.S.C. § 1001).\n\n"
        "FINANCIAL NETWORK: JPMorgan Chase processed 4,725 suspicious Epstein-linked wires totaling ~$1.1B, filing "
        "SARs years late ($290M survivor class-action settlement + $75M USVI settlement = $365M in 2023). Deutsche "
        "Bank maintained 40+ accounts including Butterfly Trust structures after JPMorgan dropped him ($150M NYDFS "
        "fine July 7, 2020 + $75M May 2023 survivor civil settlement = $225M). Leon Black paid $158M-$170M personally "
        "(not via Apollo Global) for personal tax and estate planning ($62.5M Jan. 2023 USVI civil no-admission "
        "settlement; Bank of America paid $72.5M in March 2026 relating to Black-to-Epstein transfers).\n\n"
        "2019 ARREST AND DEATH: Re-arrested by SDNY July 6, 2019 on federal sex trafficking charges. Found dead in "
        "his MCC New York SHU cell August 10, 2019; NYC Medical Examiner ruled suicide by hanging. DOJ OIG Report "
        "23-085 (June 2023) documented severe BOP negligence—including failure to assign a required cellmate, "
        "catastrophic disk failures on DVR 2 halting recording from July 29, 2019, falsified overnight rounds/counts, "
        "and an unidentified blurry orange figure near his tier at ~10:39 p.m. on August 9—while finding no evidence "
        "contradicting suicide. AG William Barr oversaw DOJ's response and testified under oath before House Oversight "
        "on August 18, 2025.\n\n"
        "PROPERTY EMPIRE: Residences in Manhattan, Palm Beach, Paris, New Mexico (Zorro Ranch), and U.S. Virgin "
        "Islands (Little Saint James, Great Saint James).\n\n"
        "2025-2026 UPDATE: Congress enacted the Epstein Files Transparency Act (H.R. 4405, Pub. L. 119-38) on "
        "November 19, 2025. DOJ missed the 30-day statutory deadline, releasing ~3.5 million of ~6 million collected "
        "pages in phased tranches starting December 19, 2025 ('Epstein Library'), asserting common-law privileges "
        "over ~200,000 files in its February 14, 2026 Section 3 report while claiming zero classified withholdings. "
        "On November 18, 2026, House Oversight Ranking Member Rep. Robert Garcia issued a Federal Records Act "
        "preservation demand to AG Todd Blanche (deadline December 2, 2026)."
    ),
    3: (
        "Ian Robert Maxwell (born Jan Ludvik Hoch, 1923-1991). British media proprietor, Labour MP (1964-1970), "
        "founder of Pergamon Press (1951), and owner of Mirror Group Newspapers (1984-1991); post-mortem "
        "investigations revealed he looted ~£440 million from Mirror Group pension funds. Multiple investigative "
        "accounts (Gordon Thomas, Seymour Hersh, John Preston) report ties to MI6, Mossad, and the KGB, and "
        "declassified FBI Vault files (Parts 01-08) document counterintelligence interest from 1953 to 1989. Claims "
        "that Maxwell distributed backdoored PROMIS software for Israeli intelligence rest largely on heavily "
        "impeached witness Ari Ben-Menashe and secondary reporting: House Report 102-857 (1992) and Senate Print "
        "102-140 (1992) contain zero references to Maxwell, the 1993 Bua Report and 1994 DOJ review rejected the "
        "covert PROMIS conspiracy allegations, and unredacted 2017 FBI Vault records (AQ 105C-3262, Part 06) refuted "
        "the Sandia Labs-PROMIS inference (showing the June 1984 Sandia counterintelligence inquiry concerned "
        "Pergamon acquiring Berkeley database broker Information On Demand, whose client was Moscow's Lenin State "
        "Library). Died November 5, 1991 off his yacht Lady Ghislaine (ruled heart attack and accidental drowning by "
        "Spanish authorities); buried on the Mount of Olives in Jerusalem with serving and former Israeli "
        "intelligence officials attending."
    ),
    5: (
        "Former Prime Minister of Israel (1999-2001), Defense Minister, and IDF Chief of Staff. Maintained an "
        "extensive post-conviction relationship with Jeffrey Epstein documented across 2026 House Oversight "
        "transcripts (Groff, Indyke, Black, Staley, Kahn) and listed in DOJ's February 14, 2026 EFTA Section 3 "
        "Politically Exposed Persons report—including dozens of Manhattan visits, stays with his wife Nili at "
        "Epstein-linked 301 E. 66th St., and Apollo consultancy introductions. An FBI report cited in Les Wexner's "
        "February 18, 2026 sworn deposition stated the Wexner Foundation transferred at least $2.3 million to Barak "
        "(2004-2006).\n\n"
        "CARBYNE / AXON: Co-founded Israeli 911 emergency-communications firm Carbyne. Epstein's controller Richard "
        "Kahn testified under oath (March 11, 2026) that Epstein invested $3-$3.5 million in Carbyne via/with Barak. "
        "On February 18, 2026, Axon Enterprise acquired the remaining 89.3% of Carbyne Ltd. for $625.0 million into "
        "Axon 911 (SEC Forms 8-K/10-K/10-Q).\n\n"
        "LEGAL STATUS: Barak was not interviewed by the House Oversight Committee, has never been criminally charged "
        "in connection with Epstein, and denies any wrongdoing; Virginia Giuffre's 2016 civil-deposition allegation "
        "naming Barak has never been adjudicated by a court."
    ),
    8: (
        "William Pelham Barr (b. May 23, 1950). U.S. Attorney General under George H.W. Bush (1991-1993) and Donald "
        "Trump (2019-2020); previously CIA analyst (1973-1977), Assistant Attorney General for the Office of Legal "
        "Counsel (1989-1990), Deputy Attorney General (May 26, 1990 - Nov. 26, 1991), and Acting Attorney General "
        "(Aug. 16 - Nov. 26, 1991).\n\n"
        "FAMILY CONNECTION TO DALTON: Father Donald Barr (OSS veteran; author of the 1973 sci-fi novel 'Space "
        "Relations') was headmaster of Manhattan's Dalton School when 20-year-old Jeffrey Epstein was hired to teach "
        "in 1974 despite lacking a college degree.\n\n"
        "BUSH 41 DOJ TENURE (1989-1993): Serving as Deputy Attorney General on August 10, 1991 (the date of Danny "
        "Casolaro's death) and becoming Acting AG six days later, Barr declined requests for an independent counsel "
        "in the INSLAW/PROMIS affair and instead appointed retired Judge Nicholas J. Bua as internal DOJ Special "
        "Counsel on November 7, 1991 (Bua's March 1993 report cleared DOJ; House Report 102-857 and INSLAW counsel "
        "Elliot Richardson criticized DOJ's handling). During his tenure as AG (confirmed Nov. 26, 1991), the Senate "
        "Foreign Relations Committee's BCCI report (S. Prt. 102-140) criticized DOJ's pace on BCCI prosecutions. In "
        "December 1992, Barr advised President George H.W. Bush in favor of the December 24, 1992 Iran-Contra pardons "
        "for six officials (Caspar Weinberger, Duane Clarridge, Elliott Abrams, Robert McFarlane, Clair George, and "
        "Alan Fiers).\n\n"
        "TRUMP DOJ TENURE (2019-2020) & 2025 DEPOSITION: Confirmed as Attorney General February 14, 2019; was AG when "
        "Jeffrey Epstein died at MCC New York on August 10, 2019. Barr condemned 'serious irregularities' at BOP and "
        "backed the official suicide determination; DOJ OIG Report 23-085 (June 2023) later documented severe BOP "
        "negligence, a missing cellmate, falsified rounds, malfunctioning DVR recording, and an unidentified orange "
        "figure on the SHU corridor while reaffirming suicide. On August 18, 2025, Barr testified under oath in a "
        "House Oversight Committee deposition regarding DOJ's handling of the Epstein prosecution and MCC death."
    ),
    13: (
        "Washington, D.C. lobbyist who ran bugged apartments and arranged unauthorized late-night White House tours "
        "in 1989 with adult male escorts (not minors, per 1989 Washington Times reporting and federal inquiries into "
        "Henry Vinson's escort service and credit-card fraud). Boasted of CIA connections and predicted his death; "
        "found dead in a Boston hotel room on November 10, 1989, ruled suicide."
    ),
    21: (
        "Clark McAdams Clifford (1906-1998). Senior Washington attorney, presidential advisor, and U.S. Secretary of "
        "Defense (1968-1969). Served as chairman of First American Bankshares following its illegal secret takeover "
        "by BCCI via nominee fronts brokered with Jackson Stephens (documented in Senate Print 102-140, Dec. 1992). "
        "Indicted in July 1992 alongside law partner and First American president Robert A. Altman on New York state "
        "and federal fraud charges. New York criminal charges against Clifford were dismissed in 1993 due to failing "
        "health; Altman was acquitted on all remaining New York criminal counts on August 14, 1993. On February 3, "
        "1998, Clifford and Altman settled Federal Reserve civil proceedings (and related civil litigation, see First "
        "American Corp. v. Al-Nahyan, 17 F. Supp. 2d 10 [D.D.C. 1998]) without admitting the allegations."
    ),
    25: (
        "William A. 'Bill' Hamilton. Founder and president of INSLAW, Inc. (with wife Nancy Burke Hamilton), "
        "developer of the Prosecutor's Management Information System (PROMIS). In 1986-1988 bankruptcy litigation, "
        "Bankruptcy Judge George F. Bason Jr. ruled DOJ converted INSLAW's privately financed Enhanced PROMIS through "
        "'trickery, fraud and deceit' (83 B.R. 89, 1988), affirmed by U.S. District Judge William B. Bryant (113 B.R. "
        "802, 1989). In 1991, the D.C. Circuit vacated those judgments strictly on jurisdictional grounds without "
        "adjudicating the merits (932 F.2d 1467). House Report 102-857 (Sept. 10, 1992) cited strong evidence of DOJ "
        "misconduct and missing subpoenaed records, while DOJ Special Counsel Judge Nicholas J. Bua (Mar. 1993) and a "
        "DOJ review (Sept. 27, 1994) rejected criminal-conspiracy and foreign-intelligence distribution claims "
        "(rebutted by INSLAW counsel Elliot L. Richardson in 1993-1995). Following a Senate Congressional Reference "
        "(No. 95-338X), the U.S. Court of Federal Claims ruled against INSLAW on equitable merits (39 Fed. Cl. 307, "
        "1997; Review Panel aff'd, 40 Fed. Cl. 843, 1998)."
    ),
    26: (
        "Joseph Daniel 'Danny' Casolaro (1947-1991). Freelance journalist investigating the INSLAW/PROMIS dispute and "
        "a broader alleged network he termed 'The Octopus.' Found dead August 10, 1991 in Room 517 of the Sheraton Inn "
        "in Martinsburg, West Virginia. Officially ruled suicide by exsanguination across local authorities, the West "
        "Virginia Medical Examiner, Special Counsel Nicholas Bua (1993), and the DOJ Criminal Division review (1994), "
        "which cited severe financial distress and book-deal rejection. House Report 102-857 (§IV.C.1) documented scene "
        "and procedural anomalies—including 10-12 deep wrist cuts, rapid embalming prior to family notification, "
        "missing black briefcase/notes, and a pre-trip warning to brother Tony Casolaro—without establishing homicide. "
        "Subsequent House, Bua, and DOJ reviews heavily discredited key source Michael Riconosciuto's claims "
        "(including any PROMIS link to former Sen. John Tower's April 5, 1991 ASA Flight 2311 crash, which NTSB "
        "AAR-92/03 attributed to a defective Hamilton Standard propeller control unit)."
    ),
    29: (
        "National Security Advisor under President Ronald Reagan (1985-1986). Convicted in April 1990 of five "
        "felonies in the Iran-Contra affair; his convictions were vacated on appeal in November 1991 (United States "
        "v. Poindexter, 951 F.2d 369) due to witnesses' exposure to his immunized congressional testimony. Later "
        "directed DARPA's Total Information Awareness program (2002-2003)."
    ),
    30: (
        "Apollo Global Management co-founder and former Chairman/CEO (resigned 2021). Paid Jeffrey Epstein $158 "
        "million to $170 million personally (not through Apollo) for tax, trust, and estate-planning services "
        "starting after Epstein's 2008 conviction (Dechert LLP's 2021 review and 2023 Senate Finance findings "
        "documented $158 million; the Senate Finance Committee's Nov. 2025 JPMorgan/Treasury-record review documented "
        "approximately $170 million; reconciled in the Nov. 2026 House Oversight Majority Report).\n\n"
        "In January 2023, Black entered a $62.5 million civil settlement with the U.S. Virgin Islands without "
        "admitting wrongdoing; he has never been criminally charged. On June 4, 2026, Senate Finance Ranking Member "
        "Ron Wyden referred his four-year investigation into Black's payments to the House Oversight Committee. On "
        "June 26, 2026, Black sat for a voluntary unsworn transcribed interview before House Oversight (subject to "
        "18 U.S.C. § 1001), acknowledging regret over the relationship while denying any knowledge of or participation "
        "in Epstein's abuse. Separately, Bank of America settled a $72.5 million Epstein survivor lawsuit in March "
        "2026 relating to Black-to-Epstein transfers."
    ),
    37: (
        "Robert Alexander Acosta (b. 1969). U.S. Attorney for the Southern District of Florida (2005-2009) and U.S. "
        "Secretary of Labor (2017-2019).\n\n"
        "As U.S. Attorney, Acosta oversaw the 2007 Non-Prosecution Agreement (NPA) with Jeffrey Epstein, allowing "
        "Epstein to plead guilty to state solicitation charges, serve 13 months in county jail with work-release "
        "privileges, and register as a sex offender while shielding unnamed potential co-conspirators from federal "
        "prosecution. Victims were not notified before the deal was signed (ruled a Crime Victims' Rights Act "
        "violation by U.S. District Judge Kenneth Marra in 2019, though reversed by the 11th Circuit panel in 2020 "
        "and en banc in 2021 in In re Wild on the ground that pre-charge deals do not trigger CVRA rights).\n\n"
        "A November 2020 DOJ Office of Professional Responsibility (OPR) review concluded Acosta exercised 'poor "
        "judgment' without committing formal professional misconduct, while noting a permanent EOUSA Outlook "
        "migration gap erased Acosta's inbox from May 26, 2007 to April 2, 2008. On the intelligence rumor reported "
        "by the Daily Beast in 2019—that Acosta told Trump transition officials Epstein 'belonged to intelligence'—"
        "DOJ OPR (p. 169 & n.244) explicitly offered Acosta a classified setting, recorded his unequivocal 'the "
        "answer is no,' and found zero documentary or testimonial evidence that Epstein was an intelligence asset or "
        "federal informant. In a voluntary unsworn transcribed interview before the House Oversight Committee on "
        "September 19, 2025 (subject to 18 U.S.C. § 1001), Acosta again denied making the 'belonged to intelligence' "
        "remark. The November 2026 House Oversight Majority Report confirmed that 0 of 14 witnesses questioned on "
        "intelligence ties testified to direct knowledge or suspicion of formal intelligence affiliation.\n\n"
        "Acosta resigned as Secretary of Labor in July 2019 following Epstein's SDNY arrest."
    ),
    54: (
        "Bank of Credit and Commerce International (1972-1991). International criminal banking enterprise extensively "
        "documented in Senate Foreign Relations Committee Report S. Prt. 102-140 ('The BCCI Affair,' Dec. 1992, "
        "Kerry-Brown). Utilized by the CIA and foreign intelligence services; illegally acquired First American "
        "Bankshares via nominee fronts brokered with Jackson Stephens, Clark Clifford, and Robert Altman (Altman was "
        "acquitted on all remaining NY criminal counts Aug. 14, 1993; Clifford's charges were dismissed for health; "
        "both settled Fed civil proceedings Feb. 3, 1998 without admitting allegations, 17 F. Supp. 2d 10). Shut down "
        "globally July 5, 1991. Note: S. Prt. 102-140 contains zero references to INSLAW, PROMIS, Systematics, or "
        "Robert Maxwell."
    ),
    63: (
        "Arkansas financial data-processing firm owned by Stephens Inc. (later acquired by Alltel). Alleged in Elliot "
        "L. Richardson's February 7, 1995 submission to Independent Counsel Kenneth Starr (citing anonymous "
        "intelligence sources) to have been used by the NSA to implant modified PROMIS software in global banks; this "
        "claim is uncorroborated in primary declassified records and Senate Print 102-140 ('The BCCI Affair') "
        "contains zero references to Systematics or PROMIS."
    ),
    67: (
        "Israeli cloud-native Next Generation 911 emergency call-handling software company co-founded by former "
        "Israeli PM Ehud Barak, with former Unit 8200 director Pinhas Buchris and venture investor Nicole Junkermann "
        "serving on its board. In sworn House Oversight testimony on March 11, 2026, Jeffrey Epstein's longtime "
        "controller Richard Kahn testified that Epstein invested $3-$3.5 million in Carbyne over time via/with "
        "Barak. On February 18, 2026, public-safety tech firm Axon Enterprise, Inc. closed its acquisition of the "
        "remaining 89.3% of Carbyne Ltd. (having previously held 10.7% valued at $67.5M) for a base purchase price "
        "of $625.0 million ($551.7M net cash), integrating Carbyne into Axon 911 (Axon SEC Forms 8-K, 10-K, 10-Q)."
    ),
    68: (
        "Les Wexner's philanthropic vehicle; Jeffrey Epstein served as a trustee until ~2007. An FBI report cited "
        "during Wexner's February 18, 2026 sworn House Oversight deposition stated the Wexner Foundation transferred "
        "at least $2.3 million to former Israeli PM Ehud Barak (2004-2006); Wexner testified under oath he was "
        "'shocked' by the transfer."
    ),
    89: (
        "U.S. Department of Justice. Subject of the INSLAW/PROMIS litigation (Bankruptcy Court finding of conversion "
        "by 'trickery, fraud and deceit,' 83 B.R. 89 / 113 B.R. 802, vacated on jurisdictional grounds in 932 F.2d "
        "1467 [1991]; House Report 102-857 [1992]; cleared by Special Counsel Nicholas Bua [1993] and DOJ review "
        "[1994]; equitable relief denied in 39 Fed. Cl. 307 / 40 Fed. Cl. 843 [1997-1998]), the 2007 Epstein "
        "Non-Prosecution Agreement (reviewed by DOJ OPR, Nov. 2020), and criticism in Senate Print 102-140 (1992) "
        "over slow handling of BCCI.\n\n"
        "2025-2026 update: In July 2025, DOJ and FBI issued a two-page unsigned memo finding no Epstein 'client list' "
        "or evidence of blackmail and reaffirming suicide, provoking bipartisan backlash. Congress enacted the "
        "Epstein Files Transparency Act (H.R. 4405, Pub. L. 119-38) on November 19, 2025, mandating searchable "
        "release within 30 days. DOJ missed the deadline, releasing ~3.5 million of ~6 million pages in phased "
        "tranches beginning December 19, 2025 (revealing a prior DEA probe, Operation Chain Reaction, and exposing "
        "victim PII). In a February 14, 2026 Section 3 report signed by AG Pam Bondi and DAG Todd Blanche, DOJ "
        "asserted common-law deliberative-process, work-product, and attorney-client privileges while claiming zero "
        "classified withholdings. Congressional review was restricted to four annex computers and included DOJ "
        "logging of Rep. Pramila Jayapal's searches. Following Bondi's April 2, 2026 firing, Blanche became Acting AG "
        "and was confirmed as Attorney General August 8, 2026 (50-49); on November 18, 2026, House Oversight Ranking "
        "Member Rep. Robert Garcia issued a Federal Records Act preservation demand (deadline Dec. 2, 2026) regarding "
        "EFTA compliance and Ghislaine Maxwell's FPC Bryan transfer. DOJ also prosecuted Nicolás Maduro following his "
        "January 3, 2026 capture."
    ),
    91: (
        "Prosecutor's Management Information System (PROMIS), case-management software developed by INSLAW, Inc. "
        "Subject of decades-long dispute with the U.S. Department of Justice. Bankruptcy Judge George F. Bason Jr. "
        "found DOJ converted Enhanced PROMIS via 'trickery, fraud and deceit' (83 B.R. 89, 1988; aff'd 113 B.R. 802, "
        "1989), but the D.C. Circuit vacated those rulings on jurisdictional grounds without deciding the merits "
        "(932 F.2d 1467, 1991). House Report 102-857 (Sept. 10, 1992) cited DOJ improprieties and missing records "
        "and urged further investigation; DOJ Special Counsel Judge Nicholas J. Bua (Mar. 1993) and a DOJ review "
        "(Sept. 27, 1994) cleared DOJ of criminal conspiracy, and the U.S. Court of Federal Claims denied INSLAW "
        "legal or equitable relief on Congressional Reference (39 Fed. Cl. 307, 1997; 40 Fed. Cl. 843, 1998). "
        "Allegations that DOJ/Earl Brian conspired with Israeli intelligence (LAKAM/Mossad) and Robert Maxwell to "
        "backdoor and sell PROMIS abroad remain disputed and unproven in primary records, relying heavily on "
        "impeached witnesses (Ari Ben-Menashe, Michael Riconosciuto); House Report 102-857 and Senate Print 102-140 "
        "(BCCI) contain zero references to Maxwell, S. Prt. 102-140 contains zero references to "
        "INSLAW/PROMIS/Systematics, and unredacted 2017 FBI Vault Part 06 (AQ 105C-3262) refuted the Sandia-Maxwell "
        "PROMIS inference (actual subject: Pergamon acquiring Berkeley database broker Information On Demand, whose "
        "client was Moscow's Lenin State Library)."
    ),
    100: (
        "2007 Southern District of Florida Non-Prosecution Agreement between U.S. Attorney Alexander Acosta's office "
        "and Jeffrey Epstein. Allowed Epstein to plead guilty to state charges, serve 13 months in Palm Beach County "
        "custody with work release, and shield four named associates (Sarah Kellen, Nadia Marcinkova, Adriana Ross, "
        "Lesley Groff) plus unnamed potential co-conspirators from federal prosecution, without notifying victims "
        "under the CVRA. DOJ OPR (Nov. 2020) found Acosta exercised 'poor judgment' without formal misconduct and—"
        "after offering Acosta a classified setting (p. 169)—recorded his 'the answer is no' and found zero evidence "
        "Epstein was an intelligence asset or federal informant. Acosta denied the reported 'belonged to intelligence' "
        "remark in his Sept. 19, 2025 unsworn 18 U.S.C. § 1001 House Oversight interview; the Nov. 2026 House "
        "Oversight Majority Report recorded 0 of 14 witnesses testified to direct knowledge or suspicion of "
        "intelligence affiliation."
    ),
    102: (
        "Jeffrey Epstein was found unresponsive in his Special Housing Unit cell at MCC New York at ~6:30 a.m. on "
        "August 10, 2019, and pronounced dead; the NYC Medical Examiner ruled the death a suicide by hanging. DOJ OIG "
        "Report 23-085 (June 2023) documented severe BOP negligence—including failure to assign a required cellmate, "
        "catastrophic hard-drive failures on DVR 2 halting recording from July 29, 2019 (10 days before discovery), "
        "unmonitored phone access, and falsified overnight rounds/counts by correctional officers Tova Noel and "
        "Michael Thomas—while finding no evidence contradicting suicide. Investigated further in AG William P. Barr's "
        "August 18, 2025 sworn House Oversight deposition and Tova Noel's May 18, 2026 voluntary unsworn transcribed "
        "interview (18 U.S.C. § 1001). Surveillance footage released in July 2025 (and file EFTA00141686) showed a "
        "blurry unidentified orange figure moving up stairs toward Epstein's tier at ~10:39-10:40 p.m. on August 9 "
        "(attributed by OIG to a CO carrying linens; disputed by outside video analysts); foul play remains unproven."
    ),
    103: (
        "Freelance journalist Danny Casolaro was found dead August 10, 1991 in Room 517 of the Sheraton Inn in "
        "Martinsburg, West Virginia while investigating the INSLAW/PROMIS affair ('The Octopus'). Officially ruled "
        "suicide by exsanguination across local authorities, the West Virginia Medical Examiner, Special Counsel "
        "Nicholas Bua (1993), and the DOJ Criminal Division review (1994), which cited financial distress and book "
        "rejection. House Report 102-857 (§IV.C.1) documented scene anomalies—including 10-12 deep wrist cuts, rapid "
        "embalming before family notification, missing black briefcase/notes, and a pre-trip warning to his brother—"
        "without establishing homicide. Reviews heavily discredited key source Michael Riconosciuto (and NTSB "
        "AAR-92/03 attributed Sen. John Tower's April 5, 1991 ASA Flight 2311 crash to a defective Hamilton Standard "
        "propeller control unit)."
    ),
    104: (
        "Robert Maxwell was found dead in the Atlantic off the Canary Islands near his yacht Lady Ghislaine on "
        "November 5, 1991, amid the imminent collapse of his debt-ridden media empire and ~£440 million Mirror Group "
        "pension-fund looting. Spanish authorities ruled death resulted from a heart attack combined with accidental "
        "drowning. Buried on the Mount of Olives in Jerusalem with serving and former Israeli intelligence officials "
        "attending. Secondary accounts have speculated about intelligence links, though Senate Print 102-140 (BCCI) "
        "and House Report 102-857 (INSLAW) contain zero references to Maxwell."
    ),
    184: (
        "American bacteriologist and biological weapons researcher in the U.S. Army Special Operations Division at "
        "Fort Detrick (1910-1953). Worked on aerosol delivery of biological agents. Fell to his death from Room 1018A "
        "(10th floor) of the Hotel Statler in New York City on November 28, 1953, nine days after being covertly "
        "dosed with LSD by CIA officer Sidney Gottlieb. Initially ruled suicide; following a 1994 exhumation by "
        "forensic pathologist James Starrs noting cranial trauma, the NYC Medical Examiner amended the manner of "
        "death to undetermined/'unknown' (not officially reclassified as homicide), and the Manhattan DA closed its "
        "inquiry in 2002 without charges. Olson's family received a presidential apology from Gerald Ford (July 1975) "
        "and a $750,000 congressional settlement under Private Law 94-126 (October 1976)."
    ),
    203: (
        "Vice President under George W. Bush (2001-2009), Secretary of Defense under George H.W. Bush (1989-1993), "
        "and former CEO of Halliburton (1995-2000). Bohemian Club member and key architect of the 2003 Iraq War. "
        "Died November 3, 2025, aged 84."
    ),
    250: (
        "CIA's initial evaluation of remote viewing at SRI International (1973-1976); codename SCANATE stood for "
        "'Scan by Coordinate.' Ingo Swann and Pat Price were primary subjects. Declassified SRI/CIA summaries record "
        "Price's coordinate session on a Soviet facility at Semipalatinsk, which prompted expanded funding, though "
        "independent accuracy vs. cuing remains disputed (credible tier for operational hit claims)."
    ),
    258: (
        "U.S. Army Chief Warrant Officer (ret. 1984). 'Remote Viewer #001' in Army INSCOM's Grill Flame / Center Lane "
        "unit and subsequently a civilian SRI/SAIC contractor through Stargate's 1995 termination. Awarded the Legion "
        "of Merit in 1984; while the award is documented, the full military citation text is not authenticated "
        "verbatim in public databases and specific operational remote viewing claims remain at the credible tier."
    ),
    267: (
        "Umbrella name for U.S. government remote viewing programs (1972-1995), spanning SCANATE, GONDOLA WISH, Grill "
        "Flame, Center Lane, Sun Streak, and Star Gate. CIA-initiated at SRI, later managed by Army INSCOM and DIA. "
        "Initial declassification occurred in 1995, with ~89,000 pages (~12,000 files) released online via CIA CREST "
        "in 2017. In the 1995 AIR review, statistician Jessica Utts found statistically significant effects, while "
        "skeptic Ray Hyman raised methodological and replication critiques and AIR concluded remote viewing lacked "
        "proven operational utility."
    ),
    268: (
        "U.S. Army Intelligence and Security Command (INSCOM) assessment of Monroe Institute's Hemi-Sync audio "
        "techniques for altered states of consciousness. Authored by Lt. Col. Wayne M. McDonnell on June 9, 1983 "
        "('Analysis and Assessment of Gateway Process,' CIA-RDP96-00788R001700210016-5), the report framed "
        "consciousness via a holographic universe model and was declassified in CIA's CREST archive in 2003 without "
        "Page 25. After going viral in 2021, Page 25 — completing §34 ('Belief System Considerations') and containing "
        "§35 ('Left Brain Limitations') and §36 ('Self Knowledge') — was recovered in April 2021 via the Monroe "
        "Institute and VICE (not released or authenticated by the CIA; held at credible tier)."
    ),
    270: (
        "Lt. Col. Wayne M. McDonnell's classified U.S. Army INSCOM report, 'Analysis and Assessment of Gateway "
        "Process' (June 9, 1983; CIA-RDP96-00788R001700210016-5), analyzing Monroe Institute Hemi-Sync techniques "
        "through a holographic universe and consciousness-as-energy-system framework. Declassified in CIA's CREST "
        "archive in 2003 missing Page 25. After going viral in 2021, Page 25 — completing §34 and containing §35 "
        "('Left Brain Limitations') and §36 ('Self Knowledge') — was recovered in April 2021 via the Monroe Institute "
        "and VICE (not a CIA FOIA release; unauthenticated by the CIA, held at credible tier)."
    ),
    358: (
        "American inventor who claimed his 'water fuel cell' (US Patent 4,936,961, 1990) could split water into "
        "hydrogen and oxygen using far less energy than conventional electrolysis. In September 1996, Fayette County "
        "Common Pleas Court (Case No. CVH19930292, Judge William Corzine III) found Meyer liable for 'gross and "
        "egregious fraud' in an investor civil suit after court-appointed experts found his device was conventional "
        "electrolysis violating conservation of energy. Meyer died March 20, 1998, aged 57, at a Cracker Barrel "
        "restaurant in Grove City, Ohio; the Franklin County coroner ruled the cause a cerebral aneurysm (consistent "
        "with documented high blood pressure). His brother and supporters alleged poisoning, though authorities found "
        "no evidence of foul play and no independent lab ever replicated over-unity results."
    ),
    361: (
        "American science writer, MIT alumnus (ScD), and prominent cold fusion advocate. Former chief science writer "
        "at the MIT News Office who resigned in 1991 alleging baseline-shift data manipulation in MIT's 1989 cold "
        "fusion calorimetry paper ('Fire from Ice,' 1991; founder of Infinite Energy magazine, 1995). Mallove was "
        "murdered May 14, 2004, at a rental property he owned in Norwich, Connecticut, in a solved landlord-tenant "
        "eviction retaliation — NOT an energy-suppression hit: he had recently evicted tenants Roy and Patricia "
        "Anderson for unpaid rent. Patricia Anderson's son Chad Schaffer (pled guilty to manslaughter, 16-year "
        "sentence, 2012) and Mozelle Brown (convicted of murder, 58-year sentence, 2014-2015), with Schaffer's "
        "girlfriend Candace Foster pleading guilty to hindering prosecution/tampering and testifying for the state, "
        "beat Mallove to death and staged a robbery. No evidence connects his murder to his cold fusion advocacy."
    ),
    373: (
        "Stanley Meyer's claimed water-splitting fuel cell (US Patent 4,936,961, 1990; patent grant does not verify "
        "physical feasibility). In September 1996, Fayette County Common Pleas Court (Case No. CVH19930292) found "
        "Meyer liable for 'gross and egregious fraud' against investors after expert inspection showed only "
        "conventional electrolysis. Meyer died March 20, 1998, aged 57, in Grove City, Ohio; the Franklin County "
        "coroner ruled a cerebral aneurysm. Supporters alleged poisoning, but no evidence of foul play was "
        "established and no lab ever replicated the claimed over-unity effect."
    ),
    501: (
        "Major General and 7th Commander-in-Chief of the Islamic Revolutionary Guard Corps (appointed June 13, 2025, "
        "succeeding Hossein Salami; previously Commander of IRGC Ground Forces, 2009-2025). Killed in the US/Israeli "
        "strikes on February 28, 2026, during Operation Epic Fury."
    ),
    521: (
        "Ari Ben-Menashe (born 1951, Tehran, Iran). Former Israeli military intelligence (Aman) officer (1977-1987; "
        "verified via Israeli personnel records at his 1990 SDNY trial where he was acquitted of illegal arms-dealing "
        "charges). Author of 'Profits of War' (1992) and later Montreal-based lobbyist.\n\n"
        "CREDIBILITY & IMPEACHMENT RECORD: Both DOJ Special Counsel Judge Nicholas J. Bua (March 1993) and the DOJ "
        "Criminal Division's September 27, 1994 review heavily impeached Ben-Menashe's reliability, citing major "
        "contradictions and lack of corroboration; Congressional October Surprise investigators similarly rejected "
        "his key claims. Accordingly, his uncorroborated single-source testimony cannot establish documented fact and "
        "requires independent primary verification.\n\n"
        "ALLEGATIONS ON MAXWELL, PROMIS & EPSTEIN: Ben-Menashe is a primary source for claims that Robert Maxwell "
        "distributed backdoored PROMIS software for Israeli intelligence and that Ghislaine Maxwell introduced "
        "Jeffrey Epstein to Israeli intelligence as a blackmail operation. Neither claim is established in primary "
        "government records: House Report 102-857 has zero references to Maxwell, unredacted 2017 FBI Vault Part 06 "
        "(AQ 105C-3262) refuted the Sandia-PROMIS inference, and both DOJ OPR (Nov. 2020) and the November 2026 House "
        "Oversight Majority Report found zero primary evidence that Epstein or Ghislaine Maxwell worked as formal "
        "intelligence assets."
    ),
    591: (
        "Section 1078 of the FY2013 National Defense Authorization Act (P.L. 112-239, signed into law January 2, "
        "2013; effective July 2, 2013 — incorporating concepts from unenacted H.R. 5736). Amended the Smith-Mundt Act "
        "of 1948 to lift the ban on domestic dissemination of State Department and Broadcasting Board of Governors "
        "(later USAGM: VOA, RFE/RL) foreign-audience materials upon request and reimbursement, while explicitly "
        "retaining the statutory firewall: 'No funds authorized to be appropriated to the Department of State or the "
        "Broadcasting Board of Governors shall be used to influence public opinion in the United States.' Critics "
        "argue that once state media enters domestic distribution channels, the firewall is difficult to enforce."
    ),
    594: (
        "Series of internal Twitter communications released beginning December 2, 2022 after Elon Musk acquired the "
        "company, published by journalists Matt Taibbi, Michael Shellenberger, Bari Weiss, Lee Fang, and David Zweig. "
        "Documented regular FBI-Twitter outreach flagging accounts/posts (alongside $3.4 million in FBI payments that "
        "were statutorily mandated cost reimbursements under 18 U.S.C. § 2706 for processing lawful legal process), "
        "DHS/CISA and State Department GEC content-flagging channels, and internal Twitter visibility filtering "
        "(including Bari Weiss's Dec. 8, 2022 Part 2 disclosure that Twitter staff internally placed Stanford "
        "professor Dr. Jay Bhattacharya on a 'Trends Blacklist'). The House Judiciary Select Subcommittee on the "
        "Weaponization of the Federal Government documented White House and agency moderation outreach in its May 1, "
        "2024 interim report and Dec. 2024 final report (its finding that the Stanford Internet Observatory's Election "
        "Integrity Partnership served to circumvent First Amendment limits was disputed by SIO and CISA; SIO was "
        "dismantled/restructured in June 2024).\n\n"
        "Legal & 2025-2026 update: On June 26, 2024, the U.S. Supreme Court ruled 6-3 in Murthy v. Missouri (603 U.S. "
        "43) that plaintiffs lacked Article III standing to trace platform moderation decisions directly to "
        "government coercion. Following remand and Trump's Jan. 20, 2025 anti-censorship executive order, the federal "
        "government and plaintiff states reached a March 2026 federal consent decree barring designated agencies "
        "(including CISA, CDC, and the Surgeon General's office) from using coercive threats to compel platform "
        "censorship. Downstream media/institutional shifts included Dr. Jay Bhattacharya's confirmation as NIH "
        "Director (March 2025) and Bari Weiss's appointment as Editor-in-Chief of CBS News (October 2025)."
    ),
    612: (
        "The Department of Defense has failed every comprehensive department-wide financial audit since mandatory "
        "annual audits began in FY2018, logging its 9th consecutive failed audit (disclaimer of opinion) in November "
        "2026 (FY2026) covering more than $4.8 trillion in assets. In FY2026, 14 of 25 standalone sub-entities "
        "achieved clean opinions ahead of Congress's statutory FY2028 clean-audit deadline. Earlier, on September 10, "
        "2001, Secretary Donald Rumsfeld noted $2.3 trillion in unsupported accounting adjustments documented in a "
        "FY1999 DoD OIG report (D-2000-179)."
    ),
    673: (
        "Washington, D.C.-based communal group led by Marion David Pettie. In February 1987, two members were "
        "arrested in Tallahassee, FL with six unkempt children (charges were later dropped). A 1987 U.S. Customs memo "
        "noted a source claimed the inquiry had become 'a CIA internal matter' and documented tangential links (e.g., "
        "Pettie's wife had worked for a CIA-affiliated firm/Air America ties). A late-1993 DOJ and FBI review found "
        "no substantiated evidence of an intelligence-run child-trafficking ring or criminal cover-up, and the CIA "
        "denied any operational link. The October 2019 FBI Vault FOIA release (324 pages) made the 1987 Customs memos "
        "and 1993 review public without confirming CIA operational direction of the group."
    ),
    678: (
        "Vladimir Vladimirovich Putin (born October 7, 1952). President of the Russian Federation (2000-2008, "
        "2012-present), Prime Minister (1999-2000, 2008-2012), and former KGB lieutenant colonel stationed in Dresden "
        "(1975-1991). Deputy Mayor of St. Petersburg under Anatoly Sobchak (1991-1996); investigative accounts "
        "(Karen Dawisha; Catherine Belton, subject to 2021-2022 UK libel settlement clarifications separating Roman "
        "Abramovich's Chelsea/Sibneft claim) describe credible-tier ties to the Tambov and Malyshev criminal groups "
        "during St. Petersburg port/export licensing. Appointed FSB Director (July 1998), Prime Minister (August "
        "1999), and Acting President (December 1999); while the September 1999 Ryazan FSB sack-placement incident is "
        "documented (later called a training exercise), allegations of FSB involvement in the earlier September 1999 "
        "apartment bombings remain contested.\n\n"
        "Statutory Inquiries, International Courts & Sanctions: The UK Litvinenko Inquiry (2016, Sir Robert Owen) "
        "concluded the FSB polonium assassination of Alexander Litvinenko was 'probably approved by Mr Patrushev and "
        "also by President Putin' (with ECHR Carter v. Russia, 2021, finding Russian state agency). On December 4, "
        "2025, Lord Hughes's Dawn Sturgess Inquiry formally concluded Putin personally authorized the 2018 Salisbury "
        "Novichok operation and bore moral responsibility for Sturgess's death. On February 14, 2026, the UK, Sweden, "
        "France, Germany, and the Netherlands jointly reported laboratory confirmation of synthesized epibatidine in "
        "Alexei Navalny's biological samples and notified the OPCW of a Chemical Weapons Convention breach "
        "(categorically denied by Russia), followed by UK FCDO sanctions on July 6, 2026. On March 17, 2023, ICC "
        "Pre-Trial Chamber II issued arrest warrants for Putin and Maria Lvova-Belova over unlawful deportation of "
        "Ukrainian children (enforceable across 125 Rome Statute State Parties as of Jan. 1, 2025). The Hague "
        "District Court (Nov. 17, 2022) convicted Girkin, Dubinskiy, and Kharchenko for downing MH17 while acquitting "
        "Oleg Pulatov; the ECHR Grand Chamber issued its merits judgment in Ukraine and the Netherlands v. Russia on "
        "July 9, 2025. On October 17, 2025, the Dutch Supreme Court issued its final ruling upholding the $50B+ Yukos "
        "arbitral award. Wagner leader Yevgeny Prigozhin died in a plane crash on August 23, 2023, 60-61 days after "
        "his June 23-24, 2023 mutiny. OFAC sanctioned Bank Rossiya and Putin's Ozero circle in March 2014; the "
        "Mueller Report documented GRU Unit 26165 and IRA interference in the 2016 U.S. election.\n\n"
        "2025-2026 update: Met President Trump at the Anchorage Summit (August 15, 2025; no agreement). By late "
        "November 2026, Mediazona/Meduza documented 289,000 named Russian military dead (490,000 registered in leaked "
        "Rosstat records; ~700,000-720,000+ estimated total fatalities) as the war entered its fifth winter with no "
        "lasting ceasefire. Unverified Telegram rumors of Putin's death or body doubles are quarantined as "
        "unsubstantiated."
    ),
    787: (
        "15-page typed notes (not handwritten) attributed to physicist Dr. Eric Davis recounting an alleged October "
        "16, 2002 meeting with retired Vice Admiral Thomas Wilson (former DIA Director/J-2), in which Wilson "
        "allegedly described being denied access to a UAP reverse-engineering Special Access Program run by a defense "
        "contractor. Leaked in 2019; entered into the Congressional Record in May 2022. Authenticity remains disputed "
        "(credible, not documented): Admiral Wilson has consistently denied the meeting and claims — including when "
        "interviewed by AARO for its March 2024 Historical Record Report (Vol. 1), which found no evidence "
        "corroborating the memo — while Davis long declined public comment before later stating in interviews that "
        "the notes were genuine."
    ),
    827: (
        "Author of the Flexner Report (1910), commissioned and funded by the Carnegie Foundation for the Advancement "
        "of Teaching, evaluating 155 North American medical schools (148 U.S., 7 Canadian). Hired in 1913 by John D. "
        "Rockefeller's General Education Board (GEB, separate from the Rockefeller Foundation chartered that year) to "
        "direct implementation grants. The reforms consolidated U.S. medical education under AMA-aligned "
        "laboratory-clinical standards, cutting U.S. schools to 66 by 1935 and closing 5 of 7 Black medical schools "
        "alongside non-allopathic traditions."
    ),
    876: (
        "President of France (2007-2012). Led the 2011 NATO military intervention in Libya that overthrew Muammar "
        "Gaddafi.\n\n"
        "2025-2026 update: On September 25, 2025, the Paris Criminal Court convicted Sarkozy of criminal conspiracy "
        "(association de malfaiteurs) over efforts by close aides to seek 2007 campaign financing from Gaddafi's "
        "regime, sentencing him to five years in prison and a €100,000 fine, while explicitly acquitting him of "
        "passive corruption, embezzlement of Libyan public funds, and direct illegal campaign financing (finding "
        "insufficient proof that alleged Libyan funds entered his 2007 campaign accounts). He served 20 days at La "
        "Santé Prison (Oct. 21 - Nov. 10, 2025) before release under judicial supervision pending appeal — the first "
        "former French president to serve prison time. On November 30, 2026, the Paris Court of Appeal upheld the "
        "criminal conspiracy conviction, the five-year prison sentence, the €100,000 fine, a five-year ban from "
        "public office, and €5 million in damages, while maintaining his acquittals on passive corruption and direct "
        "campaign financing. No immediate detention order was issued, and enforcement of the sentence is suspended "
        "pending Sarkozy's appeal to France's highest court, the Court of Cassation. Prior convictions include the "
        "Bygmalion campaign-spending case and the 'Paul Bismuth' wiretapping/corruption case (2023)."
    ),
    926: (
        "Benjamin Netanyahu (born 21 October 1949, Tel Aviv). Prime Minister of Israel (1996-1999, 2009-2021, "
        "2022-2026; caretaker Prime Minister following the October 27, 2026 26th Knesset election). Grew up in "
        "Cheltenham Township, Pennsylvania (1963-1967); served in Sayeret Matkal. Brother Yonatan was killed "
        "commanding the Entebbe rescue on 4 July 1976. As PM, holds direct authority over Mossad; appointed David "
        "Barnea as director in June 2021 and greeted released U.S. spy Jonathan Pollard at Ben Gurion Airport on "
        "30 December 2020.\n\n"
        "Judicial & Legal Record: On January 1, 2024, Israel's 15-justice Supreme Court ruled in HCJ 5658/23 "
        "(Movement for Quality Government v. The Knesset) 12-3 that it holds judicial-review authority over Basic "
        "Laws and 8-7 voiding Amendment No. 3 stripping the reasonableness standard. Indicted November 21, 2019 in "
        "Cases 1000 and 2000 (fraud and breach of trust) and Case 4000 (the sole bribery charge, involving ~ILS 1.8B "
        "Bezeq regulatory favors, plus fraud and breach of trust); Netanyahu concluded 98 hearings of personal "
        "testimony in June 2026. On November 25, 2026, presiding Judge Rivka Friedman-Feldman's panel summoned AG "
        "Gali Baharav-Miara and recommended dropping Case 4000 (citing serious doubt on bribery), reconsidering Case "
        "2000, and exploring a plea/settlement on Case 1000; verdict remains pending and Netanyahu retains the "
        "presumption of innocence.\n\n"
        "International Warrants & Wars (2024-2026): On November 21, 2024, ICC Pre-Trial Chamber I issued arrest "
        "warrants for Netanyahu and Yoav Gallant citing war crimes and crimes against humanity in Gaza; Israel "
        "rejected ICC jurisdiction, the ICC Appeals Chamber remanded Israeli jurisdictional objections in April 2025, "
        "and the U.S. responded with EO 14203 (Feb. 6, 2025) and OFAC's October 9, 2026 SDN entity designation of the "
        "ICC. Authorized Israel's June 2025 Operation Rising Lion (preceding U.S. Operation Midnight Hammer on June "
        "21-22, 2025) and Operation Roaring Lion (February 28, 2026, coordinated with U.S. Operation Epic Fury). In "
        "the October 27, 2026 26th Knesset election, Netanyahu's bloc fell to 53 seats (Likud 27); President Herzog "
        "tasked Gadi Eisenkot on November 8 to form a government, and Eisenkot rejected Netanyahu's rotational "
        "unity-government offer on November 29-30, 2026."
    ),
    927: (
        "Armed conflict between Russia and Ukraine, the largest land war in Europe since 1945. Russia's full-scale "
        "invasion began February 24, 2022, following the 2014 annexation of Crimea and Donbas proxy war, violating the "
        "1994 Budapest Memorandum under which Ukraine surrendered the world's third-largest nuclear arsenal in "
        "exchange for 'security assurances' (not legally binding 'guarantees') from Russia, the United States, and "
        "the United Kingdom. International legal rulings include UNGA Resolutions 68/262 and ES-11/1, the ICJ's March "
        "16, 2022 provisional order (narrowed Feb. 2, 2024), ICC arrest warrants for Vladimir Putin and Maria "
        "Lvova-Belova (March 17, 2023), and the ECHR Grand Chamber's July 9, 2025 merits judgment in Ukraine and the "
        "Netherlands v. Russia. By late November 2026, Mediazona/Meduza documented 289,000 named Russian dead "
        "(490,000 registered in leaked Rosstat records; ~700,000-720,000+ estimated total military fatalities), while "
        "UN OHCHR reported 2,957 Ukrainian civilians killed and 17,218 injured from January through October 2026 (+63% "
        "year-over-year). Diplomatic initiatives — including the August 15, 2025 Trump-Putin Anchorage Summit, early "
        "2026 Abu Dhabi talks, and short-lived April/May 2026 truces — failed to produce a lasting ceasefire. In "
        "October-November 2026, speed restrictions on Ukrainian Starlink/Starshield terminals during ~4,000 Russian "
        "aerial attacks triggered bipartisan U.S. Senate and House oversight investigations into the Pentagon and "
        "SpaceX."
    ),
    928: (
        "Volodymyr Oleksandrovych Zelenskyy (born January 25, 1978, Kryvyi Rih, Ukraine). Sixth President of Ukraine "
        "(2019-present). Former comedian, actor, and producer who starred in 'Servant of the People' (2015-2019) "
        "before winning the 2019 presidential election in a landslide over incumbent Petro Poroshenko. Became the "
        "international face of Ukrainian resistance following Russia's full-scale invasion on February 24, 2022, "
        "invoking the 1994 Budapest Memorandum's 'security assurances' (not legally binding 'guarantees'). Under "
        "Ukraine's Constitution (Articles 83 and 108) and Article 19 of the martial-law statute, wartime elections "
        "are barred; on October 26, 2026, the Verkhovna Rada extended martial law (293 MPs) through January 29, 2027. "
        "Ukraine became the 125th State Party to the ICC Rome Statute on January 1, 2025 (with a seven-year Article "
        "124 declaration); Russia's Interior Ministry (MVD) placed Zelenskyy on a domestic wanted list in early 2024 "
        "before quietly removing the notice by May 9, 2024 (no ICC warrant exists against him). Domestically, nine "
        "days of 'Cardboard Maidan' protests in July 2025 forced reversal of Law 12414 via Bill 13533 (passed 331-0-0 "
        "on July 31, 2025), restoring anti-corruption agency independence. On November 4, 2026, NABU and SAPO "
        "completed their pre-trial investigation in Operation Midas (an alleged >$111M + €12M Energoatom kickback "
        "network; separate from a Nov. 23, 2026 fictitious-employment notice on a former Deputy PM); under Article 62 "
        "of Ukraine's Constitution, zero convictions have been entered in Operation Midas, and Ihor Kolomoisky "
        "likewise remains in pre-trial detention with zero Ukrainian conviction. Viral luxury-purchase allegations "
        "($75M superyachts, a $4.9M Paris Bugatti Tourbillon, $20M Florida mansion, $4.8M Hurghada villa) are "
        "documented Russian fake-portal disinformation campaigns (Verite Cachee, DC Weekly) quarantined as false."
    ),
    934: (
        "Pamela Jo Bondi (born November 17, 1965, Tampa, Florida). 87th United States Attorney General (February "
        "2025-April 2026) and former Attorney General of Florida (2011-2019), the first woman elected to that office. "
        "Confirmed 54-46 on February 4, 2025.\n\n"
        "Under the Epstein Files Transparency Act (Pub. L. 119-38, signed Nov. 19, 2025), DOJ missed the 30-day "
        "statutory deadline (Dec. 19, 2025, releasing an initial ~4,000-file batch) and published rolling tranches "
        "totaling roughly 3.5 million of ~6 million collected pages through January 30, 2026. On February 14, 2026, "
        "Bondi and Deputy AG Todd Blanche submitted the Act's Section 3 report, stating zero records were withheld as "
        "classified under Sec. 2(c)(1)(E), roughly 200,000 files were redacted or withheld under common-law "
        "privileges (deliberative-process, work-product, attorney-client), and listing 300+ politically exposed "
        "persons with a caveat that inclusion did not establish wrongdoing. Subpoenaed by House Oversight on March 4, "
        "2026. Fired by Trump as Attorney General on April 2, 2026 (succeeded by Todd Blanche). On May 29, 2026, she "
        "appeared for a voluntary unsworn transcribed interview before House Oversight (subject to 18 U.S.C. § 1001; "
        "minority counsel acknowledged a recent health diagnosis), defending DOJ's release process and noting the July "
        "2025 DOJ/FBI memo was drafted by Blanche with the FBI rather than by her."
    ),
    935: (
        "Elon Reeve Musk (born June 28, 1971, Pretoria, South Africa). CEO of Tesla and SpaceX and owner of X "
        "(formerly Twitter, acquired Oct. 2022 for $44B with equity co-investors documented in May 2022 SEC 13D "
        "filings including Kingdom Holding Company/Prince Alwaleed Bin Talal, Qatar Investment Authority, Binance, "
        "Larry Ellison Revocable Trust, and Sequoia Capital).\n\n"
        "Federal Contracting & 2026 Starshield Crisis: Per U.S. Treasury USAspending.gov records (as of Nov. 30, "
        "2026), SpaceX holds $17.46 billion ($17,460,656,488.77) in all-time unclassified federal prime contract "
        "obligations ($9.25B DoD, $8.19B NASA, $17.5M State, plus 9 other agencies) — excluding classified NRO "
        "Starshield reconnaissance contracts and OTAs. NASA OIG Report IG-26-004 (March 10, 2026) noted SpaceX's "
        "fixed-price HLS contract held cost growth to 6% while warning NASA to preserve technical and safety insight. "
        "Between October 12-24 and on November 12, 2026, speed restrictions (~63 mph in Ukrainian military testing; "
        "~100 mph reportedly acknowledged by SpaceX) disrupted Ukrainian Starlink/Starshield access during ~4,000 "
        "Russian aerial attacks, triggering an October 15 bipartisan nine-senator DoD IG request, Sen. Blumenthal's "
        "Oct. 22 PSI inquiry, Sens. Shaheen and Coons's Nov. 13 preservation letter, and HPSCI Ranking Member Himes's "
        "Nov. 20 warning. Four conflicting public accounts emerged (Musk posted Starshield is U.S.-government "
        "owned/controlled; Trump denied ordering it and doubted Musk did; Sec. Hegseth cited SpaceX terms of service; "
        "Sec. Rubio said access rested with SpaceX) — the underlying decision-maker remains under formal inquiry and "
        "there is no established proof Musk deliberately sabotaged Ukraine. Separately, contested March 2026 "
        "Washington Post reporting alleged Iranian forces used seized Starlink terminals; SpaceX vehemently denied "
        "the report and the Pentagon had no formal CENTCOM record (any claim that Musk or SpaceX intentionally aided "
        "Iran, and viral rumors that Starlink altered 2024 U.S. election tallies, are quarantined as "
        "unsubstantiated).\n\n"
        "DOGE & 2025-2026 Legal Record: After spending $250M+ supporting Trump's 2024 campaign, Musk served as Senior "
        "Advisor and Special Government Employee overseeing the U.S. DOGE Service (EO 14158, Jan. 20, 2025) until May "
        "30, 2025, followed by a public split with Trump in June 2025. Key court outcomes: (1) Tornetta v. Musk: on "
        "Dec. 19, 2025, the Delaware Supreme Court unanimously reversed Chancellor McCormick's rescission, restoring "
        "Musk's 2018 Tesla pay package ($1 nominal damages); (2) Pampena v. Musk (N.D. Cal.): Judge Breyer entered "
        "April 3, 2026 judgment after a jury found § 10(b) liability to 2022 Twitter investors; (3) SEC v. Musk "
        "(1:25-cv-00105-SLS, D.D.C.): following a May 4, 2026 amended complaint adding the Elon Musk Revocable "
        "Trust, Judge Sparkle L. Sooknanan entered final consent judgment on July 8, 2026 (NOT May 2025), writing "
        "that SEC decision-making raised 'red flags'; (4) SpaceX v. NLRB (5th Cir., Aug. 19, 2025): landmark Article "
        "II win on NLRB removal protections; (5) DOGE dockets: New York v. Trump (Feb. 21, 2025 PI; Sept. 23, 2026 "
        "S.D.N.Y. dismissal — access claims moot post-July 4 sunset, remaining Rule 12(b)(6)), Does 1-26 v. Musk "
        "(March 18, 2025 D. Md. PI stayed; March 5, 2026 4th Cir. 2-1 mandamus blocking Musk/Marocco/Lewin "
        "depositions), AFGE v. OPM (Oct. 20, 2026 S.D.N.Y. Judge Cote APA summary judgment holding OPM DOGE PII "
        "access unlawful), and U.S. DOGE Service v. CREW (SCOTUS granted certiorari Oct. 13, 2026, No. 25-1103). "
        "Listed on DOJ's Feb. 14, 2026 EFTA Section 3 PEP list, which carries no allegation of wrongdoing (Lesley "
        "Groff's June 9, 2026 unsworn interview confirmed an Epstein SpaceX visit while denying knowledge of a Musk "
        "relationship or property visit)."
    ),
    936: (
        "Department of Government Efficiency / U.S. DOGE Service (USDS). Established by Executive Order 14158 (90 FR "
        "8441, January 20, 2025), reorganizing the U.S. Digital Service inside the Executive Office of the President "
        "with an explicit 18-month temporary-organization sunset on July 4, 2026, and directing federal agencies to "
        "embed DOGE Teams. Initially led by Elon Musk (as Senior Advisor / Special Government Employee through May "
        "30, 2025; Vivek Ramaswamy departed prior to launch/early 2025). Aggressive workforce reductions, agency "
        "restructurings (including dismantling USAID), and broad access to federal payment and personnel databases "
        "triggered major constitutional and APA litigation: New York v. Trump (S.D.N.Y.: Feb. 21, 2025 PI by Judge "
        "Jeannette A. Vargas over Treasury Bureau of the Fiscal Service access; modified Apr.-May 2025; Sept. 23, "
        "2026 final dismissal holding access claims moot post-July 4 sunset and dismissing remaining counts under "
        "Rule 12(b)(6), while noting former Treasury DOGE members took permanent IRS CFO and Treasury CIO posts); "
        "Does 1-26 v. Musk (D. Md.: March 18, 2025 Appointments Clause/Separation of Powers PI by Judge Theodore D. "
        "Chuang; stayed by 4th Cir., which issued a divided March 5, 2026 mandamus opinion blocking depositions of "
        "Musk, Marocco, and Lewin); AFGE v. OPM (S.D.N.Y.: Judge Denise L. Cote granted plaintiffs APA summary "
        "judgment on October 20, 2026 holding OPM's grant of broad DOGE access to federal workers' PII unlawful); "
        "and U.S. DOGE Service v. CREW (SCOTUS granted certiorari on October 13, 2026, No. 25-1103, on FOIA discovery "
        "against USDS)."
    ),
    939: (
        "David Ellison (born June 21, 1983). American film producer and media executive. Son of Oracle co-founder "
        "Larry Ellison. Founded Skydance Productions in 2006 with financial backing from his father, producing "
        "franchises including Mission: Impossible, Star Trek, and Top Gun: Maverick. In July 2024, Skydance agreed "
        "to acquire Paramount Global in a ~$28 billion transaction. On July 2, 2025 — prior to federal regulatory "
        "clearance — Paramount Global settled Donald Trump's lawsuit against CBS over a 60 Minutes Kamala Harris "
        "interview for $16 million (directed to Trump's future presidential library, with no apology), and CBS "
        "cancelled The Late Show with Stephen Colbert on July 18, 2025. The FCC approved the merger on July 24, 2025, "
        "and the deal closed on August 7, 2025, with Ellison becoming Chairman and CEO of Paramount Skydance. In "
        "October 2025, Ellison appointed Bari Weiss as Editor-in-Chief of CBS News and acquired Weiss's The Free "
        "Press for ~$150 million. On October 6, 2026, Paramount Skydance completed a $110.9 billion acquisition of "
        "Warner Bros. Discovery, rebranding the combined conglomerate as Skydance (SKYD) and uniting CBS, CNN, HBO, "
        "and Warner Bros. under a single corporate roof."
    ),
    947: (
        "H.R. 4405, enacted as Public Law 119-38 (139 Stat. 656) on November 19, 2025. Mandated DOJ release of all "
        "unclassified Epstein records in a searchable, downloadable format within 30 days, barred withholding for "
        "embarrassment or political sensitivity (Sec. 2(b)(1)), and required a Section 3 report listing all "
        "government officials and politically exposed persons to both Judiciary Committees. Advanced via Discharge "
        "Petition 119-9 (H.Res. 581; four initial Republican signatories Sept. 2, 2025—Massie, Mace, Boebert, "
        "Greene—reaching its 218th signature from Rep. Adelita S. Grijalva on Nov. 12, 2025), passed the House "
        "427-1 (Roll Call 289, Nov. 18, 2025; sole nay Rep. Clay Higgins) and Senate by Unanimous Consent without "
        "amendment (CR S8211, Nov. 19, 2025). Catalyzed by bipartisan outrage over the July 2025 DOJ/FBI closure "
        "memo. Because Pub. L. 119-38 lacked judicial enforcement provisions, bipartisan sponsors (Khanna, Massie, "
        "Leger Fernández in the House; Merkley and Luján in the Senate rollout) introduced EFTA II (H.R. 9694) on "
        "July 15, 2026."
    ),
    949: (
        "Phased release of approximately 3.5 million of ~6 million collected DOJ pages relating to Jeffrey Epstein, "
        "mandated by the Epstein Files Transparency Act (Pub. L. 119-38, signed Nov. 19, 2025). DOJ missed the Dec. "
        "19, 2025 30-day deadline (releasing an initial ~4,000-file batch) and published rolling tranches through "
        "January 30, 2026 ('Epstein Library'), overseen by Deputy Attorney General (later Attorney General by Aug. "
        "2026) Todd Blanche.\n\n"
        "FEB. 14, 2026 SEC. 3 REPORT & OVERSIGHT CONFLICTS: Bondi and Blanche's Feb. 14, 2026 Section 3 report "
        "claimed zero records were withheld as classified under Sec. 2(c)(1)(E), disclosed ~200,000 files redacted or "
        "withheld under common-law privileges, and listed 300+ politically exposed persons with a disclaimer that "
        "inclusion did not establish wrongdoing. DOJ restricted unredacted congressional review to 4 computers at a "
        "satellite annex (estimated by Ranking Members Raskin, Garcia, and Jayapal on Mar. 19, 2026 as requiring 7.5 "
        "years), barred staff, and tracked Rep. Pramila Jayapal's searches—condemned by Speaker Mike Johnson on Feb. "
        "12, 2026.\n\n"
        "FALLOUT & FOLLOW-ON ACTIONS: Public releases contributed to WEF CEO Børge Brende's resignation (Feb. 26, "
        "2026), Goldman Sachs CLO Kathryn Ruemmler's resignation (Feb. 12, 2026), DP World Chairman/CEO Sultan Ahmed "
        "bin Sulayem's resignation (Feb. 13, 2026, after Members of Congress reviewing unredacted EFTA01827430 "
        "identified him as recipient of an April 25, 2009 Epstein email; bin Sulayem was not interviewed by House "
        "Oversight, is uncharged, and video contents/criminal culpability remain unproven), reopened French probes "
        "involving Jack Lang, and Andrew Mountbatten-Windsor's Feb. 19, 2026 UK arrest. (Larry Summers' earlier Nov. "
        "2025 Harvard leave and OpenAI board resignation stemmed from House Oversight estate emails rather than DOJ's "
        "Dec. 2025-Jan. 2026 releases; he is retiring at the end of the 2025-26 academic year.) Bipartisan lawmakers "
        "introduced EFTA II (H.R. 9694) on July 15, 2026 to add judicial enforcement; the Nov. 2026 House Oversight "
        "Majority Report documented systemic mishandling and a 0-of-14 witness ceiling on intelligence affiliation; "
        "and on Nov. 18, 2026 Ranking Member Robert Garcia issued a Federal Records Act preservation demand to AG "
        "Todd Blanche (deadline Dec. 2, 2026)."
    ),
    952: (
        "House Oversight Committee deposition of Ghislaine Maxwell regarding the Jeffrey Epstein network, conducted "
        "via closed-door virtual session from Federal Prison Camp Bryan, Texas, on February 9, 2026 (Rayburn House "
        "Office Building Room 2247). Maxwell had been subpoenaed in August 2025. She invoked the Fifth Amendment on "
        "every substantive question. Her attorney stated she was 'prepared to speak fully and honestly if granted "
        "clemency by President Trump,' linking cooperation explicitly to a commutation request. The deposition "
        "preceded the Les Wexner deposition before the same committee nine days later (February 18, 2026), at which "
        "attorney Michael Levy was caught on a hot microphone admonishing Wexner during questioning."
    ),
}

# =============================================================================
# 4. SURGICAL ENTITY SUBSTRING REPLACEMENTS (old, new)
#    Idempotent: if `new` is already present, skips cleanly.
# =============================================================================
ENTITY_SUBSTR = {
    2: [
        (
            "Daughter of Robert Maxwell, documented Mossad asset.",
            "Daughter of British media mogul Robert Maxwell.",
        ),
        (
            "FAMILY BACKGROUND: Father Robert Maxwell (born Jan Ludvik Hoch) was a British media mogul and documented Israeli intelligence asset who distributed backdoored PROMIS software to governments worldwide on behalf of Mossad. Robert Maxwell died under mysterious circumstances on November 5, 1991, found floating near his yacht, the Lady Ghislaine (named after his daughter). He received an Israeli state funeral attended by six serving and former heads of Israeli intelligence. His death occurred months after the BCCI shutdown and Danny Casolaro's death — three Octopus-connected events within five months.",
            "FAMILY BACKGROUND: Father Robert Maxwell (born Jan Ludvik Hoch) was a British media mogul whose alleged ties to MI6, Mossad, and the KGB have been reported in multiple investigative accounts and whose 1953-1989 counterintelligence interest appears in declassified FBI files. Allegations that he distributed backdoored PROMIS software for Israeli intelligence rest largely on heavily impeached witness Ari Ben-Menashe and secondary reporting; House Report 102-857 and Senate Print 102-140 contain zero references to Maxwell, the 1993 Bua Report and 1994 DOJ review rejected the covert PROMIS conspiracy claims, and unredacted 2017 FBI Vault records (AQ 105C-3262, Part 06) refuted the Sandia-PROMIS inference (showing the 1984 Sandia inquiry concerned Pergamon acquiring Berkeley database broker Information On Demand, whose client was Moscow's Lenin State Library). Robert Maxwell died November 5, 1991 off his yacht, the Lady Ghislaine (ruled heart attack and accidental drowning by Spanish authorities), and was buried on the Mount of Olives in Jerusalem with serving and former Israeli intelligence officials attending.",
        ),
        (
            "INTELLIGENCE NEXUS: Maxwell served as the bridge between her father's Mossad intelligence network and Epstein's operation. Through Robert Maxwell, the family had deep connections to Israeli intelligence leadership. Multiple researchers have documented this as a continuation of the Maxwell family's intelligence role.",
            "INTELLIGENCE NEXUS: Some commentators and heavily impeached former Israeli military intelligence officer Ari Ben-Menashe have alleged that Maxwell connected Epstein to Israeli intelligence. However, the DOJ Office of Professional Responsibility (Nov. 2020) and the November 2026 House Oversight Majority Report found no primary documentary or testimonial proof that Epstein or Maxwell operated as formal intelligence assets.",
        ),
        (
            "2025-2026 update: Supreme Court denied certiorari on October 6, 2025 (No. 24-1073), exhausting all direct appeals of her 20-year sentence. Transferred from FCI Tallahassee to Federal Prison Camp Bryan, Texas (minimum-security), on August 1, 2025 — drawing public criticism given her sex trafficking conviction. Deputy AG Todd Blanche conducted a two-day, nine-hour interview on July 24-25, 2025; 329 pages of transcripts released August 22, 2025, in which Maxwell stated Trump was 'never inappropriate with anybody.' Subpoenaed by House Oversight Committee; deposed via closed-door virtual session February 10, 2026, where she invoked the Fifth Amendment on every substantive question. Her attorney stated she would cooperate if granted presidential clemency. The Senate unanimously passed a resolution in July 2026 opposing any clemency. On August 25, 2026, a federal judge rejected her pro se habeas corpus petition as 'demonstrably meritless.' Remains incarcerated at FPC Bryan.",
            "2025-2026 update: On July 24-25, 2025, Deputy Attorney General Todd Blanche conducted a two-day, nine-hour proffer interview with Maxwell at the U.S. Attorney's Office in Tallahassee, Florida (while she was held at FCI Tallahassee); 329 pages of redacted transcripts were released August 22, 2025, in which Maxwell stated Trump was 'never inappropriate with anybody.' One week later, on August 1, 2025, Maxwell was transferred from FCI Tallahassee to minimum-security Federal Prison Camp Bryan, Texas, drawing bipartisan scrutiny. The U.S. Supreme Court denied certiorari on October 6, 2025 (No. 24-1073), exhausting her direct appeals. Subpoenaed by the House Oversight Committee, Maxwell appeared via closed-door virtual deposition from FPC Bryan on February 9, 2026, invoking the Fifth Amendment on every substantive question while her counsel signaled willingness to testify if granted clemency. On July 29, 2026, the U.S. Senate unanimously passed a resolution opposing any clemency. On August 25, 2026, U.S. District Judge Paul A. Engelmayer (S.D.N.Y.) denied Maxwell's pro se 28 U.S.C. § 2255 petition in a 67-page opinion calling her claims 'demonstrably meritless.' On November 18, 2026, House Oversight Ranking Member Rep. Robert Garcia issued a Federal Records Act preservation demand (deadline Dec. 2, 2026) to Attorney General Todd Blanche inquiring into DOJ's EFTA compliance and the decision to transfer Maxwell to FPC Bryan following Blanche's interview. Remains incarcerated at FPC Bryan.",
        ),
    ],
    4: [
        (
            "The Wexner Foundation paid former Israeli PM Ehud Barak $2M for vague 'research,' channeling money to Israeli military intelligence leadership",
            "During Wexner's February 18, 2026 sworn House Oversight deposition, investigators cited an FBI report stating the Wexner Foundation transferred at least $2.3 million to former Israeli PM Ehud Barak (2004-2006); Wexner testified under oath he was 'shocked' by the transfer",
        ),
    ],
    11: [
        (
            "Attorney, political fixer, and sexual blackmail operator who served as a nexus between organized crime, intelligence agencies, and political power for three decades.",
            "Attorney and political fixer who operated at the intersection of McCarthy-era politics, New York organized crime, media power brokers, and Republican national politics for three decades.",
        ),
        (
            "SEXUAL BLACKMAIL OPERATIONS: Ran sexual blackmail operations in coordination with J. Edgar Hoover and CIA Director William Casey, with whom he had daily phone calls. Cohn's blackmail network operated through parties at his townhouse and at Studio 54, where compromising situations were arranged and documented. This continued the Hoover-Lansky tradition of sexual compromise as a control mechanism.\n\nINTELLIGENCE CONNECTIONS: Maintained daily phone contact with CIA Director William Casey. This direct line between a mob-connected political fixer and the CIA Director illustrates the integration of organized crime, intelligence, and political power that characterizes this network.",
            "POLITICAL & MEDIA NETWORK: Participated in the documented January 18, 1983 Oval Office meeting with President Ronald Reagan, media mogul Rupert Murdoch, USIA Director Charles Wick, and law partner Thomas Bolan. Investigative synthesis (notably Whitney Webb, 2022, and biographical accounts) alleges that Cohn maintained frequent phone contact with CIA Director William Casey and operated sexual-compromise/blackmail networks tied to townhouse parties, Studio 54, and J. Edgar Hoover; these intelligence-blackmail claims rest on secondary investigative reporting rather than declassified primary intelligence records (credible tier).",
        ),
        (
            "DEATH: Disbarred in 1986 for ethical violations. Died of AIDS complications in August 1986",
            "DEATH: Disbarred on June 23, 1986 for ethical violations. Died of AIDS complications on August 2, 1986",
        ),
    ],
    33: [
        (
            "provided over $340M in loans",
            "extended over $2 billion in cumulative loans over roughly two decades (including a $640 million 2005 Chicago tower loan and later Private Wealth Management lending via Rosemary Vrablic) across six corporate Chapter 11 restructurings",
        ),
        (
            "Authorized strikes on Iran's nuclear facilities on June 21, 2025 (Operation Midnight Hammer). Held the Anchorage Summit with Putin on August 15, 2025 — no Ukraine deal. Signed the September 5, 2025 executive order restyling the Department of Defense as the 'Department of War' (announced August 25). Pardoned Binance founder Changpeng Zhao on October 21, 2025. Announced 20-point Gaza peace plan with Netanyahu on September 29, 2025 ('Board of Peace'). Authorized Operation Epic Fury against Iran (February 28, 2026). On February 20, 2026, the Supreme Court struck down his IEEPA tariffs 6-3 (Learning Resources v. Trump). Fired Attorney General Bondi on April 2, 2026. Iran ceasefire reached April 8, 2026. As of August 2026, continues Russia-Ukraine negotiations through Witkoff.",
            "Supreme Court precedents include Trump v. Vance, 591 U.S. 786 (2020), Trump v. Anderson, 601 U.S. 100 (2024), and Trump v. United States, 603 U.S. 593 (2024, 6-3 presidential immunity). In Manhattan (IND-71543-23, May 2024), a jury convicted Trump on 34 felony counts of falsifying business records; on November 23, 2026, the Second Circuit (No. 26-2427) remanded to S.D.N.Y. to weigh federal removal/immunity (conviction remains intact pending review). In NY civil fraud (2025 NY Slip Op 04756, Aug. 21, 2025), the First Department unanimously vacated Justice Engoron's $464M/$527M penalty under the Eighth Amendment while upholding fraud findings (cross-appeals pending). In Carroll v. Trump, the $5M verdict was affirmed while certiorari remains pending on $83.3M. Authorized Operation Midnight Hammer against Iranian nuclear sites (June 21-22, 2025), held the Anchorage Summit with Putin (Aug. 15, 2025; no deal), signed EO 14347 (Sept. 5, 2025, secondary 'Department of War' title), announced a 20-point Gaza peace plan (Sept. 29, 2025), and pardoned Binance founder Changpeng Zhao on October 23, 2025. In Nov. 2025, E.D. Va. Judge Cameron Currie dismissed indictments against Letitia James and James Comey without prejudice over Lindsey Halligan's unlawful appointment. Authorized Operation Absolute Resolve capturing Nicolás Maduro (Jan. 3, 2026) and Operation Epic Fury against Iran (Feb. 28, 2026; April 2026 ceasefires collapsed into a late-2026 stalemate). SCOTUS struck down IEEPA tariffs 6-3 (Learning Resources v. Trump, Feb. 20, 2026) and ruled 5-4 blocking removal of Fed Governor Lisa Cook (Trump v. Cook, June 29, 2026). Fired AG Bondi April 2, 2026. Listed on DOJ's Feb. 14, 2026 EFTA Section 3 PEP list with explicit disclaimer that inclusion carries no allegation of wrongdoing; viral 1987 KGB 'Krasnov' recruitment claims are quarantined as unsubstantiated. In the November 3, 2026 midterms, Democrats won majorities in both the House (~259-173) and Senate (56-44).",
        ),
    ],
    57: [
        (
            "Settled $75M with NYDFS in 2020",
            "Fined $150M by NYDFS on July 7, 2020 for compliance failures involving Epstein, Danske Bank Estonia, and FBME Bank, and separately paid $75M in May 2023 (no admission of wrongdoing) to settle an S.D.N.Y. civil class action by Epstein survivors ($225M combined)",
        ),
    ],
    69: [
        (
            "Paid Epstein $158M in advisory fees.",
            "Co-founder Leon Black paid Epstein $158M-$170M personally (2012-2017) for personal tax and estate planning; Dechert LLP's 2021 review confirmed Apollo Global Management itself did not pay Epstein.",
        ),
    ],
    86: [
        (
            "PROMIS/Systematics connection.",
            "Subject of uncorroborated 1995 INSLAW allegations (Elliot Richardson's Feb. 7, 1995 letter to IC Kenneth Starr) regarding Systematics/PROMIS, absent from Senate Print 102-140.",
        ),
    ],
    87: [
        (
            "CHS memo on Epstein.",
            "An unverified Oct. 2020 FBI CHS tip alleged Epstein had foreign intelligence links, but DOJ OPR (Nov. 2020, p. 169) found zero evidence Epstein was an intelligence asset or federal informant, and the Nov. 2026 House Oversight Majority Report recorded 0 of 14 witnesses testified to direct knowledge or suspicion of intelligence affiliation.",
        ),
    ],
    88: [
        (
            "Robert Maxwell asset. Epstein identified as co-opted agent. PROMIS distribution.",
            "Israeli foreign intelligence service. Investigative accounts allege Robert Maxwell served as a Mossad asset (unverified in primary Israeli records; PROMIS backdoor distribution claims remain disputed and were rejected by the 1993 Bua Report and 1994 DOJ review). An unverified October 2020 FBI CHS memo alleged Epstein was a 'co-opted Mossad agent,' but DOJ OPR (Nov. 2020) and the Nov. 2026 House Oversight Majority Report found zero primary documentary or testimonial evidence of formal intelligence affiliation.",
        ),
    ],
    111: [
        (
            "Virginia Giuffre's forthcoming autobiography reportedly implicates Kissinger, with an 'intense legal fight' to keep his name out.",
            "Prior to her death in April 2025, media reports noted legal disputes over drafts of Virginia Giuffre's posthumous memoir (Nobody's Girl, 2025) regarding whether Kissinger was named.",
        ),
    ],
    119: [
        ("documented Mossad asset", "alleged intelligence asset (unverified in primary records)"),
    ],
    127: [
        ("documented Mossad asset", "alleged intelligence asset (unverified in primary records)"),
    ],
    134: [
        (
            "received $2M from the Wexner Foundation",
            "received at least $2.3M from the Wexner Foundation (per an FBI report cited in Les Wexner's Feb. 18, 2026 sworn deposition)",
        ),
        (
            "New York sentencing pending autumn 2026.",
            "New York retrial sentencing remained pending in late 2026.",
        ),
    ],
    148: [
        (
            "In 2014, Wild (as Jane Doe 1) filed a federal civil suit",
            "On July 7, 2008 — one week after Epstein's state plea — Wild (as Jane Doe 1) petitioned federal court",
        ),
        (
            "However, in April 2020, the 11th Circuit narrowly reversed",
            "However, in April 2020, an 11th Circuit panel narrowly reversed (affirmed en banc in April 2021, In re Wild)",
        ),
    ],
    180: [
        (
            "Following a Trump executive order on September 5, 2025 (announced August 25), the Department of Defense adopted the historical 'Department of War' title in official correspondence",
            "Following Executive Order 14347 ('Restoring the United States Department of War,' signed September 5, 2025), the Department of Defense was authorized to use 'Department of War' and 'Secretary of War' as secondary titles in executive communications (statutory renaming requires an act of Congress)",
        ),
    ],
    210: [
        ("his death in late 2025", "his death on July 18, 2025, at age 83"),
    ],
    211: [("Edwin Fuelner", "Edwin Feulner")],
    220: [("Edwin Fuelner", "Edwin Feulner")],
    222: [("Edwin Fuelner", "Edwin Feulner"), ("Fuelner", "Feulner")],
    238: [
        (
            "serves as president of the International Remote Viewing Association (IRVA)",
            "is a founding director and former president (2006-2010, 2015-2016) of the International Remote Viewing Association (IRVA)",
        ),
    ],
    243: [
        (
            "psi research for the U.S. Army at Camp Detrick in the 1950s through his Round Table Foundation",
            "pharmacology, microelectronics, and parapsychology while serving as a U.S. Army Medical Corps captain at Edgewood Arsenal (1953-1955) and directing the private Round Table Foundation in Maine",
        ),
    ],
    291: [
        (
            "Published in Archaeological Prospection (2024)",
            "Published online in Archaeological Prospection (October 2023; retracted March 18, 2024; mainstream geologists view the site as a stepped megalithic terrace built atop a natural extinct volcanic hilltop)",
        ),
    ],
    298: [
        (
            "in Archaeological Prospection (2024).",
            "in Archaeological Prospection (October 2023; retracted March 18, 2024).",
        ),
    ],
    328: [
        (
            "Committee confirmed the plot but no one was prosecuted.",
            "The McCormack-Dickstein Committee found Butler's testimony regarding Gerald MacGuire's approach credible, though its final report noted no proof of a fully organized conspiracy involving the named financiers and no prosecutions followed.",
        ),
    ],
    332: [
        ("CIA directors", "one CIA director (George H.W. Bush)"),
    ],
    335: [
        (
            "Committee confirmed the plot but no one was prosecuted.",
            "The McCormack-Dickstein Committee found Butler's testimony regarding Gerald MacGuire's approach credible, though its final report noted no proof of a fully organized conspiracy involving the named financiers and no prosecutions followed.",
        ),
    ],
    367: [
        (
            "5,915 secrecy orders were in effect as of FY2022.",
            "6,653 secrecy orders were in effect as of FY2026 (123 new orders, 13 rescinded, and 38 'John Doe' orders; up from 6,057 in FY2022, 6,155 in FY2023, 6,471 in FY2024, and 6,543 in FY2025).",
        ),
    ],
    369: [
        (
            "5,915 secrecy orders were in effect as of FY2022",
            "6,653 secrecy orders were in effect as of FY2026 (123 new, 13 rescinded, 38 'John Doe')",
        ),
        (
            "The inventor may apply for compensation, but the process is opaque.",
            "Under 35 U.S.C. § 181, inventors may appeal administratively to the Secretary of Commerce; under 35 U.S.C. § 183, they hold a statutory right to sue for just compensation in the U.S. Court of Federal Claims (or U.S. District Court), though courts defer to the underlying executive national-security determination.",
        ),
    ],
    370: [
        (
            "As of FY2022, 5,915 secrecy orders were active.",
            "As of FY2026, 6,653 secrecy orders were active (123 new, 13 rescinded, 38 'John Doe').",
        ),
        (
            "Critically, the inventor has no right to judicial review of the secrecy determination — the process is entirely within the executive branch. Compensation claims are adjudicated by the Court of Federal Claims but require the secrecy order to be lifted first.",
            "Under 35 U.S.C. § 181, inventors may appeal a secrecy order administratively to the Secretary of Commerce, and under 35 U.S.C. § 183 they may bring a statutory compensation suit in the U.S. Court of Federal Claims (or U.S. District Court) — including while the order remains active after administrative denial — though courts defer to the underlying national-security classification determination and the targeted technologies are not publicly itemized.",
        ),
    ],
    375: [
        (
            "Declassified in 2001 via JFK Assassination Records Review Board.",
            "Declassified on November 18, 1997, by the JFK Assassination Records Review Board (and published online by the National Security Archive in April 2001).",
        ),
    ],
    379: [
        (
            "under orders from Admiral John McCain Sr.",
            "under orders from Admiral John S. McCain Jr. (Commander-in-Chief, U.S. Naval Forces Europe; John McCain Sr. died in 1945).",
        ),
        (
            "NSA intercepts from the attack remain classified.",
            "Several NSA intercepts were declassified in 2003-2007 (while critics contend additional records remain withheld).",
        ),
    ],
    441: [("age 76", "age 75")],
    468: [
        (
            "- Epstein's attorney withdrew more than $800,000 in cash, repeatedly asking how to avoid triggering reporting requirements, then structuring withdrawals below $10,000 across multiple days.",
            "- Epstein's attorney withdrew more than $800,000 in cash (including recurring withdrawals below the $10,000 federal reporting threshold), after repeatedly asking bank staff how cash withdrawals triggered reporting alerts.",
        ),
    ],
    471: [
        (
            "2025-2026 update (Epstein files): DOJ Epstein file releases in early 2026 included draft emails by Epstein claiming to have facilitated sexual encounters for Gates and helped obtain medication. These are unverified claims found in Epstein's own draft messages to himself, not corroborated by independent evidence. Gates held a Gates Foundation town hall in February 2026 stating 'I did nothing illicit,' withdrew from the India AI summit, and was scheduled to testify before the House Oversight Committee in spring 2026. The Gates Foundation initiated an internal review of any Epstein-related connections.",
            "2025-2026 update (Epstein files & House Oversight): Early 2026 DOJ EFTA releases included uncorroborated draft emails Epstein wrote to himself making claims about Gates, as well as an unexecuted May 28, 2013 Southern Trust Company consulting schedule (EFTA01111961) listing Gates and affiliated entities as 'clients.' Gates held a Feb. 2026 Gates Foundation town hall stating 'I did nothing illicit' and withdrew from the India AI summit. On June 10, 2026, Gates sat for a voluntary unsworn transcribed interview before the House Oversight Committee (subject to 18 U.S.C. § 1001), stating he first dined with Epstein in Jan. 2011 on the recommendation of advisor Dr. Boris Nikolic (whom EFTA emails suggested Epstein appeared to advise during Nikolic's separation negotiations; Nikolic was not interviewed), calling EFTA01111961 'dishonest and misleading' and 'a falsehood,' and denying any illicit conduct or knowledge of Epstein's abuse (uncharged).",
        ),
    ],
    472: [
        (
            "EcoHealth Alliance debarred from federal funding in 2024 following congressional investigation.\n\n2025 update: EcoHealth Alliance's debarment from federal funding, finalized in May 2024, was confirmed as standing under the incoming Trump administration in January 2025. Daszak remained EcoHealth president as of late 2024 but the organization's federal funding pipeline — the mechanism through which NIH money reached the Wuhan Institute of Virology — was permanently severed.",
            "HHS suspended EcoHealth and proposed debarment in May 2024.\n\n2025 update: EcoHealth terminated Daszak on January 6, 2025, and Biden's HHS finalized a 5-year federal debarment of both EcoHealth Alliance and Daszak on January 17, 2025 (maintained under the incoming Trump administration), severing its federal funding pipeline.",
        ),
    ],
    474: [
        (
            "through his agency Medical Advertising Hall of Fame",
            "through his advertising agency William Douglas McAdams (later inducted posthumously into the Medical Advertising Hall of Fame in 1998)",
        ),
    ],
    475: [
        (
            "Destroyed most MKULTRA records in 1973 before Church Committee investigation. Testified before the Senate in 1977, invoking the Fifth Amendment.",
            "Ordered the destruction of most MKULTRA files in January 1973 with DCI Richard Helms's authorization. Testified before the Senate Subcommittee on Health and Scientific Research on September 21, 1977 under a congressional grant of immunity.",
        ),
    ],
    476: [
        (
            "Canada settled with victims in 2023.",
            "In 1988 the CIA settled Orlikow v. United States ($750,000 USD across 9 Canadian plaintiffs), and in 1992 Canada paid $100,000 CAD ex gratia to 77 victims without admission of liability; no formal state apology has been issued, and after federal and hospital dismissal motions in September 2024, the Quebec Superior Court authorized a survivors' class-action lawsuit in July 2025.",
        ),
    ],
    478: [("May 13, 2026", "May 12, 2026")],
    484: [
        (
            "Debarred from federal funding in May 2024 following House Select Subcommittee investigation.\n\n2025 update: EcoHealth Alliance's debarment from federal funding, enacted in May 2024 following the House Select Subcommittee investigation, was upheld by the incoming Trump administration. The organization can no longer receive U.S. government grants, permanently closing the channel through which NIH funds reached the Wuhan Institute of Virology.",
            "HHS suspended EcoHealth and proposed debarment in May 2024 following the House Select Subcommittee investigation.\n\n2025 update: Following the Dec. 2, 2024 520-page House Select Subcommittee Final Report, Biden's HHS finalized a 5-year formal debarment of both EcoHealth Alliance and former president Peter Daszak on January 17, 2025 (maintained under the incoming Trump administration), closing the channel through which NIH funds reached the Wuhan Institute of Virology.",
        ),
    ],
    485: [
        (
            "killed over 500,000 Americans since 1999",
            "contributed to a U.S. opioid epidemic that claimed roughly 806,000 lives from 1999 to 2023 (including ~294,000 involving prescription opioids, per CDC)",
        ),
        (
            "2024-2025 update: After the Supreme Court struck down the original ~$6 billion Sackler settlement in Harrington v. Purdue Pharma (June 2024) — ruling that bankruptcy courts cannot grant non-debtor releases shielding the Sackler family from civil liability — a revised settlement was reached increasing the Sackler family's contribution to approximately $6.5 billion.",
            "2024-2026 update: In Harrington v. Purdue Pharma L.P., 603 U.S. 204 (June 27, 2024), the Supreme Court struck down the original $6 billion settlement, ruling bankruptcy courts cannot grant nonconsensual third-party releases shielding the Sackler family. A revised $7.4 billion reorganization plan (confirmed November 2025) took effect May 1, 2026, dissolving Purdue Pharma into public-benefit entity Knoa Pharma LLC, permanently barring the Sacklers from U.S. opioid sales, and funding abatement over 15 years without blanket nonconsensual immunity.",
        ),
    ],
    496: [("(SDNY)", "(EDNY)")],
    506: [
        (
            "A ceasefire was reached on April 8, 2026, with renewed peace talks initiated in Pakistan.",
            "Initial April 2026 ceasefires (including an April 8 truce and talks in Pakistan) subsequently collapsed, leaving the conflict in a protracted late-2026 stalemate. In his April 1, 2026 address (DCPD-202600220), Trump cited 13 fallen U.S. servicemembers during the first month of operations.",
        ),
    ],
    508: [
        (
            "US/Israeli codename for the June 2025 nuclear strikes",
            "U.S. codename for the June 21-22, 2025 U.S. strikes (following Israel's June 2025 Operation Rising Lion during the 12-day Iran-Israel war) on Iran's nuclear infrastructure",
        ),
    ],
    513: [
        (
            "IRGC Ground Forces Commander Mohammad Pakpour",
            "IRGC Commander-in-Chief Mohammad Pakpour",
        ),
    ],
    522: [
        (
            "admitted it in 1998 and granted Pollard citizenship.",
            "granted Pollard citizenship in November 1995 and formally acknowledged his status as an Israeli agent in May 1998.",
        ),
    ],
    523: [
        (
            "(1) PROMIS SOFTWARE — LAKAM head Rafi Eitan orchestrated the acquisition of PROMIS software from the U.S. Department of Justice through the INSLAW affair. Israeli intelligence added a backdoor (trap door) to the software and, through Robert Maxwell's distribution network, sold it to intelligence agencies and governments worldwide — including Jordan, Guatemala, and others. This gave Israel (and potentially other intelligence services with knowledge of the backdoor) access to the internal databases of foreign governments. The House Judiciary Committee's 1992 investigation documented Israeli involvement.",
            "(1) ALLEGED PROMIS INVOLVEMENT (DISPUTED) — INSLAW, Ari Ben-Menashe, and secondary investigative accounts have alleged that LAKAM head Rafi Eitan obtained PROMIS from the U.S. DOJ, added a trapdoor, and distributed it via Robert Maxwell. These claims remain disputed and unproven in primary records: House Report 102-857 (1992) urged further investigation into foreign-intelligence allegations without proving a covert LAKAM conspiracy and contains zero references to Robert Maxwell; the 1993 Bua Report and 1994 DOJ review rejected the conspiracy allegations and heavily impeached Ben-Menashe; and unredacted 2017 FBI Vault Part 06 (AQ 105C-3262) refuted the Sandia-Maxwell PROMIS inference.",
        ),
    ],
    554: [
        (
            "Some researchers have investigated possible hypnotic programming (credible — documented MKULTRA capabilities).",
            "Some researchers and defense advocates have alleged hypnotic programming, though no primary evidence establishes MKULTRA involvement.",
        ),
    ],
    571: [
        (
            "Architect of Operation Mockingbird — the CIA's systematic infiltration of American and international media.",
            "Architect of the CIA's covert Cold War media-asset network (which Wisner dubbed his 'Mighty Wurlitzer,' later popularly labeled 'Operation Mockingbird' by author Deborah Davis in 1979 — distinct from the CIA's narrower 1963 domestic wiretap of two journalists formally codenamed 'Project Mockingbird').",
        ),
    ],
    584: [
        (
            "for $16 million in July 2025",
            "for $16 million on July 2, 2025 (three weeks before FCC approval)",
        ),
    ],
    593: [
        (
            "exposing Operation Mockingbird (CIA media infiltration)",
            "documenting CIA relationships with roughly 50 U.S. journalists/media personnel (later popularly grouped under 'Operation Mockingbird')",
        ),
    ],
    652: [
        (
            "27 witnesses connected to the case died during the investigation.",
            "Journalists and documentaries later compiled lists of up to 27 associates or potential witnesses who died during the years surrounding the case, fueling elite-protection allegations that Belgian judicial authorities rejected as unsubstantiated.",
        ),
    ],
    757: [
        (
            "His allegations confirmed Sheehan's 'secret team' theory.",
            "His allegations paralleled earlier covert-program claims raised by disclosure advocates including Daniel Sheehan.",
        ),
        ("sentient plasmoid life", "sentient plasma life"),
    ],
    760: [
        (
            "U.S. Senate Majority Leader (D-NY).",
            "U.S. Senator (D-NY); Senate Majority Leader (2021-2025) and Senate Minority Leader (2025-present).",
        ),
    ],
    774: [
        (
            "Authored the notes from the 2002 meeting with Admiral Wilson describing a UAP reverse-engineering program (Wilson-Davis Memo).",
            "Attributed author of the 15-page typed Wilson-Davis Memo recounting an alleged October 2002 meeting with Admiral Thomas Wilson (which Wilson has denied, including to AARO).",
        ),
    ],
    784: [
        (
            "Site of documented anomalous phenomena including UAP, poltergeist activity, cattle mutilation, and interdimensional entities.",
            "Site of reported anomalous phenomena — including alleged UAP, poltergeist activity, and cattle mutilations — investigated by NIDS and BAASS/AAWSAP, though claims of paranormal or interdimensional entities remain scientifically unverified.",
        ),
    ],
    834: [
        (
            "Shielded by family bankruptcy deal that dissolved Purdue Pharma.\n\n2024-2025 update: After the Supreme Court struck down the original Purdue bankruptcy deal's blanket immunity provision in Harrington v. Purdue Pharma (June 2024), a revised settlement was reached with the Sackler family's contribution increased to approximately $6.5 billion. The ruling established that non-debtor third-party releases cannot be granted without creditors' consent in bankruptcy proceedings.",
            "2024-2026 update: After the Supreme Court struck down Purdue's original $6 billion immunity deal in Harrington v. Purdue Pharma L.P., 603 U.S. 204 (June 27, 2024), a revised $7.4 billion settlement (confirmed November 2025) took effect May 1, 2026, permanently barring the Sacklers from the U.S. opioid business without blanket nonconsensual civil releases. No member of the Sackler family has served prison time.",
        ),
    ],
    874: [
        (
            "2025 update: In September 2025, French former president Nicolas Sarkozy was convicted of criminal conspiracy over a 'corruption pact' with the Gaddafi regime. The court found Gaddafi's Libya funneled approximately 50 million euros in illegal campaign financing for Sarkozy's 2007 presidential campaign. Sarkozy was sentenced to five years in prison plus a 100,000 euro fine. He began serving at La Sante Prison on October 21, 2025 but was released November 10 pending appeal. The prosecution argued Sarkozy's subsequent leadership of the 2011 NATO intervention that killed Gaddafi was partly motivated by eliminating the witness to the financing arrangement.",
            "2025-2026 update: On September 25, 2025, a Paris court convicted former French president Nicolas Sarkozy of criminal conspiracy (association de malfaiteurs) over efforts to secure illicit 2007 campaign financing from Gaddafi's regime, while explicitly acquitting him of passive corruption and direct illegal campaign financing for lack of proof that the alleged €50 million entered his campaign accounts. On November 30, 2026, the Paris Court of Appeal upheld the criminal conspiracy conviction (five-year sentence, €100,000 fine, five-year office ban, €5 million in damages) and maintained the acquittals on passive corruption and direct campaign financing; enforcement is suspended pending review by France's Court of Cassation. Critics have argued Sarkozy's leadership of the 2011 NATO intervention was linked to the financing dispute, a claim disputed by Sarkozy.",
        ),
    ],
    941: [
        (
            "In January 2025, Brendan Carr was confirmed as FCC Chairman under the second Trump administration.",
            "On January 20, 2025, President Trump designated sitting Commissioner Brendan Carr as FCC Chairman (requiring no new Senate confirmation vote).",
        ),
    ],
    942: [
        (
            "preceded by a $16 million settlement",
            "preceded by Paramount's July 2, 2025 $16 million settlement",
        ),
    ],
    944: [
        ("born March 25, 1990", "born March 25, 1984"),
    ],
    945: [
        (
            "Confirmed as FCC Chairman in January 2025",
            "Designated FCC Chairman by President Trump on January 20, 2025 (requiring no new Senate vote as a sitting confirmed commissioner)",
        ),
    ],
    948: [
        (
            "On July 24-25, 2025, conducted a two-day, nine-hour interview with Maxwell at FPC Bryan, producing 329 pages of transcripts released August 22, 2025.",
            "On July 24-25, 2025, conducted a two-day, nine-hour proffer interview with Maxwell at the U.S. Attorney's Office in Tallahassee, Florida (one week before her August 1, 2025 transfer from FCI Tallahassee to minimum-security FPC Bryan, Texas), producing 329 pages of redacted transcripts released August 22, 2025.",
        ),
    ],
    953: [
        (
            "Testified before the House Oversight Committee alongside Bill Gates and Leon Black",
            "On July 15, 2026, Ruemmler sat for a voluntary unsworn transcribed interview before the House Oversight Committee (subject to 18 U.S.C. § 1001), denying knowledge of Epstein's criminal conduct (uncharged)",
        ),
    ],
    970: [
        (
            "2,255 cases across 44 states, three deaths in Texas",
            "2,289 confirmed U.S. cases in 2025 across 44 states, including 2 deaths in Texas and 1 in New Mexico",
        ),
        (
            "Remains HHS Secretary as of August 2026.",
            "Remains HHS Secretary as of late 2026.",
        ),
    ],
    972: [
        (
            "NIH leadership internally flagged his work; the Twitter Files revealed government pressure to suppress the Declaration.",
            "Senior NIH leaders (Francis Collins and Anthony Fauci) privately discussed a 'quick and devastating published take down' of the Declaration in October 2020 emails, and Bari Weiss's Twitter Files Part 2 (December 8, 2022) revealed that Twitter staff internally placed Bhattacharya on a 'Trends Blacklist' (distinct from separate federal agency outreach documented in House Judiciary reports and David Zweig's Part 10 reporting).",
        ),
    ],
    978: [
        (
            "funded largely by the Rockefeller Foundation's General Education Board",
            "funded largely by John D. Rockefeller's General Education Board (GEB, which hired Flexner in 1913; the Rockefeller Foundation was chartered separately in 1913)",
        ),
        (
            "pharmaceutical-oriented model",
            "laboratory-clinical biomedical model",
        ),
    ],
    979: [
        (
            "By August 2025, the outbreak had grown to 2,255 confirmed cases across 44 states with nearly 50 separate clusters — the largest U.S. measles outbreak since 1994. In Texas alone, 762 cases were reported with 99 hospitalizations and three deaths, all among unvaccinated individuals.",
            "Across 2025, the outbreak reached 2,289 confirmed U.S. cases across 44 states with nearly 50 separate clusters — the largest U.S. measles outbreak since 1994. In Texas, 762 cases, 99 hospitalizations, and 2 deaths were reported, alongside 1 death in New Mexico (3 U.S. deaths total, all among unvaccinated individuals).",
        ),
    ],
    984: [
        (
            "including Akoya Biosciences (acquired by Roche, 2014)",
            "including Akoya Biosciences (co-founded 2015), DVS Sciences (acquired by Fluidigm in 2014), and BINA Technologies (acquired by Roche in 2014)",
        ),
    ],
    1002: [
        ("Under Nicolas Maduro (2013-)", "Under Nicolas Maduro (2013-2026)"),
    ],
    1012: [
        (
            "Three tranches released: May 8, 2026 (1.2 GB docs, 1.3 GB video), May 22, 2026 (70.1 MB docs, 5.6 GB video), June 12, 2026 (826 MB docs, 4.6 GB video).",
            "Eight tranches released through November 20, 2026 at war.gov/ufo: Release 1 (May 8, 2026: 1.2 GB docs, 1.3 GB video), Release 2 (May 22: 70.1 MB docs, 5.6 GB video), Release 3 (June 12: 826 MB docs, 4.6 GB video), Release 4 (July 10), Release 5 (August 7: 41 files incl. FBI triangle reports & AC-130J clips), Release 6 (September 18: ~71-75 records incl. 1952 Ruppelt audio & DIA AAWSAP/BAASS contracts), Release 7 (October 23: 28 docs, zero video), and Release 8 (November 20: 43 files incl. 1952 OSI briefing, Kelly Johnson 1953 notes, and a 2009 BAASS/DIA vault proposal). Separately, aliens.gov launched in May 2026 as an immigration-arrest parody site, while official UAP records live at war.gov/ufo under the Department of War secondary title authorized by Executive Order 14347 (September 5, 2025).",
        ),
    ],
    1013: [
        (
            "the renamed Department of Defense",
            "the authorized secondary title for the United States Department of Defense (under Executive Order 14347, September 5, 2025; statutory renaming requires an act of Congress)",
        ),
    ],
    1014: [
        (
            "across all three PURSUE tranches.",
            "across early PURSUE tranches (eight tranches released through November 20, 2026). Space historian Robert Pearlman (Space.com, May 2026) documented that the Apollo transcripts and photographs had been publicly available for decades, whereas the digitized astronaut audio reels represented the genuinely new material; separately, NASA submitted zero records to NARA's statutory RG-615 UAP collection, stating UAP records belonged to DoD.",
        ),
    ],
    1018: [
        (
            "As of its April 2025 review date, the NARA UAP topic page contains no mention of PURSUE, any executive order, or named tranches, confirming the two mechanisms are distinct.",
            "NARA's UAP Records Collection (RG-615), announced April 24, 2025 (press release nr25-07), operates independently on a rolling release basis; NASA's Office of Communications informed researchers/NARA that NASA submitted zero records to RG-615, stating 'NASA does not have any records that meet the requirements to submit records to the National Archives' and that any agency-related UAP records came from and are owned by DoD. Subsequent 2026 checks confirmed NARA's UAP topic page remains separate from the executive-branch PURSUE portal at war.gov/ufo.",
        ),
    ],
    1022: [
        (
            "Announced participants: Representatives Eric Burlison, Jared Moskowitz, Tim Burchett, and Anna Paulina Luna, plus whistleblower David Grusch, slated to discuss 'specific UAP and non-human intelligence-related evidence he encountered in deeply classified channels.'",
            "Participants included Representatives Eric Burlison, Jared Moskowitz, Tim Burchett, and Anna Paulina Luna, plus David Grusch, who made unsworn allegations of billions in hidden 'slush funds' and a continuum including 'sentient plasma life' (denied by the Pentagon).",
        ),
    ],
    1025: [
        (
            "(confirmed early 2025)",
            "(confirmed December 17, 2025, by a 67-30 Senate vote after his initial nomination was withdrawn in May 2025 and later renominated; sworn in December 18, 2025)",
        ),
        (
            "featured prominently across all three PURSUE tranches.",
            "featured prominently across early PURSUE tranches (eight tranches through November 20, 2026), though space historian Robert Pearlman noted the Apollo transcripts and photographs had been public for decades while the astronaut audio reels were the genuinely new material.",
        ),
    ],
}

# =============================================================================
# 5. IDEMPOTENT SECTION / SENTENCE APPENDS: eid -> (sentinel, text_to_append)
# =============================================================================
ENTITY_APPEND = {
    4: (
        "Never. Never.",
        "\n\n2026 SWORN DEPOSITION & LEGAL STATUS: Deposed under oath by the House Oversight Committee on February 18, 2026 (one of 7 sworn depositions in the inquiry), Wexner described himself as 'naive, foolish, and gullible,' stated he severed ties around 2007 after discovering Epstein had misappropriated at least $100 million, and answered 'Never. Never.' when asked whether he ever learned Epstein was involved with any intelligence service. Wexner has never been criminally charged and categorically denies any knowledge of or involvement in Epstein's crimes.",
    ),
    32: (
        "February 27, 2026",
        "\n\n2026 SWORN DEPOSITION: Deposed under oath by the House Oversight Committee on February 27, 2026, Clinton testified he 'never witnessed during our limited interactions any indication of what was going on,' categorically denied ever visiting Epstein's Little Saint James island, and testified to no knowledge of any Epstein intelligence affiliation (uncharged).",
    ),
    38: (
        "may have made a mistake",
        " In November 2022, Giuffre voluntarily dismissed her defamation claim against Dershowitz without payment, issuing a statement that she 'may have made a mistake' in identifying him. DOJ OPR (Nov. 2020) did not interview Dershowitz.",
    ),
    55: (
        "17 F. Supp. 2d 10",
        " In subsequent proceedings, NY criminal charges against Clark Clifford were dismissed in 1993 for failing health, Robert Altman was acquitted on all remaining NY criminal counts on August 14, 1993, and both settled Federal Reserve civil proceedings on February 3, 1998 without admitting the allegations (First American Corp. v. Al-Nahyan, 17 F. Supp. 2d 10).",
    ),
    59: (
        "W519TC-25-D-0039",
        "\n\nUSAspending.gov & 2025-2026 update: Per U.S. Treasury USAspending.gov records (as of Nov. 30, 2026), Palantir holds $6.15 billion ($6,151,651,072.14) in all-time unclassified federal prime contract obligations across 18 agencies ($3.93B DoD, $509.5M DHS, $433.5M HHS, $251.8M Treasury). Its July 2025 U.S. Army sole-source consolidated enterprise agreement (up to $10B over 10 years, contract W519TC-25-D-0039, consolidating 75 contracts) generated major task orders including a $637.55M CDAO Maven Smart System order (Oct. 15, 2025, W9128Z26FA001).",
    ),
    87: (
        "Maurene Comey",
        " Former AG Pam Bondi stated in her May 29, 2026 unsworn House Oversight interview that the July 2025 DOJ/FBI closure memo was drafted by Deputy AG Todd Blanche in conjunction with the FBI (not by former SDNY Epstein/Maxwell prosecutor Maurene Comey).",
    ),
    98: (
        "Douglas Gage",
        " Managed by DARPA Information Processing Technology Office program manager Dr. Douglas Gage; cancelled amid public privacy backlash on February 4, 2004 — the same day Facebook launched at Harvard (no primary record documents an operational handoff).",
    ),
    105: (
        "Never. Never.",
        " Conducted under oath (one of 7 sworn depositions in the Committee's inquiry), Wexner answered 'Never. Never.' when asked whether he ever learned Epstein was involved with any intelligence service, and testified he was 'shocked' when confronted with an FBI report citing at least $2.3 million transferred from the Wexner Foundation to Ehud Barak. Wexner has never been criminally charged.",
    ),
    124: (
        "18 U.S.C. § 1001",
        " Clarification: Staley's July 23, 2026 House Oversight proceeding was a voluntary unsworn transcribed interview subject to 18 U.S.C. § 1001 (cover page carries clerical typo 'Thursday, July 24, 2026'); Staley denied any knowledge of Epstein's sex trafficking (uncharged).",
    ),
    149: (
        "18 U.S.C. § 1001",
        " Appeared for a voluntary unsworn transcribed interview before the House Oversight Committee in 2026 (subject to 18 U.S.C. § 1001).",
    ),
    151: (
        "June 9, 2026",
        " Appeared for a voluntary unsworn transcribed interview before the House Oversight Committee on June 9, 2026 (subject to 18 U.S.C. § 1001), confirming an Epstein visit to SpaceX while denying knowledge of Epstein's abuse.",
    ),
    158: (
        "OIG Report 23-085",
        "\n\nDOJ OIG Report 23-085 (June 2023) & 2025-2026 update: Confirmed catastrophic disk failures across three drives in DVR 2 halted SHU video recording starting July 29, 2019 (ten days before staff noticed on Aug. 8) alongside missed overnight 30-minute SHU rounds and falsified logs by COs Tova Noel and Michael Thomas. Reviewed in former AG William P. Barr's August 18, 2025 sworn House Oversight deposition and Tova Noel's May 18, 2026 voluntary unsworn transcribed interview (18 U.S.C. § 1001). Footage released July 2025 (EFTA00141686) showed an unidentified blurry orange figure near L Tier at ~10:39-10:40 p.m. Aug. 9 (described by OIG as a CO carrying linens; disputed by independent analysts; foul play unproven).",
    ),
    160: (
        "Engelmayer",
        " The U.S. Supreme Court denied certiorari on October 6, 2025 (No. 24-1073), exhausting direct appeals; on August 25, 2026, U.S. District Judge Paul A. Engelmayer (S.D.N.Y.) denied Maxwell's pro se 28 U.S.C. § 2255 petition as 'demonstrably meritless.'",
    ),
    201: (
        "December 24, 1992",
        " Issued the December 24, 1992 Iran-Contra pardons for six officials (Caspar Weinberger, Duane Clarridge, Elliott Abrams, Robert McFarlane, Clair George, and Alan Fiers) on advice including AG William Barr.",
    ),
    206: (
        "pre-trial",
        " Pardoned pre-trial by President George H.W. Bush on December 24, 1992.",
    ),
    209: ("June 22, 2026", " Died June 22, 2026, at age 100."),
    242: ("March 27, 2026", " Died March 27, 2026, at age 76."),
    256: ("November 16, 2026", " Died November 16, 2026, aged 92."),
    416: (
        "intentionally saving",
        " Clarification (Monsanto Canada Inc. v. Schmeiser, [2004] 1 S.C.R. 902): The Supreme Court of Canada ruled 5-4 that Schmeiser infringed Monsanto's patent by intentionally saving, isolating, and replanting 95-98% Roundup Ready canola across ~1,000+ acres in 1998, while awarding Monsanto $0 in profits/damages.",
    ),
    421: (
        "Monsanto Co. v. Durnell",
        "\n\nJune-Nov. 2026 update: On June 25, 2026, the U.S. Supreme Court ruled 7-2 for Monsanto in Monsanto Co. v. Durnell (No. 24-1068), holding FIFRA expressly preempts state-law failure-to-warn claims requiring cancer labels not mandated by the EPA. Alongside the ruling, Bayer reached a $7.25 billion nationwide class settlement (2026) to cap remaining and future Roundup claims.",
    ),
    428: (
        "Monsanto Co. v. Durnell",
        "\n\nJune-Nov. 2026 update: Note Johnson v. Monsanto ($289M) was reduced to $78.5M by the trial judge and $20.5M on appeal (2020). On June 25, 2026, SCOTUS ruled 7-2 for Monsanto in Monsanto Co. v. Durnell (FIFRA preemption of state failure-to-warn claims), alongside Bayer's $7.25 billion nationwide class settlement (2026).",
    ),
    487: (
        "Monsanto Co. v. Durnell",
        " On June 25, 2026, the Supreme Court ruled 7-2 for Monsanto in Monsanto Co. v. Durnell, holding FIFRA preempts state failure-to-warn claims, alongside Bayer's $7.25 billion nationwide class settlement (2026).",
    ),
    490: (
        "January 17, 2025",
        " Later milestones include the 520-page House Select Subcommittee Final Report (Dec. 2, 2024), Biden HHS's January 17, 2025 5-year federal debarment of EcoHealth Alliance and Peter Daszak, and the CIA's January 2025 shift to a low-confidence lab-origin assessment.",
    ),
    526: ("September 5, 2023", " Died September 5, 2023 in Sicily, Italy, at age 84."),
    529: (
        "November 29, 1963",
        " Appointed to the Warren Commission by President Lyndon B. Johnson on November 29, 1963 — seven days after JFK's assassination (two years after JFK forced Dulles's resignation on November 29, 1961).",
    ),
    553: (
        "Thane Eugene Cesar",
        " Armed Ace Guard Service security guard Thane Eugene Cesar, standing immediately behind Kennedy, admitted to LAPD that he drew his .38-caliber revolver during the shooting (denying firing it; fatal bullets were .22 caliber, though critics note Cesar also owned a .22).",
    ),
    583: (
        "$110.9 billion",
        "\n\n2026 update: On October 6, 2026, Paramount Skydance completed a $110.9 billion acquisition of Warner Bros. Discovery, rebranding the combined conglomerate as Skydance (SKYD) and uniting Warner Bros., HBO, and CNN with CBS and Paramount under David Ellison's leadership.",
    ),
    584: (
        "$110.9 billion",
        " On October 6, 2026, Paramount Skydance completed a $110.9 billion acquisition of Warner Bros. Discovery, rebranding the combined entity as Skydance (SKYD) and uniting CBS, CNN, HBO, and Warner Bros. under one corporate roof.",
    ),
    588: (
        "Project Mockingbird",
        " Clarification: In declassified CIA files (2007 Family Jewels), 'Project Mockingbird' referred specifically to a narrow 1963 domestic wiretap of two journalists (Robert Allen and Paul Scott), whereas 'Operation Mockingbird' is Deborah Davis's 1979 popular umbrella for Frank Wisner's 'Mighty Wurlitzer' media network. The Church Committee (1976) documented ~50 U.S. journalists/media employees; Carl Bernstein's October 1977 Rolling Stone report (credible investigative reporting citing unnamed CIA sources) reported 400+ journalists over 25 years.",
    ),
    650: (
        "acquitted of kidnapping",
        " Clarification: Michel Nihoul was acquitted of kidnapping and child-abuse charges at the 2004 Arlon trial (convicted only of drug trafficking and criminal association/fraud). The '27 potential witnesses died' tally originated in media/documentary compilations rather than an official Verwilghen Commission finding, and Belgian authorities never substantiated an elite protection network.",
    ),
    665: (
        "carefully crafted hoax",
        " Two separate 1990 grand juries (Douglas County and federal) concluded the child-trafficking allegations were unfounded ('a carefully crafted hoax') and indicted accusers for perjury. In February 1999, after an incarcerated King failed to defend a civil suit (Case No. 4:91-cv-03037), U.S. District Judge Warren Urbom entered a $1 million default judgment for Paul Bonacci.",
    ),
    666: (
        "4:91-cv-03037",
        " Note: Bonacci's February 1999 $1M award (Bonacci v. King, Case No. 4:91-cv-03037) was a default judgment entered after incarcerated defendant Larry King failed to contest the suit (not a contested jury verdict on the merits); two 1990 grand juries (Douglas County and federal) found the trafficking claims unfounded and indicted Bonacci and Alisha Owen for perjury.",
    ),
    675: (
        "carefully crafted hoax",
        " Clarification: Two separate 1990 grand juries (Douglas County and federal) concluded the trafficking claims were 'a carefully crafted hoax' and indicted accusers for perjury, and Bonacci's February 1999 $1M award (Case No. 4:91-cv-03037) was a default judgment entered after incarcerated Larry King failed to mount a defense.",
    ),
    679: (
        "Dawn Sturgess Inquiry",
        "\n\nStatutory & 2025-2026 update: The UK Litvinenko Inquiry (2016) concluded the 2006 FSB polonium poisoning was 'probably approved by Mr Patrushev and also by President Putin' (ECHR Carter v. Russia, 2021). Separate statutory and five-nation findings later implicated Russian intelligence in the 2018 Salisbury Novichok attack (Dawn Sturgess Inquiry, Dec. 4, 2025) and epibatidine poisoning of Alexei Navalny (Feb. 14, 2026 five-nation OPCW notification). On the Sept. 1999 apartment bombings, FSB agents' placement of sacks in a Ryazan basement (later termed a training exercise) is documented, whereas allegations of FSB responsibility for the earlier fatal bombings remain contested (credible tier). Belton's investigative reporting on FSB/organized crime is subject to 2021-2022 UK libel settlement clarifications.",
    ),
    695: ("January 28, 2025", " Died January 28, 2025, at age 75."),
    757: (
        "March 2025",
        " Clarification: Served as NRO representative to the UAPTF and NGA co-lead for UAP analysis (never an AARO staffer). The ICIG's 'credible and urgent' finding applied to his reprisal and unlawful-withholding complaint, not verification of non-human craft. In March 2025, Rep. Eric Burlison hired Grusch as a Special Advisor.",
    ),
    767: (
        "unclassified theoretical literature reviews",
        " Clarification: The $22M DIA contract and the 38 DIRDs were produced under AAWSAP (not AATIP directly); the 38 DIRDs were unclassified theoretical literature reviews on exotic propulsion, metamaterials, and spacetime metrics (not classified proof of warp drives or recovered craft).",
    ),
    770: (
        "H.R. 8800",
        "\n\nJuly-November 2026 update: On July 22, 2026, the House of Representatives passed the UAP Disclosure Act for the first time in either chamber via Rep. Eric Burlison's bipartisan amendment to the FY2027 NDAA (H.R. 8800), restoring the independent review board and eminent-domain provisions. The Senate Armed Services bill (S. 4784) omitted the language (Schumer-Rounds S.Amdt. 6344 stalled on July 14), leaving the measure in House-Senate conference negotiations as of late November 2026.",
    ),
    783: (
        "unclassified theoretical literature reviews",
        " The 38 DIRDs were unclassified theoretical literature reviews commissioned from contractors and academics, not classified proof of operational exotic propulsion.",
    ),
    826: (
        "age 16",
        " At age 16, Parker was raided by the FBI for corporate network hacking and sentenced to community service; later accounts note he declined a CIA approach/internship at age 16.",
    ),
    850: (
        "July 20, 2026",
        " (AARO subsequently published its FY2025 Consolidated Annual Report on July 20, 2026, while HRR Vol. 2 remained unreleased as of November 2026.)",
    ),
    886: (
        "Robert Pearlman",
        " Note: Space historian Robert Pearlman (Space.com, May 2026) documented that Aldrin's Apollo 11 transcripts and remarks had been publicly available for decades prior to PURSUE Release 1.",
    ),
    913: (
        "Delcy Rodríguez",
        " Held in federal detention in Brooklyn, New York pending trial; Vice President Delcy Rodríguez assumed office as acting president of Venezuela and negotiated 2026 oil and security pacts with Washington.",
    ),
    938: (
        "May 6, 2026",
        " On May 6, 2026, Lutnick sat for a voluntary unsworn transcribed interview before the House Oversight Committee (subject to 18 U.S.C. § 1001), confirming a December 2012 family lunch on Little Saint James while stating he met Epstein only three times over 14 years as Manhattan neighbors and denying any knowledge of criminal activity (uncharged).",
    ),
    942: (
        "$110.9 billion",
        " Following the merger, Paramount Skydance completed a $110.9 billion acquisition of Warner Bros. Discovery on October 6, 2026, rebranding as Skydance (SKYD).",
    ),
    948: (
        "November 18, 2026",
        " Co-signed DOJ's February 14, 2026 EFTA Section 3 report asserting common-law deliberative-process, work-product, and attorney-client privileges over withheld materials (~3.5 million of ~6 million pages released). On November 18, 2026, House Oversight Ranking Member Rep. Robert Garcia issued a Federal Records Act preservation demand (deadline December 2, 2026) to Blanche inquiring into DOJ's EFTA compliance and Maxwell's transfer to FPC Bryan.",
    ),
    975: (
        "42.5%",
        " Clarification: IG Farben held a 42.5% joint-venture stake in Degesch (with Degussa 42.5% and Goldschmidt 15%), which held the patent and distributed Zyklon B.",
    ),
    980: (
        "July 20, 2026",
        "\n\n2026 reporting status: After a nine-month delay, AARO released its FY2025 Consolidated Annual Report on July 20, 2026 (logging 319 new reports from June 2024-May 2025 and resolving 370 cases, including 238 attributed to satellite flaring, with no verified evidence of extraterrestrial technology). Volume 2 of AARO's Historical Record Report remained unreleased as of November 2026.",
    ),
    987: (
        "July 20, 2026",
        " Under Kosloski's tenure, AARO published its FY2025 Consolidated Annual Report on July 20, 2026 (319 new reports; 370 resolved cases), while Historical Record Report Volume 2 remained unreleased as of November 2026.",
    ),
    1002: (
        "Delcy Rodríguez",
        " Following Maduro's January 3, 2026 capture in Operation Absolute Resolve, acting president Delcy Rodríguez entered oil and security pacts with the United States in 2026.",
    ),
    1015: (
        "Robert Pearlman",
        " Space historian Robert Pearlman noted the Apollo transcripts and photographs had been public for decades while the astronaut audio reels were newly posted; war.gov/ufo carried a disclaimer that visual annotations were illustrative only.",
    ),
    1019: (
        "Tranche 1 (May 8, 2026) and Tranche 2 (May 22, 2026)",
        " Published on or around May 18, 2026 — falling between PURSUE Tranche 1 (May 8, 2026) and Tranche 2 (May 22, 2026), not between Tranches 2 and 3.",
    ),
}

# =============================================================================
# 6. RELATIONSHIP DELETIONS (hallucinated, impossible, false, reversed-dups)
# =============================================================================
REL_DELETES = [
    240,   # reversed duplicate of R:268 (Epstein -> MC2)
    307,   # garbled duplicate of R:305 (Epstein -> Midelfart)
    420,   # Bohemian Club -> Bill Clinton (desc never mentions Clinton)
    1354,  # Jes Staley --[investigated_by_proxy]--> MI6 (was UK FCA!)
    1394,  # Maria Farmer --[ally_of]--> Nadia Marcinkova (false victim/ally label)
    1395,  # Maria Farmer --[ally_of]--> Lesley Groff (false victim/ally label)
    1419,  # Steven Bechtel Sr --[executive_at]--> Caspar Weinberger (nonsensical person->person; R:400 covers Bechtel)
    1518,  # Ghislaine Maxwell --[implicated_in]--> Epstein Death (2019) (false chronology/implication)
    1532,  # Marc Rich --[pardoned]--> Bill Clinton (reversed dup of R:75)
    1554,  # Eva Andersson-Dubin --[founder_of]--> Glenn Dubin (garbled spouse target)
    1555,  # Eva Andersson-Dubin --[funded]--> Glenn Dubin (garbled spouse target)
    1594,  # LLM-hallucinated Aziz Nasirzadeh -> IRGC/MOIS (srcs=[])
    1595,  # LLM-hallucinated Aziz Nasirzadeh -> IRGC/MOIS (srcs=[])
    1596,  # LLM-hallucinated Aziz Nasirzadeh -> IRGC/MOIS (srcs=[])
    1597,  # LLM-hallucinated Aziz Nasirzadeh -> IRGC/MOIS (srcs=[])
    1598,  # LLM-hallucinated Aziz Nasirzadeh -> IRGC/MOIS (srcs=[])
    1599,  # LLM-hallucinated Aziz Nasirzadeh -> IRGC/MOIS (srcs=[])
    1611,  # Paul Bonacci --[testified_at]--> Presidio Abuse Case (factually false)
    1658,  # Ronald Lauder --[intelligence_link]--> PROMIS (hallucinated defamation, srcs=[])
    1797,  # Pat Price --[worked_for]--> DIA [1977] (died July 13, 1975!)
    1963,  # Peter Scully --[co_conspirator_of]--> Jeffrey Epstein (fabricated, contradicts R:1075)
    1964,  # Peter Scully --[co_conspirator_of]--> Ghislaine Maxwell (fabricated, contradicts R:1075)
    1965,  # Peter Scully --[co_conspirator_of]--> Jean-Luc Brunel (fabricated, contradicts R:1075)
    2029,  # Muammar Gaddafi -> Nicolas Sarkozy (unsourced dup of R:2459)
    2468,  # Palantir Technologies --[co_founded]--> Peter Thiel (reversed dup of R:14)
]

# =============================================================================
# 7. RELATIONSHIP UPDATES
#    Keys: rel, tier, desc, year_start, year_end, swap_endpoints
# =============================================================================
REL_UPDATES = {
    # --- PACK 1: PROMIS / INSLAW / BCCI / MAXWELL / BARR / BLANCHE ---
    2: {
        "rel": "disputed_with",
        "tier": "documented",
        "desc": (
            "Bankruptcy Judge George F. Bason Jr. ruled DOJ converted INSLAW's privately financed Enhanced PROMIS via "
            "'trickery, fraud and deceit' (83 B.R. 89, 1988; aff'd by U.S. District Judge William B. Bryant, 113 B.R. "
            "802, 1989). The D.C. Circuit vacated those judgments in 1991 strictly on jurisdictional grounds without "
            "adjudicating the merits (932 F.2d 1467). House Report 102-857 (Sept. 10, 1992) cited DOJ improprieties "
            "and missing records; Special Counsel Nicholas J. Bua (1993) and DOJ (1994) rejected criminal-conspiracy "
            "claims; and the U.S. Court of Federal Claims denied legal or equitable relief on Congressional Reference "
            "(39 Fed. Cl. 307, 1997; 40 Fed. Cl. 843, 1998)."
        ),
    },
    3: {
        "tier": "inference",
        "desc": (
            "Alleged by heavily impeached former Israeli military intelligence (Aman) officer Ari Ben-Menashe and "
            "secondary reporting (Gordon Thomas, Whitney Webb) to have distributed backdoored PROMIS software "
            "worldwide. Unproven in primary records: House Report 102-857 (1992) and Senate Print 102-140 (1992) "
            "contain zero references to Maxwell; the 1993 Bua Report and 1994 DOJ review rejected the covert PROMIS "
            "conspiracy claims; and unredacted 2017 FBI Vault Part 06 (AQ 105C-3262) refuted the Sandia-Maxwell "
            "PROMIS inference (actual subject: Pergamon acquiring Berkeley database broker Information On Demand, "
            "whose client was Moscow's Lenin State Library)."
        ),
    },
    4: {
        "tier": "inference",
        "desc": (
            "Alleged by INSLAW (including Elliot Richardson's 1995 submission to IC Kenneth Starr), Ari Ben-Menashe, "
            "and secondary accounts that Israeli intelligence backdoored PROMIS before foreign distribution. Disputed "
            "and unproven in primary records; rejected by the 1993 Bua Report and 1994 DOJ review, which heavily "
            "impeached Ben-Menashe."
        ),
    },
    5: {
        "tier": "inference",
        "desc": (
            "Alleged in Elliot L. Richardson's February 7, 1995 submission to Independent Counsel Kenneth Starr "
            "(citing anonymous intelligence sources) to have been used by the NSA to implant modified PROMIS software "
            "in global banks. Uncorroborated in declassified primary records; Senate Print 102-140 ('The BCCI Affair') "
            "contains zero references to Systematics or PROMIS."
        ),
    },
    6: {
        "tier": "inference",
        "desc": (
            "Elliot L. Richardson's February 7, 1995 submission to Independent Counsel Kenneth Starr cited anonymous "
            "sources alleging NSA used Systematics to implant modified PROMIS software in foreign banks. "
            "Uncorroborated in primary NSA or congressional records and absent from Senate Print 102-140."
        ),
    },
    9: {"tier": "inference"},
    14: {
        "year_start": 2003,
        "desc": "Co-founded Palantir Technologies in 2003 alongside Alex Karp, Joe Lonsdale, Stephen Cohen, and Nathan Gettings.",
    },
    22: {
        "rel": "secretly_controlled",
        "tier": "documented",
        "desc": (
            "Illegally acquired secret control of First American Bankshares via nominee front-men brokered with "
            "Jackson Stephens, documented in Senate Print 102-140 ('The BCCI Affair,' Dec. 1992)."
        ),
    },
    23: {
        "tier": "documented",
        "desc": (
            "Chairman of First American Bankshares during BCCI's secret illegal takeover (S. Prt. 102-140, 1992). "
            "Indicted in 1992 alongside partner Robert Altman; NY criminal charges against Clifford were dismissed in "
            "1993 for failing health, Altman was acquitted on all remaining NY criminal counts August 14, 1993, and "
            "both settled Federal Reserve civil proceedings February 3, 1998 without admitting allegations (17 F. Supp. "
            "2d 10)."
        ),
    },
    24: {
        "desc": (
            "Rose Law Firm represented Arkansas client Jackson Stephens (Stephens Inc.) in the 1978 Financial General "
            "Bankshares (later First American Bankshares) takeover bid, documented in Senate Print 102-140 (which "
            "contains zero references to Systematics or PROMIS)."
        ),
    },
    37: {
        "rel": "alleged_asset_of",
        "tier": "speculative",
        "desc": (
            "Unverified Oct. 2020 FBI CHS tip alleged Epstein was a 'co-opted Mossad agent' trained under Barak. "
            "Contradicted by the primary official record: DOJ OPR (Nov. 2020, p. 169) found zero evidence Epstein was "
            "an intelligence asset or informant, and the Nov. 2026 House Oversight Majority Report recorded 0 of 14 "
            "witnesses testified to direct knowledge or suspicion of formal intelligence affiliation."
        ),
    },
    39: {
        "tier": "documented",
        "desc": (
            "Father and daughter. Multiple investigative accounts allege Robert Maxwell maintained ties to MI6, "
            "Mossad, and the KGB, though official intelligence files remain unconfirmed."
        ),
    },
    40: {
        "tier": "credible",
        "desc": (
            "Multiple investigative accounts (Gordon Thomas, Seymour Hersh, John Preston) allege Robert Maxwell served "
            "as an Israeli intelligence asset; serving and former Israeli intelligence leaders attended his 1991 "
            "Jerusalem funeral. Separate claims that he distributed backdoored PROMIS software rest largely on heavily "
            "impeached witness Ari Ben-Menashe, are absent from House Report 102-857, and were refuted as to Sandia "
            "Labs by unredacted 2017 FBI Vault Part 06 (AQ 105C-3262)."
        ),
    },
    43: {
        "tier": "documented",
        "desc": (
            "An FBI report cited in Les Wexner's Feb. 18, 2026 sworn House Oversight deposition stated the Wexner "
            "Foundation transferred at least $2.3 million to Ehud Barak (2004-2006); Wexner testified under oath he "
            "was 'shocked' by the transfer."
        ),
    },
    48: {
        "tier": "documented",
        "desc": (
            "Epstein's controller Richard Kahn testified under oath (Mar. 11, 2026) that Epstein invested $3-$3.5 "
            "million in Carbyne via/with Ehud Barak; Axon Enterprise acquired the remaining 89.3% of Carbyne Ltd. on "
            "Feb. 18, 2026 for $625.0 million into Axon 911 (SEC Forms 8-K/10-K/10-Q)."
        ),
    },
    52: {
        "tier": "documented",
        "desc": (
            "Paid Jeffrey Epstein $158M-$170M personally (not via Apollo Global) for tax and estate-planning advice "
            "(Dechert 2021 / Senate Finance 2023: $158M; Nov. 2025 Senate Finance: $170M). Entered $62.5M Jan. 2023 "
            "USVI civil no-admission settlement; sat for June 26, 2026 unsworn 18 U.S.C. § 1001 House Oversight "
            "interview; uncharged."
        ),
    },
    54: {
        "tier": "documented",
        "desc": (
            "2007 SDFL Non-Prosecution Agreement shielding Epstein and unnamed co-conspirators from federal "
            "prosecution. DOJ OPR (Nov. 2020, p. 169) recorded Acosta's unequivocal 'the answer is no' and found zero "
            "evidence Epstein was an intelligence asset or informant; Acosta denied the reported 'belonged to "
            "intelligence' remark in his Sept. 19, 2025 § 1001 interview (0/14 House Oversight witnesses testified to "
            "intelligence affiliation)."
        ),
    },
    57: {
        "rel": "oversaw_investigation",
        "tier": "documented",
        "desc": (
            "As Attorney General when Epstein died at MCC New York on August 10, 2019, Barr oversaw DOJ/BOP review, "
            "condemned 'serious irregularities,' and backed the official suicide ruling. DOJ OIG Report 23-085 (June "
            "2023) documented severe BOP negligence, falsified logs, broken DVR recording, and an unidentified orange "
            "figure while reaffirming suicide. Barr testified under oath before House Oversight on August 18, 2025."
        ),
    },
    69: {"rel": "alleged_asset_of"},
    79: {
        "tier": "speculative",
        "desc": (
            "Uncorroborated allegation by Terry Reed that Barr acted as CIA Director Casey's emissary to Governor "
            "Bill Clinton regarding Arkansas operations; unsubstantiated in primary records (Barr worked at CIA "
            "1973-1977, four years before Casey became DCI)."
        ),
    },
    80: {
        "tier": "documented",
        "desc": (
            "Epstein flight logs document 26+ flight legs aboard Epstein's aircraft (2002-2003) for Clinton Foundation "
            "travel. Flight logs do not show Clinton traveling to Little Saint James, and in his Feb. 27, 2026 sworn "
            "House Oversight deposition, Clinton testified he never saw any indication of abuse and categorically "
            "denied ever visiting Little Saint James."
        ),
    },
    88: {
        "tier": "documented",
        "desc": (
            "Appointed Acosta (who oversaw Epstein's 2007 NPA) as Secretary of Labor in 2017. A 2019 Daily Beast "
            "report alleged Acosta told transition officials Epstein 'belonged to intelligence,' which Acosta "
            "explicitly denied to DOJ OPR (Nov. 2020, p. 169) and in his Sept. 19, 2025 unsworn 18 U.S.C. § 1001 "
            "House Oversight interview."
        ),
    },
    97: {
        "tier": "documented",
        "desc": (
            "As SDFL U.S. Attorney, Acosta oversaw the 2007 NPA; DOJ OPR (Nov. 2020) found 'poor judgment' without "
            "professional misconduct and zero evidence Epstein was an intelligence asset (p. 169). Acosta denied the "
            "reported 'belonged to intelligence' claim in his Sept. 19, 2025 § 1001 interview."
        ),
    },
    108: {
        "desc": (
            "Les Wexner's name appeared on a 2019 internal FBI document listing potential co-conspirators in the "
            "Epstein investigation; Wexner has never been criminally charged and denied any knowledge of Epstein's "
            "crimes in his sworn Feb. 18, 2026 House Oversight deposition."
        ),
    },
    111: {
        "tier": "credible",
        "desc": (
            "Virginia Giuffre alleged in civil deposition testimony seeing Clinton on Little Saint James. Flight logs "
            "do not document Clinton visiting the island, and Clinton categorically denied ever visiting Little Saint "
            "James under oath in his Feb. 27, 2026 House Oversight deposition."
        ),
    },
    167: {"tier": "inference"},
    168: {"tier": "inference"},
    170: {
        "desc": (
            "Longstanding friendship dating to Maxwell's Oxford years; Maxwell introduced Andrew to Epstein, and they "
            "were frequently photographed together at royal events, Ascot, and society functions."
        ),
    },
    171: {"rel": "introduced"},
    176: {
        "desc": (
            "Epstein owned the ~7,500-acre deeded Zorro Ranch (plus ~1,200 leased state acres) near Stanley, New "
            "Mexico, where Annie Farmer testified she was abused (1996) and Virginia Giuffre alleged trafficking "
            "occurred."
        ),
    },
    220: {
        "rel": "connected_to",
        "desc": (
            "Social and financial associate of Jeffrey Epstein; Virginia Giuffre alleged in civil deposition "
            "testimony that she was trafficked to Dubin, an allegation Dubin has categorically denied (uncharged)."
        ),
    },
    225: {"rel": "employed"},
    228: {
        "desc": (
            "Social acquaintance of Epstein; a 1995 letter to President Clinton discussed Epstein, and Forester de "
            "Rothschild introduced Epstein to Alan Dershowitz (Ghislaine Maxwell stated she introduced Prince Andrew "
            "to Epstein)."
        ),
    },
    230: {"rel": "introduced"},
    252: {"rel": "hired"},
    268: {
        "rel": "funded",
        "year_start": 2004,
        "year_end": 2005,
        "desc": (
            "Epstein provided up to $1 million in 2004-2005 funding to help Jean-Luc Brunel launch MC2 Model "
            "Management (per USVI v. JPMorgan Exhibit 101)."
        ),
    },
    270: {
        "desc": (
            "Referred Harvey Weinstein to private intelligence firm Black Cube; acknowledged putting the producer in "
            "touch with the firm."
        ),
    },
    297: {
        "rel": "connected_to",
        "desc": (
            "Epstein's longtime executive assistant (2001-2019), named in the 2007 NPA (receiving federal immunity) "
            "and a 2019 internal FBI document alongside Maxwell. Groff has never been criminally charged and denied "
            "knowledge of Epstein's abuse in her June 9, 2026 unsworn 18 U.S.C. § 1001 House Oversight interview."
        ),
    },
    313: {
        "desc": (
            "Filed a federal CVRA petition on July 7, 2008 (as Jane Doe 1) challenging prosecutors' secret 2007 NPA "
            "without victim notification. Judge Kenneth Marra found a CVRA violation (Feb. 2019), reversed by the "
            "11th Circuit panel (Apr. 2020) and en banc (Apr. 2021, In re Wild); SCOTUS denied cert (2022)."
        ),
    },
    325: {
        "desc": (
            "Convicted Dec. 29, 2021 on 5 of 6 federal sex-trafficking counts; sentenced June 28, 2022 to 20 years "
            "imprisonment. Second Circuit affirmed Sept. 2024; SCOTUS denied certiorari Oct. 6, 2025 (No. 24-1073); "
            "Judge Paul A. Engelmayer denied her pro se 28 U.S.C. § 2255 petition Aug. 25, 2026."
        ),
    },
    392: {
        "desc": (
            "Co-founded the Heritage Foundation in 1973 with Edwin Feulner and Paul Weyrich. Used Coors beer fortune "
            "to build conservative policy infrastructure."
        ),
    },
    393: {
        "desc": (
            "Co-founded the Heritage Foundation in 1973 and served as its president until 2013 (and briefly in "
            "2017-2018); remained influential until his death on July 18, 2025."
        ),
    },
    396: {
        "desc": (
            "Reagan implemented Heritage Foundation's first Mandate for Leadership (1981). Edwin Feulner explicitly "
            "referenced this when launching Project 2025: 'the first time it all happened.'"
        ),
    },
    425: {
        "desc": (
            "Approximately 25% of the Heritage Foundation board during Project 2025's drafting were Bohemian Club "
            "members, including Heritage co-founder Edwin Feulner."
        ),
    },
    448: {
        "desc": (
            "Former JPMorgan executive (later Barclays CEO) Jes Staley connected to Desmond Shum's account of elite "
            "finance/intelligence networks."
        ),
    },
    464: {
        "desc": (
            "Served as a U.S. Army Medical Corps captain at Edgewood Arsenal (1953-1955) and directed the private "
            "Round Table Foundation in Maine; briefed defense/intelligence figures on parapsychology and brought Uri "
            "Geller to SRI for testing."
        ),
    },
    469: {
        "desc": (
            "CIA initiated remote viewing research at SRI International in 1972 (Project SCANATE) before transferring "
            "program management to Army INSCOM and DIA. Declassified in 1995, with ~89,000 pages (~12,000 files) "
            "released online via CIA CREST in 2017; the 1995 AIR review found statistical significance (Utts) alongside "
            "methodological/replication critiques (Hyman) and concluded remote viewing lacked proven operational "
            "utility."
        ),
    },
    473: {
        "desc": (
            "Co-developed Coordinate Remote Viewing (CRV) protocol at SRI. His April 27, 1973 Jupiter session log "
            "recorded ring-like features before Pioneer 10 (Dec. 1973) and Voyager 1's discovery of Jupiter's faint "
            "rings (March 1979); Puthoff & Targ's 1974 Nature paper reported separate trials (Price and Geller), not "
            "Swann's Jupiter session."
        ),
    },
    475: {
        "desc": (
            "Primary subject in CIA-funded SRI remote viewing experiments (1973-1975). SRI/CIA summaries record his "
            "Semipalatinsk coordinate session as matching certain site features, though independent verification vs. "
            "cuing remains disputed (credible tier for operational hit claims)."
        ),
    },
    476: {
        "desc": (
            "'Remote Viewer #001' in Army INSCOM's Grill Flame/Center Lane unit (1978-1984) and civilian SRI/SAIC "
            "contractor through 1995. Awarded the Legion of Merit in 1984 (documented); full military citation text "
            "is unauthenticated verbatim in public databases and specific operational RV claims remain at the "
            "credible tier."
        ),
    },
    487: {
        "desc": (
            "U.S. Army INSCOM (not DIA) commissioned Lt. Col. Wayne M. McDonnell's June 9, 1983 report ('Analysis and "
            "Assessment of Gateway Process,' CIA-RDP96-00788R001700210016-5), declassified in CIA's CREST archive in "
            "2003 without Page 25; Page 25 was recovered in April 2021 via the Monroe Institute and VICE "
            "(unauthenticated by CIA; credible tier)."
        ),
    },
    509: {
        "desc": (
            "Lead author of controversial Gunung Padang dating study published online in Archaeological Prospection "
            "(October 2023; retracted March 18, 2024 because radiocarbon soil dates were not reliably tied to "
            "anthropogenic features)."
        ),
    },
    612: {
        "desc": (
            "Tesla licensed his AC polyphase patents to Westinghouse (1888), enabling the company to champion "
            "alternating current. Tesla later renegotiated/forfeited his AC royalty rights in 1897 to help "
            "Westinghouse survive financial pressure."
        ),
    },
    615: {
        "desc": (
            "Authorizes the USPTO to impose patent secrecy orders when agencies deem disclosure detrimental to "
            "national security: 6,653 active orders as of FY2026 (123 new, 13 rescinded, 38 'John Doe'); 35 U.S.C. "
            "§§ 181, 183 provide administrative appeal and compensation-suit remedies."
        ),
    },
    622: {
        "desc": (
            "Prominent MIT-trained science writer and cold fusion advocate who defended Pons and Fleischmann until "
            "his May 14, 2004 murder in Norwich, CT (a solved landlord-tenant eviction retaliation, unrelated to cold "
            "fusion)."
        ),
    },
    626: {
        "desc": (
            "Claimed his patented water fuel cell achieved over-unity water splitting; in September 1996, Fayette "
            "County Common Pleas Court (Case No. CVH19930292) found Meyer liable for 'gross and egregious fraud' "
            "against investors. Died March 20, 1998 in Grove City, OH; Franklin County coroner ruled cerebral "
            "aneurysm (consistent with documented high blood pressure)."
        ),
    },
    637: {
        "desc": (
            "Petitioned the U.S. Department of Energy for a fresh cold fusion review in 2004. Mallove was murdered "
            "May 14, 2004 in Norwich, CT in a solved landlord-tenant eviction retaliation (Chad Schaffer and Mozelle "
            "Brown convicted; Candace Foster pled guilty to hindering/tampering), unrelated to his cold fusion "
            "advocacy."
        ),
    },
    733: {
        "desc": (
            "French prosecutors opened a preliminary investigation on August 23, 2019 — thirteen days after Epstein's "
            "August 10, 2019 death at MCC New York — examining Epstein's Paris apartment and French associates."
        ),
    },
    737: {
        "desc": (
            "Jean-Luc Brunel died by hanging in his cell at La Santé Prison in Paris on February 19, 2022, age 75, "
            "while awaiting trial on rape and sexual harassment charges arising from the French Epstein probe."
        ),
    },
    790: {
        "desc": (
            "July 7, 2020 NYDFS consent order ($150M fine) citing compliance failures on Epstein accounts, including "
            "more than $800,000 in cash withdrawals by Epstein's attorney (including recurring withdrawals below the "
            "$10,000 federal reporting threshold) and payments to Russian models."
        ),
    },
    796: {
        "desc": (
            "Deutsche Bank onboarded Epstein (2013-2018) immediately after JPMorgan Chase dropped him. JPMorgan "
            "settled for $365M combined in 2023 ($290M survivor class action + $75M USVI settlement); Deutsche Bank "
            "paid $225M combined ($150M NYDFS fine in 2020 + $75M survivor civil settlement in May 2023)."
        ),
    },
    799: {
        "desc": (
            "NIH funded EcoHealth Alliance's bat coronavirus research with the Wuhan Institute of Virology. HHS "
            "suspended EcoHealth and proposed debarment in May 2024; Biden's HHS finalized a 5-year federal debarment "
            "of both EcoHealth Alliance and Peter Daszak on January 17, 2025."
        ),
    },
    813: {
        "desc": (
            "Purdue's Dec. 12, 1995 FDA-approved OxyContin label (approved under review team leader Curtis Wright IV, "
            "who joined Purdue in 1998) stated delayed absorption was 'believed to reduce the abuse liability of a "
            "drug' — distinct from Purdue's later 'less than 1%' addiction-risk marketing claim (citing Porter & "
            "Jick 1980)."
        ),
    },
    818: {
        "desc": (
            "Conducted MKULTRA Subproject 68 psychic-driving and depatterning experiments at Allan Memorial Institute "
            "(McGill University, 1957-1964). In 1988 the CIA settled Orlikow v. United States ($750,000 across 9 "
            "plaintiffs); Canada paid $100,000 CAD ex gratia to 77 victims in 1992 without admitting liability; no "
            "formal apology has been issued, and the Quebec Superior Court authorized a survivors' class-action "
            "lawsuit in July 2025."
        ),
    },
    846: {
        "desc": (
            "Major General appointed Commander-in-Chief of the IRGC on June 13, 2025 (previously Commander of IRGC "
            "Ground Forces, 2009-2025). Killed in US/Israeli strikes on February 28, 2026 during Operation Epic Fury."
        ),
    },
    870: {
        "tier": "inference",
        "desc": (
            "Uncorroborated claim by heavily impeached former Israeli military intelligence (Aman) officer Ari "
            "Ben-Menashe (impeached by 1993 Bua Report and 1994 DOJ review) alleging Robert Maxwell worked with "
            "Israeli intelligence on PROMIS; Gordon Thomas drew heavily on Ben-Menashe rather than independent "
            "primary documents."
        ),
    },
    871: {
        "tier": "speculative",
        "desc": (
            "Uncorroborated single-source claim by heavily impeached former Aman officer Ari Ben-Menashe (impeached "
            "by 1993 Bua / 1994 DOJ reviews) alleging Ghislaine Maxwell recruited Epstein into Israeli intelligence; "
            "contradicted by DOJ OPR (Nov. 2020, p. 169) and the Nov. 2026 House Oversight Majority Report (0 of 14 "
            "witnesses testified to formal intelligence affiliation)."
        ),
    },
    872: {
        "tier": "credible",
        "desc": (
            "Ben-Menashe served in Israeli military intelligence (Aman, 1977-1987), verified by personnel records at "
            "his 1990 SDNY trial (acquitted of illegal arms dealing). He was not a Mossad officer, though Aman "
            "liaised with Mossad. Both the 1993 Bua Report and 1994 DOJ review heavily impeached his broader claims, "
            "quarantining his uncorroborated testimony as standalone proof."
        ),
    },
    874: {
        "tier": "speculative",
        "desc": (
            "Uncorroborated single-source claim by heavily impeached former Aman officer Ari Ben-Menashe (impeached "
            "by 1993 Bua / 1994 DOJ reviews) alleging Epstein operated an Israeli intelligence blackmail ring; "
            "contradicted by DOJ OPR (Nov. 2020, p. 169) and the Nov. 2026 House Oversight Majority Report (0 of 14 "
            "witnesses testified to formal intelligence affiliation)."
        ),
    },
    875: {
        "tier": "inference",
        "desc": (
            "Uncorroborated claim by heavily impeached witness Ari Ben-Menashe alleging Israeli intelligence "
            "backdoored PROMIS for distribution via Robert Maxwell. House Report 102-857 (1992) has zero references "
            "to Maxwell and did not prove a covert backdoor conspiracy; both the 1993 Bua Report and 1994 DOJ review "
            "rejected the conspiracy and heavily impeached Ben-Menashe."
        ),
    },
    881: {
        "desc": (
            "Rafi Eitan directed LAKAM (Bureau of Scientific Relations), overseeing the documented Jonathan Pollard "
            "espionage operation (1984-1985). Separate allegations of LAKAM involvement in backdooring PROMIS remain "
            "disputed and were rejected by the 1993 Bua Report and 1994 DOJ review."
        ),
    },
    882: {
        "tier": "inference",
        "desc": (
            "Disputed allegation by INSLAW and heavily impeached witness Ari Ben-Menashe that LAKAM obtained and "
            "backdoored PROMIS software. Unproven in primary records and rejected by the 1993 Bua Report and 1994 "
            "DOJ review."
        ),
    },
    884: {
        "tier": "inference",
        "desc": (
            "Disputed allegation relying heavily on impeached witness Ari Ben-Menashe that LAKAM distributed "
            "backdoored PROMIS via Robert Maxwell. House Report 102-857 has zero references to Maxwell, Bua (1993) "
            "and DOJ (1994) rejected the conspiracy, and 2017 FBI Vault Part 06 (AQ 105C-3262) refuted the "
            "Sandia-Maxwell PROMIS inference."
        ),
    },
    902: {
        "desc": (
            "Directed LAKAM (1981-1986), running the documented Jonathan Pollard U.S. Navy intelligence theft "
            "operation (1984-1985). Separate allegations of LAKAM involvement in PROMIS remain disputed and unproven "
            "in primary records."
        ),
    },
    948: {
        "desc": (
            "NSC staffer who coordinated covert Iran arms sales and Nicaraguan Contra funding. Convicted of 3 "
            "felonies (May 1989); convictions vacated on appeal in 1990 (910 F.2d 843) and dismissed in 1991 due to "
            "witnesses' exposure to his immunized congressional testimony."
        ),
    },
    980: {
        "desc": (
            "Popular umbrella term (Deborah Davis, 1979) for the CIA's Cold War media-asset network ('Mighty "
            "Wurlitzer'). In declassified CIA files, 'Project Mockingbird' was a narrower 1963 wiretap of two "
            "journalists; the Church Committee (1976) documented ~50 U.S. journalists/media employees."
        ),
    },
    981: {
        "tier": "credible",
        "desc": (
            "Carl Bernstein's landmark October 20, 1977 Rolling Stone investigation ('The CIA and the Media,' citing "
            "unnamed CIA sources — credible investigative journalism) reported 400+ U.S. journalists carried out CIA "
            "assignments over 25 years (popularly grouped under 'Operation Mockingbird,' distinct from the CIA's "
            "narrower 1963 'Project Mockingbird' wiretap)."
        ),
    },
    982: {
        "desc": (
            "The 1975-1976 Church Committee (Book I) documented CIA relationships with roughly 50 U.S. journalists "
            "and media employees (popularly grouped under 'Operation Mockingbird,' distinct from CIA's narrower 1963 "
            "'Project Mockingbird' wiretap of two journalists)."
        ),
    },
    1004: {
        "desc": (
            "Section 1078 of the FY2013 NDAA (P.L. 112-239, signed Jan. 2, 2013) lifted the 1948 ban on domestic "
            "dissemination of State/BBG foreign-audience materials upon request while explicitly retaining the "
            "statutory prohibition on spending funds to influence U.S. public opinion — though critics argue the "
            "firewall is hard to enforce in digital media."
        ),
    },
    1008: {
        "tier": "documented",
        "desc": (
            "Twitter Files documented regular FBI outreach flagging accounts and posts to Twitter moderation staff "
            "(alongside $3.4M in FBI payments that were statutorily mandated cost reimbursements under 18 U.S.C. "
            "§ 2706 for processing lawful legal process). The Supreme Court ruled 6-3 in Murthy v. Missouri (603 U.S. "
            "43, June 26, 2024) that plaintiffs lacked standing to trace moderation to coercion, while a March 2026 "
            "federal consent decree barred designated agencies from coercive speech pressure."
        ),
    },
    1009: {
        "tier": "credible",
        "desc": (
            "House Judiciary Weaponization reports (May & Dec. 2024) cited the Twitter Files to argue think tanks and "
            "university labs (including Atlantic Council DFRLab and Stanford Internet Observatory) acted as "
            "intermediaries between federal agencies and platforms — a characterization disputed by those "
            "institutions and CISA."
        ),
    },
    1029: {
        "desc": (
            "On September 10, 2001, Secretary Rumsfeld cited $2.3 trillion in unsupported DoD accounting adjustments "
            "(FY1999 DoD OIG report D-2000-179). Mandatory comprehensive DoD audits began in FY2018; the Pentagon has "
            "since logged 9 consecutive failed audits through November 2026 (FY2026, >$4.8T assets)."
        ),
    },
    1058: {
        "desc": (
            "Belgian convicted child abuser and murderer at the center of the 1996 Dutroux scandal. Co-defendant "
            "Michel Nihoul was acquitted of kidnapping and child-abuse charges at the 2004 Arlon trial (convicted "
            "only of drug trafficking and criminal association/fraud)."
        ),
    },
    1060: {
        "desc": (
            "The 1996 Dutroux Affair exposed catastrophic Belgian police and judicial failures; journalists and "
            "documentaries later compiled lists of up to 27 associates or potential witnesses who died around the "
            "case (not an official Verwilghen Commission finding; Belgian authorities rejected claims of an elite "
            "protection network as unsubstantiated)."
        ),
    },
    1095: {
        "desc": (
            "Central figure accused in the 1988-1990 Franklin credit-union/abuse allegations. Two separate 1990 grand "
            "juries (Douglas County and federal) concluded the child-trafficking claims were 'a carefully crafted "
            "hoax' and indicted accusers for perjury; in Feb. 1999, after incarcerated King failed to defend a civil "
            "suit (Case No. 4:91-cv-03037), Judge Warren Urbom entered a $1M default judgment for Paul Bonacci."
        ),
    },
    1096: {
        "desc": (
            "Accuser in the Franklin allegations. Two 1990 grand juries (Douglas County and federal) rejected the "
            "trafficking allegations as a 'carefully crafted hoax' and indicted Bonacci and Alisha Owen for perjury. "
            "In Feb. 1999, Judge Warren Urbom entered a $1M default judgment for Bonacci (Case No. 4:91-cv-03037) "
            "after incarcerated defendant Larry King failed to defend the suit."
        ),
    },
    1097: {
        "desc": (
            "Bonacci sued Larry King in federal court (Case No. 4:91-cv-03037); in February 1999, U.S. District Judge "
            "Warren Urbom entered a $1 million default judgment after incarcerated King failed to defend the suit "
            "(following two 1990 grand juries that had rejected the trafficking claims as a 'carefully crafted hoax')."
        ),
    },
    1100: {
        "desc": (
            "FBI investigated the Franklin credit-union embezzlement and abuse claims; both a Douglas County grand "
            "jury and a federal grand jury (1990) rejected the trafficking allegations as a 'carefully crafted hoax' "
            "and indicted accusers for perjury."
        ),
    },
    1107: {
        "tier": "credible",
        "desc": (
            "A 1987 U.S. Customs memo cited a source claiming the Tallahassee child-abuse inquiry became 'a CIA "
            "internal matter' and noted tangential family/Air America ties. A 1993 DOJ/FBI review found no "
            "substantiated CIA child-trafficking cover-up, and the 2019 FBI Vault release (324 pages) released the "
            "memos without confirming CIA operational direction."
        ),
    },
    1108: {
        "tier": "inference",
        "desc": (
            "A 1987 U.S. Customs memo recorded an allegation that the Tallahassee inquiry became 'a CIA internal "
            "matter'; the CIA denied operational involvement and a late-1993 DOJ/FBI review found no substantiated "
            "cover-up."
        ),
    },
    1116: {"tier": "inference"},
    1164: {
        "tier": "credible",
        "desc": (
            "Investigative historian Joseph Trento ('Prelude to Terror') reports BCCI provided financial "
            "infrastructure for Safari Club operations. Senate Print 102-140 (1992) documents Kamal Adham's dual role "
            "as former Saudi GID chief/CIA liaison and secret BCCI nominee for First American Bankshares, though it "
            "does not name the Safari Club."
        ),
    },
    1294: {
        "desc": (
            "Bigelow Aerospace Advanced Space Studies (BAASS) won the $22M DIA AAWSAP contract (2008-2010), "
            "commissioning 38 Defense Intelligence Reference Documents (DIRDs) — unclassified theoretical literature "
            "reviews on exotic propulsion, metamaterials, and spacetime metrics (not classified proof of warp drives)."
        ),
    },
    1306: {
        "tier": "credible",
        "desc": (
            "Attributed author of the 15-page typed notes from an alleged Oct. 16, 2002 meeting with Admiral Thomas "
            "Wilson. Authenticity is disputed: Wilson denied the meeting (including when interviewed by AARO for HRR "
            "Vol. 1), while Davis long declined comment before later stating in interviews that the notes were "
            "genuine."
        ),
    },
    1309: {"rel": "owned"},
    1412: {
        "rel": "dosed_by",
        "year_start": 1953,
        "year_end": 1953,
        "desc": (
            "Sidney Gottlieb (chief of the Chemical Division of CIA's Technical Services Staff) covertly dosed Fort "
            "Detrick U.S. Army scientist Frank Olson with LSD on November 19, 1953, nine days before Olson's fatal "
            "fall from Room 1018A (10th floor) of the Hotel Statler."
        ),
    },
    1417: {"rel": "collaborated_with"},
    1426: {"rel": "successor_of"},
    1427: {"rel": "successor_of"},
    1463: {
        "rel": "connected_to",
        "tier": "credible",
        "desc": (
            "Prosecuted by New Orleans DA Jim Garrison for allegedly conspiring with Oswald in the JFK assassination; "
            "acquitted by a New Orleans jury in March 1969 in under an hour."
        ),
    },
    1464: {
        "rel": "connected_to",
        "tier": "credible",
        "desc": (
            "Prosecuted by New Orleans DA Jim Garrison for allegedly conspiring with Guy Banister in the JFK "
            "assassination; acquitted by a New Orleans jury in March 1969 in under an hour."
        ),
    },
    1465: {
        "rel": "prosecuted_in",
        "tier": "documented",
        "desc": (
            "Prosecuted by New Orleans DA Jim Garrison for alleged conspiracy in the JFK assassination (1967-1969); "
            "acquitted by a jury in March 1969."
        ),
    },
    1497: {
        "rel": "investigated_by",
        "desc": "David Fravor's 2004 USS Nimitz UAP encounter was investigated by AATIP.",
    },
    1498: {
        "rel": "contracted_by",
        "desc": "DIA awarded Robert Bigelow's BAASS the $22M AAWSAP contract (2008-2010).",
    },
    1501: {"rel": "employed"},
    1502: {"rel": "employed"},
    1513: {"rel": "recruited_for"},
    1519: {
        "desc": (
            "Named in Epstein's 2007 federal Non-Prosecution Agreement dispute; Maxwell unsuccessfully argued through "
            "SCOTUS certiorari denial (Oct. 6, 2025) that the NPA's co-conspirator immunity clause barred her SDNY "
            "prosecution."
        ),
    },
    1520: {"rel": "business_partner"},
    1542: {"rel": "targeted"},
    1591: {
        "tier": "credible",
        "desc": (
            "Directed EcoHealth Alliance's NIH-funded bat coronavirus collaboration with the Wuhan Institute of "
            "Virology, which the 2024 House Select Subcommittee concluded met the definition of gain-of-function "
            "research (disputed by Daszak and NIH under P3CO criteria)."
        ),
    },
    1610: {
        "tier": "speculative",
        "desc": (
            "Uncorroborated allegation by Paul Bonacci linking the Franklin case to The Finders; two 1990 grand "
            "juries rejected the trafficking allegations as unfounded."
        ),
    },
    1643: {
        "desc": (
            "Multiple investigative accounts allege Robert Maxwell maintained intelligence ties to Mossad, MI6, and "
            "the KGB (unverified in primary Israeli records; PROMIS backdoor distribution claims remain unproven)."
        ),
    },
    1647: {
        "rel": "connected_to",
        "desc": (
            "Craig Spence arranged unauthorized late-night 1989 White House tours with adult male escorts (not "
            "minors) via a uniformed Secret Service officer, Reginald deGueldre — not personally hosted by President "
            "George H.W. Bush."
        ),
    },
    1653: {"tier": "inference"},
    1662: {
        "rel": "accused_by",
        "desc": (
            "Virginia Giuffre named Sarah Kellen in civil lawsuits as an alleged participant in Jeffrey Epstein's sex "
            "trafficking operation (Kellen received immunity under the 2007 NPA and has never been criminally "
            "charged)."
        ),
    },
    1663: {
        "rel": "accused_by",
        "desc": "Maria Farmer alleged Sarah Kellen participated in Jeffrey Epstein's abuse operation.",
    },
    1667: {"rel": "targeted"},
    1675: {
        "year_start": 1981,
        "year_end": 1984,
        "desc": (
            "As Commanding General of U.S. Army INSCOM (1981-1984), Stubblebine championed Army remote viewing units "
            "(Grill Flame and Center Lane), which were later transferred to DIA in 1986 (Sun Streak) and renamed "
            "Stargate in 1991."
        ),
    },
    1719: {
        "tier": "credible",
        "desc": (
            "Carl Bernstein's October 20, 1977 Rolling Stone investigation (credible investigative reporting citing "
            "unnamed CIA sources) reported 400+ U.S. journalists carried out CIA assignments over 25 years."
        ),
    },
    1720: {
        "tier": "credible",
        "desc": (
            "Carl Bernstein's October 1977 Rolling Stone article examined Frank Wisner's Cold War CIA media network "
            "('Mighty Wurlitzer,' popularly grouped under 'Operation Mockingbird')."
        ),
    },
    1748: {
        "rel": "connected_to",
        "tier": "credible",
        "desc": (
            "Named alongside Ghislaine Maxwell on an internal 2019 FBI document listing potential co-conspirators in "
            "the Epstein probe. Wexner has never been criminally charged and denied any knowledge of Epstein's crimes "
            "in his sworn February 18, 2026 House Oversight deposition."
        ),
    },
    1750: {
        "rel": "connected_to",
        "tier": "credible",
        "desc": (
            "Named alongside Jean-Luc Brunel on an internal 2019 FBI document listing potential co-conspirators in "
            "the Epstein probe. Wexner has never been criminally charged and denied any knowledge of Epstein's crimes "
            "in his sworn February 18, 2026 House Oversight deposition."
        ),
    },
    1751: {
        "rel": "connected_to",
        "tier": "credible",
        "desc": (
            "Named alongside Lesley Groff on an internal 2019 FBI document listing potential co-conspirators in the "
            "Epstein probe. Wexner has never been criminally charged and denied any knowledge of Epstein's crimes in "
            "his sworn February 18, 2026 House Oversight deposition."
        ),
    },
    1752: {"tier": "documented"},
    1761: {
        "desc": (
            "National Security Advisor convicted in April 1990 of 5 felonies in the Iran-Contra affair; convictions "
            "were vacated on appeal in November 1991 (951 F.2d 369) due to witnesses' exposure to his immunized "
            "congressional testimony."
        ),
    },
    1768: {"rel": "accused_by"},
    1770: {
        "rel": "responded_to",
        "tier": "documented",
        "desc": "Led New York City's municipal response as Mayor during the September 11, 2001 terrorist attacks.",
    },
    1771: {
        "desc": (
            "Fellow members of the Mega Group philanthropic network alongside Charles Bronfman and Ronald Lauder "
            "(Steinhardt co-founded Birthright Israel with Charles Bronfman, not Wexner)."
        ),
    },
    1773: {
        "rel": "accused_by",
        "desc": (
            "Virginia Giuffre named Nadia Marcinkova in civil court filings regarding Jeffrey Epstein's trafficking "
            "operation (Marcinkova was named in the 2007 NPA and never criminally charged)."
        ),
    },
    1792: {
        "year_start": 1973,
        "year_end": 1975,
        "desc": "Primary remote viewing subject in Project SCANATE / early SRI experiments (precursor to Project Stargate, 1973-1975).",
    },
    1793: {"year_start": 1973, "year_end": 1975},
    1794: {"year_start": 1973, "year_end": 1975},
    1795: {"year_start": 1973, "year_end": 1975},
    1796: {
        "year_start": 1973,
        "year_end": 1975,
        "desc": "Primary remote viewing subject in CIA-funded SRI experiments (Project SCANATE, 1973-1975) until his sudden death in July 1975.",
    },
    1805: {
        "tier": "credible",
        "year_start": 1953,
        "year_end": 1955,
        "desc": (
            "Served as a U.S. Army Medical Corps captain at Edgewood Arsenal (1953-1955), researching psychotropic "
            "plants and parapsychology and briefing defense/intelligence circles in an ecosystem overlapping MKULTRA "
            "(note: MKULTRA Subproject 58 funded R. Gordon Wasson, not Puharich)."
        ),
    },
    1826: {
        "desc": (
            "Prescott Bush became vice-president of W. A. Harriman & Co. (founded by W. Averell Harriman) in 1926, "
            "hired by its president — Bush's father-in-law, George Herbert Walker — before the 1931 Brown Brothers "
            "Harriman merger."
        ),
    },
    1828: {"swap_endpoints": True},
    1829: {"tier": "inference"},
    1900: {"year_start": 1978},
    1901: {"year_start": 1978},
    1902: {"year_start": 1978},
    1908: {
        "rel": "connected_to",
        "tier": "credible",
        "desc": "Consulted for BAASS/AAWSAP and helped design its Capella UAP data warehouse (did not create AATIP).",
    },
    1923: {
        "rel": "sued_by",
        "year_start": 1998,
        "year_end": 2004,
        "desc": (
            "Sued by Monsanto for patent infringement; in 2004, the Supreme Court of Canada ruled 5-4 (Monsanto "
            "Canada Inc. v. Schmeiser) that Schmeiser infringed by intentionally saving and replanting 95-98% Roundup "
            "Ready canola, while awarding Monsanto $0 in profits/damages."
        ),
    },
    1932: {
        "tier": "inference",
        "desc": "Uncorroborated claim by Ari Ben-Menashe (heavily impeached by 1993 Bua Report and 1994 DOJ review) alleging Israeli intelligence backdoored PROMIS.",
    },
    1933: {
        "tier": "inference",
        "desc": "Uncorroborated claim by Ari Ben-Menashe (heavily impeached by 1993 Bua Report and 1994 DOJ review) regarding collaboration with Rafi Eitan on PROMIS.",
    },
    1975: {"rel": "testified_with"},
    1976: {"rel": "testified_with"},
    1977: {"rel": "testified_before"},
    1979: {
        "desc": (
            "Assisted with FY2023 NDAA UAP whistleblower reporting language (enacted Dec. 2022), and his July 2023 "
            "congressional testimony accelerated the FY2024 NDAA Schumer-Rounds UAP Disclosure Act (S.Amdt. 797)."
        ),
    },
    1980: {"tier": "credible"},
    2046: {
        "desc": (
            "Never worked for AATIP; as former Deputy Assistant Secretary of Defense for Intelligence, Mellon helped "
            "bring AATIP and Navy UAP videos to public and congressional attention in 2017."
        ),
    },
    2053: {
        "rel": "connected_to",
        "desc": "Sean Parker introduced Mark Zuckerberg to Peter Thiel, who became Facebook's first outside investor ($500K, 2004).",
    },
    2065: {
        "year_start": 1956,
        "year_end": 1964,
        "desc": (
            "Served as chairman of the supervisory board of Bayer AG from 1956 to 1964, six years after his early "
            "release from Landsberg prison following his Nuremberg IG Farben conviction."
        ),
    },
    2135: {
        "rel": "connected_to",
        "tier": "documented",
        "desc": (
            "As Prime Minister, Netanyahu authorized Israel's June 2025 Operation Rising Lion strikes on Iran, which "
            "preceded and coordinated with the U.S. Operation Midnight Hammer strikes (June 21-22, 2025) on Natanz, "
            "Fordow, and Isfahan."
        ),
    },
    2144: {
        "desc": (
            "Confirmed Secretary of Defense (51-50, VP tie-break). On September 5, 2025 (announced August 25), Trump "
            "signed Executive Order 14347 authorizing secondary use of the 'Department of War' / 'Secretary of War' "
            "titles."
        ),
    },
    2159: {
        "tier": "documented",
        "desc": (
            "The 1994 Budapest Memorandum's security assurances for Ukraine (not legally binding guarantees) were "
            "violated by Russia's 2014 Crimea annexation and 2022 full-scale invasion after Ukraine surrendered its "
            "nuclear arsenal."
        ),
    },
    2167: {
        "desc": (
            "Led the U.S. DOGE Service (EO 14158) as Senior Advisor / Special Government Employee from January 20 to "
            "May 30, 2025 (initially alongside Vivek Ramaswamy). USDS operated inside the EOP until its statutory "
            "18-month sunset on July 4, 2026, while major federal litigation (AFGE v. OPM, Does 1-26 v. Musk, New "
            "York v. Trump, and USDS v. CREW at SCOTUS) continued through late 2026."
        ),
    },
    2169: {
        "tier": "documented",
        "desc": (
            "Served as 87th U.S. Attorney General (Feb. 2025 - April 2, 2026). Oversaw initial DOJ Epstein Files "
            "Transparency Act releases (~3.5M of ~6M pages Dec. 2025-Jan. 2026) and co-signed the Feb. 14, 2026 Sec. "
            "3 report with DAG Todd Blanche. Fired by President Trump on April 2, 2026."
        ),
    },
    2170: {
        "tier": "documented",
        "desc": (
            "As Attorney General (Feb. 2025 - April 2, 2026), Bondi oversaw initial DOJ Epstein Files Transparency "
            "Act releases (~3.5M of ~6M pages Dec. 19, 2025 - Jan. 30, 2026) and co-signed the Feb. 14, 2026 Section "
            "3 Politically Exposed Persons list (explicitly disclaiming that inclusion carries no allegation of "
            "wrongdoing). Subpoenaed March 4, 2026; appeared as former AG for a voluntary unsworn transcribed "
            "interview (18 U.S.C. § 1001) before House Oversight on May 29, 2026."
        ),
    },
    2183: {
        "desc": (
            "Designated Chairman of the Federal Communications Commission by President Trump on January 20, 2025 "
            "(already a sitting Senate-confirmed commissioner since 2017; no new Senate confirmation vote required)."
        ),
    },
    2185: {
        "desc": (
            "Designated sitting FCC Commissioner Brendan Carr as FCC Chairman on January 20, 2025 (no new Senate "
            "confirmation required; previously appointed Commissioner by Trump in 2017 and reconfirmed in 2020)."
        ),
    },
    2193: {
        "desc": (
            "Trump sued CBS for $10 billion over alleged deceptive editing of a Kamala Harris 60 Minutes interview "
            "(Oct. 2024). Paramount Global settled for $16 million on July 2, 2025 (no apology) — three weeks before "
            "the FCC approved the Paramount-Skydance merger on July 24, 2025 (closed Aug. 7, 2025). CBS cancelled The "
            "Late Show with Stephen Colbert on July 18, 2025. Skydance subsequently acquired Warner Bros. Discovery "
            "for $110.9B on Oct. 6, 2026."
        ),
    },
    2219: {
        "desc": (
            "As Deputy Attorney General, Blanche personally conducted a two-day, nine-hour proffer interview with "
            "Maxwell at the U.S. Attorney's Office in Tallahassee, Florida, on July 24-25, 2025 (one week prior to "
            "her August 1, 2025 transfer from FCI Tallahassee to FPC Bryan, Texas). Redacted transcripts (329 pages) "
            "were released August 22, 2025. Also signed the DOJ motion to unseal Maxwell grand jury materials; on "
            "November 18, 2026, House Oversight Ranking Member Rep. Robert Garcia issued a Federal Records Act "
            "preservation demand regarding EFTA compliance and Maxwell's transfer."
        ),
    },
    2230: {
        "desc": (
            "While Summers also appeared in DOJ EFTA releases, his Nov. 2025 Harvard leave and OpenAI board "
            "resignation were triggered earlier by House Oversight estate emails (he is retiring at the end of the "
            "2025-26 academic year)."
        ),
    },
    2239: {
        "desc": (
            "Ghislaine Maxwell appeared via closed-door virtual deposition from FPC Bryan before the House Oversight "
            "Committee on February 9, 2026, invoking the Fifth Amendment on every substantive question while counsel "
            "signaled willingness to testify if granted clemency."
        ),
    },
    2241: {
        "desc": (
            "Ghislaine Maxwell's February 9, 2026 closed-door virtual House Oversight deposition preceded Les "
            "Wexner's February 18, 2026 sworn deposition before the same committee by nine days."
        ),
    },
    2246: {
        "desc": (
            "Appeared in DOJ EFTA releases; reconciled Senate Finance and House Oversight records document $158M-"
            "$170M in personal tax/estate-planning fees paid by Black to Epstein (uncharged; sat for June 26, 2026 "
            "unsworn 18 U.S.C. § 1001 interview)."
        ),
    },
    2250: {
        "desc": (
            "Goldman Sachs Chief Legal Officer who resigned February 12, 2026 following DOJ EFTA disclosures; sat for "
            "a July 15, 2026 voluntary unsworn transcribed interview (18 U.S.C. § 1001) before the House Oversight "
            "Committee (denied knowledge of Epstein's crimes; uncharged)."
        ),
    },
    2308: {"rel": "obstructed"},
    2323: {
        "year_start": 1913,
        "year_end": 1935,
        "desc": (
            "John D. Rockefeller's General Education Board (GEB, a separate philanthropy from the Rockefeller "
            "Foundation chartered in 1913) hired Flexner in 1913 and distributed over $91 million (1919-1960) to "
            "implement the Carnegie-commissioned 1910 Flexner Report, reshaping U.S. medical education around a "
            "laboratory-clinical biomedical model."
        ),
    },
    2333: {
        "desc": (
            "FDA obtained an FDCA misbranding injunction against Reich's orgone accumulators (upheld in Reich v. "
            "United States, 239 F.2d 134 [1957]) and burned his publications twice — August 23, 1956 and March 17, "
            "1960; Reich died in federal prison in 1957."
        ),
    },
    2338: {
        "desc": (
            "CIA Technical Services Staff (under Sidney Gottlieb) procured LSD from Sandoz (after aborting a planned "
            "$240,000 purchase of 10 kg in 1953 and later funding domestic synthesis via Eli Lilly) and supplied "
            "George Hunter White's Operation Midnight Climax safe houses (1955-1965)."
        ),
    },
    2342: {
        "desc": (
            "Confirmed NIH Director in March 2025. Co-author of the Great Barrington Declaration and prominent critic "
            "of COVID-19 lockdowns and mandates; placed on Twitter's internal 'Trends Blacklist' during the pandemic."
        ),
    },
    2345: {
        "desc": "Served as FDA Commissioner under HHS Secretary RFK Jr. until resigning May 12, 2026.",
    },
    2350: {
        "desc": (
            "HHS oversees the National Institutes of Health; in March 2025, Great Barrington Declaration co-author "
            "Dr. Jay Bhattacharya (prominent critic of COVID-19 lockdowns and mandates) was confirmed as NIH Director."
        ),
    },
    2351: {
        "desc": (
            "CDC tracked the 2025 U.S. measles outbreak reaching 2,289 confirmed cases across 44 states (largest "
            "since 1994), including 762 cases and 2 deaths in Texas plus 1 death in New Mexico."
        ),
    },
    2354: {
        "desc": (
            "HHS suspended EcoHealth Alliance and proposed debarment in May 2024; Biden's HHS finalized a 5-year "
            "federal debarment of both EcoHealth Alliance and Peter Daszak on January 17, 2025, which remained in "
            "force under HHS Secretary Robert F. Kennedy Jr."
        ),
    },
    2459: {
        "rel": "financial_connection",
        "tier": "credible",
        "desc": (
            "On September 25, 2025, a Paris court convicted Nicolas Sarkozy of criminal conspiracy (association de "
            "malfaiteurs) over aides' efforts to seek illicit 2007 campaign financing from Gaddafi's regime, while "
            "acquitting him of passive corruption and direct illegal campaign financing for lack of proof the alleged "
            "€50M reached his campaign. On November 30, 2026, the Paris Court of Appeal upheld the criminal "
            "conspiracy conviction (5-year sentence, €100K fine, 5-year office ban, €5M damages) and maintained both "
            "acquittals; enforcement is suspended pending appeal to the Court of Cassation."
        ),
    },
    2462: {
        "year_start": 2013,
        "year_end": 2026,
        "desc": (
            "Under Nicolás Maduro (2013-2026, until his January 3, 2026 capture in Operation Absolute Resolve), PDVSA "
            "suffered severe production collapse and U.S. sanctions; acting president Delcy Rodríguez later negotiated "
            "2026 oil and security pacts with Washington."
        ),
    },
    2496: {
        "year_start": 1991,
        "year_end": 1995,
        "desc": (
            "SAIC took over the Stargate remote viewing research contract from SRI International in 1991 under "
            "physicist Edwin May, operating the research program for DIA until termination in 1995 (while DIA managed "
            "the separate operational unit at Fort Meade)."
        ),
    },
    2512: {
        "desc": (
            "The Department of Defense has logged nine consecutive failed department-wide audits from FY2018 through "
            "November 2026 (FY2026, >$4.8T in assets; 14 of 25 sub-entities passed; statutory clean-audit deadline "
            "FY2028)."
        ),
    },
    2540: {
        "desc": (
            "The Church Committee's 1975 report 'Alleged Assassination Plots Involving Foreign Leaders' revealed "
            "ZR/RIFLE and CIA assassination plots, prompting President Ford's Executive Order 11905 (1976) banning "
            "political assassinations (later reaffirmed in EO 12036 and EO 12333)."
        ),
    },
    2552: {
        "desc": (
            "Following 1995 declassification and the AIR review (Utts found statistical significance; Hyman cited "
            "methodological/replication flaws; AIR concluded remote viewing lacked proven operational utility), "
            "~89,000 pages (~12,000 files) were released online via CIA CREST in 2017."
        ),
    },
    2553: {
        "desc": (
            "Bayer inherited Roundup litigation via its $63B Monsanto acquisition (2018), settling for $10.9B in 2020 "
            "before winning a 7-2 SCOTUS FIFRA preemption ruling in Monsanto Co. v. Durnell (June 25, 2026) alongside "
            "a $7.25B nationwide class settlement (2026)."
        ),
    },
    2554: {
        "desc": (
            "Roundup glyphosate litigation triggered Bayer's 2020 $10.9B settlement, SCOTUS's 7-2 FIFRA preemption "
            "ruling in Monsanto Co. v. Durnell (June 25, 2026), and Bayer's $7.25B nationwide class settlement (2026)."
        ),
    },
    2559: {
        "tier": "documented",
        "desc": (
            "Section 735 of H.R. 933 (2013), officially the 'Farmer Assurance Provision,' introduced by Sen. Roy "
            "Blunt; required USDA to allow continued planting of genetically engineered crops during judicial review "
            "until expiring September 2013."
        ),
    },
    2565: {
        "desc": (
            "Approximately 100,000 plaintiffs alleged Monsanto/Bayer's Roundup herbicide caused non-Hodgkin lymphoma. "
            "First verdict (Johnson v. Monsanto, 2018) awarded $289M (reduced to $78.5M by the trial court and $20.5M "
            "on appeal in 2020). Bayer settled for $10.9B in 2020, won a 7-2 SCOTUS FIFRA preemption ruling in "
            "Monsanto Co. v. Durnell (June 25, 2026), and reached a $7.25B nationwide class settlement (2026)."
        ),
    },
    2568: {
        "desc": (
            "Lancashire Police (not the Metropolitan Police) confirmed after Cyril Smith's 2010 death that they had "
            "received multiple abuse complaints decades earlier, later reviewed under Operation Yewtree and IICSA; "
            "the Crown Prosecution Service confirmed Smith should have been prosecuted."
        ),
    },
    2570: {"year_start": 2012, "year_end": 2015},
    2574: {
        "desc": (
            "In August 2019, the CDC ordered USAMRIID at Fort Detrick to halt select-agent research after inspection "
            "found failures in wastewater decontamination systems (resumed April 2020)."
        ),
    },
    2588: {
        "desc": (
            "Section 1078 of the FY2013 NDAA (P.L. 112-239, enacted Jan. 2, 2013) lifted the 1948 domestic "
            "dissemination ban upon request while explicitly retaining the statutory bar against spending funds to "
            "influence U.S. public opinion, drawing debate alongside the earlier Pentagon Military Analyst Program."
        ),
    },
    2595: {
        "desc": (
            "Robert Maxwell died November 5, 1991 off his yacht Lady Ghislaine (ruled heart attack and accidental "
            "drowning by Spanish authorities) and was buried on the Mount of Olives with Israeli intelligence "
            "officials attending. Former Israeli military intelligence (Aman) officer Ari Ben-Menashe (heavily "
            "impeached by 1993 Bua / 1994 DOJ reviews) and secondary authors have speculated about Mossad involvement."
        ),
    },
    2599: {
        "rel": "headquartered",
        "desc": (
            "Wright-Patterson Air Force Base in Dayton, Ohio served as headquarters of Project Blue Book (1952-1969), "
            "the U.S. Air Force's official study of UFOs, and housed the Foreign Technology Division."
        ),
    },
    2604: {
        "desc": (
            "Department of Defense (operating under the authorized 'Department of War' secondary title via EO 14347, "
            "Sept. 5, 2025) launched PURSUE at war.gov/ufo, publishing 8 tranches through November 20, 2026."
        ),
    },
    2608: {
        "desc": (
            "NASA contributed Apollo-era transcripts, photos, and astronaut audio reels to early PURSUE tranches (8 "
            "total through Nov. 20, 2026); space historian Robert Pearlman noted the transcripts/photos were public "
            "for decades while the digitized audio reels were newly posted."
        ),
    },
    2614: {
        "desc": (
            "Secretary of Defense Pete Hegseth adopted 'Secretary of War' / 'Department of War' as authorized "
            "secondary titles under Executive Order 14347 (September 5, 2025)."
        ),
    },
    2620: {
        "desc": (
            "NASA Administrator Jared Isaacman highlighted NASA Apollo materials in early PURSUE tranches (8 total "
            "through Nov. 20, 2026); historian Robert Pearlman documented the photos/transcripts were already public "
            "while the audio reels were newly released."
        ),
    },
    2624: {
        "desc": (
            "Former DASD Christopher Mellon critiqued PURSUE's scope and AARO's delayed reporting (AARO subsequently "
            "released its FY2025 Consolidated Annual Report on July 20, 2026, while HRR Vol. 2 remained unreleased as "
            "of Nov. 2026)."
        ),
    },
    2637: {
        "desc": (
            "Confirmed by the U.S. Senate as NASA Administrator on December 17, 2025 (67-30 vote; sworn in December "
            "18, 2025). Founder/CEO of Shift4 Payments; commanded the Inspiration4 (2021) and Polaris Dawn (2024) "
            "SpaceX missions."
        ),
    },
    2639: {
        "desc": (
            "Spoke alongside bipartisan lawmakers at the June 9, 2026 Capitol UAP press conference, making unsworn "
            "allegations of hidden 'slush funds' and 'sentient plasma life' (denied by the Pentagon)."
        ),
    },
    2644: {
        "desc": (
            "NARA's UAP Records Collection (RG-615) was mandated under the FY2024 NDAA statutory UAP provisions "
            "(NASA submitted zero records, stating UAP records belong to DoD); the House subsequently passed the full "
            "UAP Disclosure Act for the first time in H.R. 8800 on July 22, 2026."
        ),
    },
    2646: {
        "desc": (
            "NSA published its May 2026 UAP FOIA release on or around May 18, 2026 — falling between PURSUE Tranche 1 "
            "(May 8, 2026) and Tranche 2 (May 22, 2026)."
        ),
    },
}

# =============================================================================
# 8. SOURCE UPDATES (fixing 404s, wrong slugs, fabricated refs, stale titles)
# =============================================================================
SOURCE_UPDATES = {
    9: {
        "title": "Unverified FBI CHS Tip on Epstein (Oct. 2020 — Uncorroborated; Contradicted by DOJ OPR p. 169 & Nov. 2026 House Oversight 0/14 Witness Record)",
    },
    21: {
        "title": "House Committee on the Judiciary — The INSLAW Affair (House Report 102-857, Sept. 10, 1992)",
        "url": "https://archive.org/details/InslawAffairInvestigativeReport",
        "year": 1992,
    },
    25: {
        "title": "Elliot L. Richardson — Letter & Submission to Independent Counsel Kenneth Starr on INSLAW (Feb. 7, 1995, NARA 70105136)",
        "author": "Elliot L. Richardson",
        "year": 1995,
    },
    125: {
        "title": "DOJ Office of the Inspector General — Investigation and Review of the Federal Bureau of Prisons' Custody, Care, and Supervision of Jeffrey Epstein at MCC New York (Report 23-085, June 2023)",
        "url": "https://oig.justice.gov/sites/default/files/reports/23-085.pdf",
        "year": 2023,
    },
    238: {
        "url": "https://archive.org/details/reportofpresiden1987unse",
    },
    277: {
        "url": "https://www.goodreads.com/book/show/411848.Robert_Maxwell_Israel_s_Superspy",
    },
    280: {"url": "https://en.wikipedia.org/wiki/Robert_Maxwell"},
    291: {"url": ""},
    292: {"url": ""},
    297: {"url": ""},
    299: {"url": "https://en.wikipedia.org/wiki/Mirror_Group_Newspapers"},
    300: {"url": ""},
    306: {"url": "https://nsarchive2.gwu.edu/NSAEBB/NSAEBB407/"},
    309: {"url": "https://irp.fas.org/congress/1994_rpt/ssci_ames.htm"},
    311: {
        "title": "House Judiciary Committee — The INSLAW Affair: Investigative Report (House Report 102-857, Sept. 10, 1992)",
        "url": "https://archive.org/details/InslawAffairInvestigativeReport",
    },
    315: {"url": "https://en.wikipedia.org/wiki/Ari_Ben-Menashe"},
    330: {
        "title": "Shabtai Shavit — Biographical Overview (Mossad Director 1989-1996, d. Sept. 5, 2023)",
        "url": "https://en.wikipedia.org/wiki/Shabtai_Shavit",
        "source_type": "other",
        "year": 2023,
    },
    346: {"url": ""},
    483: {"url": "https://archive.org/details/the-cia-and-the-media-carl-bernstein"},
    513: {
        "title": "FY2013 National Defense Authorization Act — Public Law 112-239, Section 1078 (Smith-Mundt Modernization, enacted Jan. 2, 2013)",
        "url": "https://www.govinfo.gov/content/pkg/PLAW-112publ239/pdf/PLAW-112publ239.pdf",
        "year": 2013,
    },
    515: {"url": "https://www.nytimes.com/2008/04/20/washington/20generals.html"},
    551: {"url": "https://oversight.house.gov/wp-content/uploads/2024/12/2024.12.04-SSCP-FINAL-REPORT-ANS.pdf"},
    554: {"url": "https://www.supremecourt.gov/opinions/23pdf/23-124_8nk0.pdf"},
    566: {
        "title": "The Canadian Encyclopedia — MKULTRA (Allan Memorial Institute; 1992 ex gratia settlement; 2025 Quebec class-action authorization)",
        "url": "https://www.thecanadianencyclopedia.ca/en/article/mkultra",
        "year": 2025,
    },
    574: {"url": "https://www.fda.gov/industry/fda-user-fee-programs/prescription-drug-user-fee-amendments"},
    631: {
        "url": "https://web.archive.org/web/20130501130739/http://www.newamericancentury.org/RebuildingAmericasDefenses.pdf",
    },
    741: {
        "title": "CIA STAR GATE collection — ~89,000 declassified pages (~12,000 files) on remote viewing programs (1995 declassification / 2017 CREST release)",
    },
    745: {
        "title": "VICE — Found: Page 25 of the U.S. Army INSCOM Gateway Process Report (recovered via Monroe Institute, April 2021; unauthenticated by CIA)",
        "url": "https://www.vice.com/en/article/found-page-25-of-the-cias-gateway-report-on-astral-projection/",
    },
    748: {
        "url": "https://www.newdualism.org/papers/H.Puthoff/CIA-Initiated%20Remote%20Viewing%20At%20Stanford%20Research%20Institute.htm",
    },
    751: {
        "title": "Pat Price — SRI remote viewing of Soviet military installations (declassified SRI/CIA summaries; independent verification disputed)",
    },
    761: {"url": ""},
    783: {
        "title": "38 DIRDs (Defense Intelligence Reference Documents) — unclassified theoretical literature reviews commissioned by AAWSAP/DIA",
    },
    784: {
        "title": "Wilson-Davis Memo — 15-page typed notes attributed to Dr. Eric Davis (Oct. 16, 2002; authenticity disputed, denied by Adm. Wilson)",
    },
    852: {
        "title": "Paul A. Bonacci v. Lawrence E. King, Case No. 4:91-cv-03037 (D. Neb., Feb. 1999) — $1M Default Judgment by Judge Warren K. Urbom",
        "url": "https://en.wikipedia.org/wiki/Franklin_child_prostitution_ring_allegations#Bonacci_lawsuit",
    },
    1116: {
        "title": "Federation of American Scientists — Invention Secrecy Statistics (annual secrecy order counts through FY2026: 6,653 active orders)",
        "year": 2026,
    },
    1126: {
        "title": "Fayette County Common Pleas Court — Case No. CVH19930292 (Sept. 1996 civil judgment finding 'gross and egregious fraud' on Stanley Meyer's water fuel cell)",
    },
    1151: {
        "title": "Angela Dellafiora Ford — DIA remote viewer (1989 Charles Jordan session; operational contribution debated in 1995 AIR review)",
    },
    1399: {"url": "https://en.wikipedia.org/wiki/Jordan_Maxwell"},
    1415: {"url": "https://archive.org/details/medicaleducation00flexiala"},
    2022: {"url": "https://archive.org/details/the-cia-and-the-media-carl-bernstein"},
    2028: {"url": "https://en.wikipedia.org/wiki/Paramount_Skydance"},
    2239: {"url": "https://ufotimeline.com/1978/11/gordon-cooper/"},
    2301: {"url": "https://www.senate.gov/legislative/LIS/roll_call_votes/vote1191/vote_119_1_00052.htm"},
    2309: {
        "title": "Biden HHS Finalizes 5-Year Federal Debarment of EcoHealth Alliance and Peter Daszak (Jan. 17, 2025)",
        "url": "https://en.wikipedia.org/wiki/EcoHealth_Alliance",
        "year": 2025,
    },
    2311: {"url": "https://oversight.house.gov/wp-content/uploads/2024/12/2024.12.04-SSCP-FINAL-REPORT-ANS.pdf"},
    2312: {
        "title": "Purdue Pharma & Sackler $7.4 Billion Reorganization Plan (Effective May 1, 2026; post-Harrington v. Purdue Pharma)",
        "url": "https://en.wikipedia.org/wiki/Harrington_v._Purdue_Pharma_L.P.",
        "year": 2026,
    },
    2313: {
        "title": "Monsanto Co. v. Durnell (SCOTUS 7-2 FIFRA Preemption, June 25, 2026) & Bayer $7.25B Roundup Class Settlement (2026)",
        "url": "https://en.wikipedia.org/wiki/Monsanto_Co._v._Durnell",
        "year": 2026,
    },
    2316: {"url": "https://archive.org/details/medicaleducation00flexiala"},
    2317: {"url": "https://archive.org/details/rockefellermedic00browrich"},
    2332: {"url": ""},
    2333: {"url": ""},
    2338: {"url": "https://www.supremecourt.gov/opinions/23pdf/23-124_8nk0.pdf"},
    2415: {"url": "https://www.usaspending.gov/award/CONT_IDV_W519TC25D0039_9700"},
    2416: {
        "title": "Nicolas Sarkozy Libya Trial & Nov. 30, 2026 Paris Court of Appeal Verdict (Criminal Conspiracy Upheld; Acquitted of Corruption & Direct Campaign Financing)",
        "url": "https://en.wikipedia.org/wiki/Nicolas_Sarkozy",
        "year": 2026,
    },
    2614: {"url": "https://www.dodig.mil/Reports/Audits-and-Evaluations/"},
    2616: {
        "url": "https://web.archive.org/web/20130501130739/http://www.newamericancentury.org/RebuildingAmericasDefenses.pdf",
    },
    2635: {"url": "https://en.wikipedia.org/wiki/Stargate_Project_(U.S._Army_unit)"},
    2638: {
        "title": "Wikisource — Analysis and Assessment of Gateway Process (Lt. Col. Wayne M. McDonnell, U.S. Army INSCOM, June 9, 1983)",
        "url": "https://en.wikisource.org/wiki/Analysis_and_Assessment_of_Gateway_Process",
    },
    2669: {
        "title": "Smith-Mundt Modernization Act — Wikipedia (FY2013 NDAA §1078 — lifted domestic dissemination ban upon request while retaining domestic-influence firewall)",
    },
    2900: {
        "title": "Official DoW PURSUE Portal (war.gov/ufo — 8 tranches through Nov. 20, 2026; distinct from May 2026 aliens.gov parody)",
        "url": "https://www.war.gov/ufo/",
    },
    2910: {
        "title": "Fox News — UFO whistleblower David Grusch & bipartisan lawmakers at June 9, 2026 Capitol UAP press conference",
        "url": "https://www.foxnews.com/politics/ufo-whistleblower-claims-billions-secret-spending-hidden-from-congress",
    },
    2911: {"url": "https://defensescoop.com/2026/02/25/hegseth-ufo-disclosure-trump-aaro-uap-caseload/"},
    2913: {"url": "https://www.space.com/space-exploration/search-for-life/not-a-big-reveal-apollo-ufo-images-have-been-public-for-decades"},
    2917: {"url": "https://www.cbsnews.com/news/ufo-files-pentagon-3rd-release-documents-videos/"},
    2932: {"url": "https://www.nsa.gov/Helpful-Links/NSA-FOIA/Declassification-Transparency-Initiatives/Historical-Releases/UFO/"},
    2935: {"url": "https://defensescoop.com/2025/12/10/uap-ufo-military-intercepts-north-america-fy-2026-ndaa/"},
    2936: {"url": "https://www.cbsnews.com/news/ufo-files-pentagon-3rd-release-documents-videos/"},
}

# P0 disinformation / fabricated sources to remove completely (ON DELETE CASCADE cleans link tables)
SOURCE_DELETES = [
    140,   # Russian Pravda EU disinformation site (news-pravda.com)
    310,   # GAO/GGD-92-3 (prison building costs mislabeled as INSLAW/Israel)
]

# Mislinked source unlinks
ENTITY_SOURCE_UNLINKS = [
    (57, 1907),   # Kevin Warsh Wiki off Deutsche Bank
    (3, 21),      # H. Rpt. 102-857 (0 hits on Maxwell) off Robert Maxwell
]
REL_SOURCE_UNLINKS = [
    (53, 23),     # Palantir SEC filings off Leon Black -> Apollo
    (3, 21),      # H. Rpt. 102-857 off Robert Maxwell -> PROMIS
    (40, 21),     # H. Rpt. 102-857 off Robert Maxwell -> Mossad
    (168, 21),    # H. Rpt. 102-857 off Eitan -> PROMIS (Maxwell context)
    (884, 311),   # H. Rpt. 102-857 off LAKAM -> Robert Maxwell
]

# Canonical source links to ensure
ENTITY_SOURCE_LINKS = [
    (57, 373), (57, 374), (57, 375), (57, 382),
    (21, 1), (21, 236),
    (54, 1), (54, 236),
    (55, 1), (55, 236),
    (20, 1), (20, 236),
    (19, 1), (19, 236),
    (26, 311), (103, 311),
]
REL_SOURCE_LINKS = [
    (37, 9), (37, 127),
]


def apply_patch(db_path: str, dry_run: bool = False) -> int:
    db = sqlite3.connect(db_path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")

    misses = []
    stats = {
        "names": 0,
        "metas": 0,
        "full_descs": 0,
        "substrs": 0,
        "appends": 0,
        "rel_deletes": 0,
        "rel_updates": 0,
        "src_updates": 0,
        "src_deletes": 0,
        "links_changed": 0,
    }

    # 1. Entity name updates
    for eid, new_name in ENTITY_NAME_UPDATES.items():
        row = db.execute("SELECT name FROM entities WHERE id=?", (eid,)).fetchone()
        if not row:
            misses.append(f"NAME missing E:{eid}")
        elif row["name"] != new_name:
            stats["names"] += 1
            if not dry_run:
                db.execute("UPDATE entities SET name=?, updated_at=datetime('now') WHERE id=?", (new_name, eid))

    # 2. Entity metadata merges (strictly preserving photo_url!)
    for eid, patch_meta in ENTITY_META_MERGE.items():
        row = db.execute("SELECT metadata FROM entities WHERE id=?", (eid,)).fetchone()
        if not row:
            misses.append(f"META missing E:{eid}")
            continue
        cur = json.loads(row["metadata"] or "{}")
        orig_photo = cur.get("photo_url")
        merged = dict(cur)
        merged.update(patch_meta)
        if orig_photo and "photo_url" not in merged:
            merged["photo_url"] = orig_photo
        if merged != cur:
            stats["metas"] += 1
            if not dry_run:
                db.execute(
                    "UPDATE entities SET metadata=?, updated_at=datetime('now') WHERE id=?",
                    (json.dumps(merged), eid),
                )

    # 3. Full entity description replacements
    for eid, new_desc in ENTITY_FULL_DESC.items():
        row = db.execute("SELECT description FROM entities WHERE id=?", (eid,)).fetchone()
        if not row:
            misses.append(f"FULL_DESC missing E:{eid}")
            continue
        if row["description"] != new_desc:
            stats["full_descs"] += 1
            if not dry_run:
                db.execute(
                    "UPDATE entities SET description=?, updated_at=datetime('now') WHERE id=?",
                    (new_desc, eid),
                )

    # 4. Surgical substring replacements
    for eid, pairs in ENTITY_SUBSTR.items():
        row = db.execute("SELECT name, description FROM entities WHERE id=?", (eid,)).fetchone()
        if not row:
            misses.append(f"SUBSTR missing E:{eid}")
            continue
        desc = row["description"] or ""
        changed = False
        for old, new in pairs:
            if old in desc:
                desc = desc.replace(old, new)
                changed = True
                stats["substrs"] += 1
            elif new in desc:
                pass  # idempotent: already applied
            else:
                misses.append(f"SUBSTR MISS E:{eid} ({row['name']}): {old[:80]!r}")
        if changed and not dry_run:
            db.execute(
                "UPDATE entities SET description=?, updated_at=datetime('now') WHERE id=?",
                (desc, eid),
            )

    # 5. Idempotent appends
    for eid, (sentinel, addition) in ENTITY_APPEND.items():
        row = db.execute("SELECT name, description FROM entities WHERE id=?", (eid,)).fetchone()
        if not row:
            misses.append(f"APPEND missing E:{eid}")
            continue
        desc = row["description"] or ""
        if sentinel not in desc:
            stats["appends"] += 1
            if not dry_run:
                db.execute(
                    "UPDATE entities SET description=?, updated_at=datetime('now') WHERE id=?",
                    (desc + addition, eid),
                )

    # 6. Global hygiene sweep: Fuelner -> Feulner everywhere
    for row in db.execute("SELECT id, description FROM entities WHERE description LIKE '%Fuelner%'").fetchall():
        if not dry_run:
            db.execute(
                "UPDATE entities SET description=?, updated_at=datetime('now') WHERE id=?",
                (row["description"].replace("Fuelner", "Feulner"), row["id"]),
            )
    for row in db.execute("SELECT id, description FROM relationships WHERE description LIKE '%Fuelner%'").fetchall():
        if not dry_run:
            db.execute(
                "UPDATE relationships SET description=? WHERE id=?",
                (row["description"].replace("Fuelner", "Feulner"), row["id"]),
            )

    # 7. Relationship deletions
    for rid in REL_DELETES:
        row = db.execute("SELECT id FROM relationships WHERE id=?", (rid,)).fetchone()
        if row:
            stats["rel_deletes"] += 1
            if not dry_run:
                db.execute("DELETE FROM relationships WHERE id=?", (rid,))

    # 8. Relationship updates
    for rid, upd in REL_UPDATES.items():
        row = db.execute("SELECT * FROM relationships WHERE id=?", (rid,)).fetchone()
        if not row:
            misses.append(f"REL missing R:{rid}")
            continue
        source_id = row["source_id"]
        target_id = row["target_id"]
        rel_type = upd.get("rel", row["relationship_type"])
        tier = upd.get("tier", row["evidence_tier"])
        desc = upd.get("desc", row["description"])
        ys = upd.get("year_start", row["year_start"])
        ye = upd.get("year_end", row["year_end"])
        if upd.get("swap_endpoints"):
            # Only swap if not already swapped (for R:1828: target should be 357 Brown, source 356 Tesla)
            if rid == 1828 and source_id == 357 and target_id == 356:
                source_id, target_id = target_id, source_id
        changed = (
            source_id != row["source_id"]
            or target_id != row["target_id"]
            or rel_type != row["relationship_type"]
            or tier != row["evidence_tier"]
            or desc != row["description"]
            or ys != row["year_start"]
            or ye != row["year_end"]
        )
        if changed:
            stats["rel_updates"] += 1
            if not dry_run:
                db.execute(
                    """UPDATE relationships
                       SET source_id=?, target_id=?, relationship_type=?, evidence_tier=?,
                           description=?, year_start=?, year_end=?
                       WHERE id=?""",
                    (source_id, target_id, rel_type, tier, desc, ys, ye, rid),
                )

    # 9. Source updates
    for sid, upd in SOURCE_UPDATES.items():
        row = db.execute("SELECT * FROM sources WHERE id=?", (sid,)).fetchone()
        if not row:
            misses.append(f"SOURCE missing S:{sid}")
            continue
        title = upd.get("title", row["title"])
        url = upd.get("url", row["url"])
        stype = upd.get("source_type", row["source_type"])
        author = upd.get("author", row["author"])
        year = upd.get("year", row["year"])
        if (title, url, stype, author, year) != (row["title"], row["url"], row["source_type"], row["author"], row["year"]):
            stats["src_updates"] += 1
            if not dry_run:
                db.execute(
                    "UPDATE sources SET title=?, url=?, source_type=?, author=?, year=? WHERE id=?",
                    (title, url, stype, author, year, sid),
                )

    # 10. Source deletions
    for sid in SOURCE_DELETES:
        row = db.execute("SELECT id FROM sources WHERE id=?", (sid,)).fetchone()
        if row:
            stats["src_deletes"] += 1
            if not dry_run:
                db.execute("DELETE FROM sources WHERE id=?", (sid,))

    # 11. Unlinks & canonical links
    for eid, sid in ENTITY_SOURCE_UNLINKS:
        if db.execute("SELECT 1 FROM entity_sources WHERE entity_id=? AND source_id=?", (eid, sid)).fetchone():
            stats["links_changed"] += 1
            if not dry_run:
                db.execute("DELETE FROM entity_sources WHERE entity_id=? AND source_id=?", (eid, sid))

    for rid, sid in REL_SOURCE_UNLINKS:
        if db.execute("SELECT 1 FROM relationship_sources WHERE relationship_id=? AND source_id=?", (rid, sid)).fetchone():
            stats["links_changed"] += 1
            if not dry_run:
                db.execute("DELETE FROM relationship_sources WHERE relationship_id=? AND source_id=?", (rid, sid))

    for eid, sid in ENTITY_SOURCE_LINKS:
        if (
            db.execute("SELECT 1 FROM entities WHERE id=?", (eid,)).fetchone()
            and db.execute("SELECT 1 FROM sources WHERE id=?", (sid,)).fetchone()
            and not db.execute("SELECT 1 FROM entity_sources WHERE entity_id=? AND source_id=?", (eid, sid)).fetchone()
        ):
            stats["links_changed"] += 1
            if not dry_run:
                db.execute("INSERT OR IGNORE INTO entity_sources (entity_id, source_id) VALUES (?, ?)", (eid, sid))

    for rid, sid in REL_SOURCE_LINKS:
        if (
            db.execute("SELECT 1 FROM relationships WHERE id=?", (rid,)).fetchone()
            and db.execute("SELECT 1 FROM sources WHERE id=?", (sid,)).fetchone()
            and not db.execute("SELECT 1 FROM relationship_sources WHERE relationship_id=? AND source_id=?", (rid, sid)).fetchone()
        ):
            stats["links_changed"] += 1
            if not dry_run:
                db.execute("INSERT OR IGNORE INTO relationship_sources (relationship_id, source_id) VALUES (?, ?)", (rid, sid))

    if not dry_run:
        db.commit()

    print(f"Mode: {'DRY-RUN' if dry_run else 'APPLIED'}")
    print("Stats:", json.dumps(stats, indent=2))
    if misses:
        print(f"\nMISSES ({len(misses)}):")
        for m in misses:
            print("  !", m)
        return 1

    if not dry_run:
        verify_db(db)

    db.close()
    return 0


def verify_db(db: sqlite3.Connection):
    """Post-patch regression & integrity verification gate."""
    errors = []

    # 1. Zero banned patterns across entire DB
    banned = [
        (r"Fuelner", "Fuelner typo"),
        (r"Rebsuilding", "Rebsuilding typo"),
        (r"20telecom\.html", "wrong NYT slug"),
        (r"medicaleducation00markup|flexnerreport00markup", "dead Flexner URL"),
        (r"carlbernstein\.com", "dead Bernstein URL"),
        (r"news-pravda\.com", "Pravda disinformation URL"),
        (r"gg-92-3", "GAO prison cost report"),
        (r"the-shadow-commander", "Soleimani profile mislink"),
        (r"23-124_p86b", "404 Purdue SCOTUS hash"),
        (r"12\.2\.24-SSC-Final-Report", "404 House COVID URL"),
        (r"4/1137/2577953", "invalid Bonacci Justia URL"),
        (r"Canada settled with victims in 2023", "false 2023 Canada settlement"),
        (r"13th-floor hotel window", "Olson 13th-floor error"),
        (r"5,915 secrecy orders|5,915 active orders", "stale FY2022 5,915"),
        (r"Six consecutive failures through 2023", "stale 6th Pentagon audit"),
        (r"2,255 confirmed cases|2,255 cases across 44 states", "stale 2,255 measles"),
        (r"sovereignty guarantees", "Budapest guarantees error"),
        (r"Admiral John McCain Sr\.", "wrong Admiral McCain"),
        (r"February 10, 2026", "wrong Maxwell deposition date"),
        (r"interview with Maxwell at FPC Bryan", "wrong Blanche interview location"),
        (r"\$6\.5 billion", "stale Purdue $6.5B settlement"),
        (r"Debarred from federal funding in May 2024|finalized in May 2024", "wrong EcoHealth May 2024 debarment"),
        (r"Three tranches released:", "stale 3 PURSUE tranches"),
        (r"confirmed as FCC Chairman", "wrong Carr confirmation"),
    ]
    for tbl, col in [("entities", "name"), ("entities", "description"), ("relationships", "description"), ("sources", "title"), ("sources", "url")]:
        for row in db.execute(f"SELECT id, {col} FROM {tbl}"):
            val = row[1] or ""
            for pat, label in banned:
                if re.search(pat, val):
                    errors.append(f"BANNED [{label}] in {tbl}.{col} ID={row[0]}")

    # 2. Key deceased checks
    for eid, name in [(203, "Cheney"), (256, "Targ"), (499, "Khamenei"), (501, "Pakpour"), (526, "Shavit"), (695, "bin Fahd"), (209, "Greenspan"), (242, "Dames"), (210, "Feulner"), (146, "Giuffre")]:
        meta = json.loads(db.execute("SELECT metadata FROM entities WHERE id=?", (eid,)).fetchone()[0] or "{}")
        if meta.get("status") != "deceased":
            errors.append(f"DECEASED check failed for E:{eid} ({name}): status={meta.get('status')}")

    # 3. Photo URLs preserved
    photo_count = sum(
        1 for (m,) in db.execute("SELECT metadata FROM entities") if json.loads(m or "{}").get("photo_url")
    )
    if photo_count < 640:
        errors.append(f"PHOTO count dropped unexpectedly: {photo_count}")

    # 4. Relationship sanity checks
    r1770 = db.execute("SELECT relationship_type FROM relationships WHERE id=1770").fetchone()
    if r1770 and r1770[0] == "led":
        errors.append("R:1770 Giuliani still 'led' 9/11!")
    for rid in [1354, 1394, 1395, 1594, 1611, 1658, 1797, 1963]:
        if db.execute("SELECT 1 FROM relationships WHERE id=?", (rid,)).fetchone():
            errors.append(f"Deleted rel R:{rid} still present!")

    # 5. Foreign key check
    fk_issues = db.execute("PRAGMA foreign_key_check").fetchall()
    if fk_issues:
        errors.append(f"Foreign key violations: {len(fk_issues)}")

    if errors:
        print(f"\nVERIFICATION FAILED ({len(errors)} errors):")
        for e in errors:
            print("  X", e)
        sys.exit(2)
    else:
        ent_c = db.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
        rel_c = db.execute("SELECT COUNT(*) FROM relationships").fetchone()[0]
        src_c = db.execute("SELECT COUNT(*) FROM sources").fetchone()[0]
        print(f"\nVERIFICATION PASSED: 0 errors | {ent_c} entities · {rel_c} relationships · {src_c} sources · {photo_count} photos preserved.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--db", default=DB_PATH)
    args = parser.parse_args()
    sys.exit(apply_patch(args.db, dry_run=args.dry_run))
