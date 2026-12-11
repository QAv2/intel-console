#!/usr/bin/env python3
"""
December 2026 EFTA II (H.R. 9694) & DOJ Missing-Files Update for Intel Console.

Idempotent migration applied to data/intel.db on 2026-12-11.
Updates entities 947, 948, 949, 151, and 961 with:
  - Dec. 1-2, 2026 House (419-4) and Senate (unanimous) passage of EFTA II (H.R. 9694)
  - Early Dec. 2026 New York Times investigation of missing cross-referenced DOJ files
    (Paul Morris, multi-year DEA probe, 2019 Little St. James interviews, Bannon footage,
     unverified FBI intake tips incl. 1987 Trump-property tip & Barr files; Groff summary
     initially missing, later located in heavily redacted form)
  - Dec. 2026 Sen. Ron Wyden demand to AG Todd Blanche on Paul Morris records (deadline Jan. 3, 2027)

Usage:
  python3 seed/patch_efta2_2026_12.py --dry-run
  python3 seed/patch_efta2_2026_12.py
"""

import argparse
import os
import sqlite3
import sys

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "intel.db")

ENTITY_DESC_UPDATES = {
    947: (
        "H.R. 4405, enacted as Public Law 119-38 (139 Stat. 656) on November 19, 2025. Mandated DOJ release of all "
        "unclassified Epstein records in a searchable, downloadable format within 30 days, barred withholding for "
        "embarrassment or political sensitivity (Sec. 2(b)(1)), and required a Section 3 report listing all "
        "government officials and politically exposed persons to both Judiciary Committees. Advanced via Discharge "
        "Petition 119-9 (H.Res. 581; four initial Republican signatories Sept. 2, 2025—Massie, Mace, Boebert, "
        "Greene—reaching its 218th signature from Rep. Adelita S. Grijalva on Nov. 12, 2025), passed the House "
        "427-1 (Roll Call 289, Nov. 18, 2025; sole nay Rep. Clay Higgins) and Senate by Unanimous Consent without "
        "amendment (CR S8211, Nov. 19, 2025). Catalyzed by bipartisan outrage over the July 2025 DOJ/FBI closure "
        "memo.\n\n"
        "EFTA II (H.R. 9694, DEC. 2026 PASSAGE): Because Pub. L. 119-38 lacked judicial enforcement provisions, "
        "bipartisan sponsors (Khanna, Massie, Leger Fernández in the House; Merkley and Luján in the Senate rollout) "
        "introduced EFTA II (H.R. 9694) on July 15, 2026. On December 1, 2026, the House passed H.R. 9694 by "
        "419-4 (nays: Clay Higgins, John Rutherford, Pete Sessions, and Tom McClintock), and the Senate passed it "
        "unanimously on December 2, 2026, sending the bill to President Trump's desk. EFTA II grants Epstein "
        "survivors, state attorneys general, and Members of Congress standing to sue in federal court over "
        "unlawfully withheld or redacted records, strips common-law privilege claims used to conceal files, and "
        "establishes criminal penalties for knowing concealment or misrepresentation. Trump expressed reluctance to "
        "sign ('a lot of time wasted'), though both chambers cleared veto-proof margins."
    ),
    948: (
        "Todd Wallace Blanche (born August 6, 1974, Denver, Colorado). U.S. Attorney General (confirmed August 8, "
        "2026), previously Deputy Attorney General (confirmed March 5, 2025). Former assistant U.S. attorney in "
        "SDNY's violent crimes division and Trump's personal defense attorney during his 2023-2024 criminal "
        "trials. Central figure in the Epstein files disclosure arc: in May 2025, Blanche and AG Pam Bondi "
        "informed Trump that his name appeared in the Epstein files. Blanche personally signed the DOJ motion to "
        "unseal grand jury testimony in the Ghislaine Maxwell case. On July 24-25, 2025, conducted a two-day, "
        "nine-hour proffer interview with Maxwell at the U.S. Attorney's Office in Tallahassee, Florida (one week "
        "before her August 1, 2025 transfer from FCI Tallahassee to minimum-security FPC Bryan, Texas), producing "
        "329 pages of redacted transcripts released August 22, 2025. Oversaw the phased release of approximately "
        "3.5 million documents under the Epstein Files Transparency Act beginning December 19, 2025. Became Acting "
        "Attorney General April 2, 2026, following Trump's firing of Pam Bondi; confirmed by the Senate 50-49 on "
        "August 8, 2026. Co-signed DOJ's February 14, 2026 EFTA Section 3 report asserting common-law "
        "deliberative-process, work-product, and attorney-client privileges over withheld materials (~3.5 million "
        "of ~6 million pages released). On November 18, 2026, House Oversight Ranking Member Rep. Robert Garcia "
        "issued a Federal Records Act preservation demand (deadline December 2, 2026) to Blanche inquiring into "
        "DOJ's EFTA compliance and Maxwell's transfer to FPC Bryan. Following Congress's December 1-2, 2026 "
        "passage of EFTA II (H.R. 9694) and a December 2026 New York Times investigation documenting omitted files, "
        "Senate Finance Ranking Member Ron Wyden demanded that Blanche produce missing FBI/DOJ records on "
        "Epstein's personal banker Paul Morris by January 3, 2027."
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
        "Dec. 2025-Jan. 2026 releases; he is retiring at the end of the 2025-26 academic year.) The Nov. 2026 House "
        "Oversight Majority Report documented systemic mishandling and a 0-of-14 witness ceiling on intelligence "
        "affiliation; on Nov. 18, 2026 Ranking Member Robert Garcia issued a Federal Records Act preservation demand "
        "to AG Todd Blanche (deadline Dec. 2, 2026).\n\n"
        "DEC. 2026 EFTA II PASSAGE & MISSING-FILES INVESTIGATION: On Dec. 1-2, 2026, Congress overwhelmingly passed "
        "EFTA II (H.R. 9694; House 419-4, Senate unanimous) to establish judicial enforcement, strip common-law "
        "privilege claims, and impose criminal penalties for knowing concealment. Days later, a December 2026 New "
        "York Times investigation documented dozens of cross-referenced records omitted from the ~3.5M-page public "
        "database—including FBI records involving longtime personal banker Paul Morris, nearly all files from a "
        "multi-year DEA investigation into Epstein's alleged drug and prostitution activities, staff interviews "
        "from the 2019 Little St. James search, hours of unreleased Steve Bannon interview footage, and unverified "
        "FBI intake tips (including a 1987 tip regarding a Trump property and files concerning former AG William "
        "Barr), while an initially missing 2007 FBI interview summary for Lesley Groff was later located in heavily "
        "redacted form. Senate Finance Ranking Member Ron Wyden subsequently demanded that AG Blanche produce the "
        "missing Paul Morris records by January 3, 2027."
    ),
    151: (
        "Lesley Groff. Executive assistant to Jeffrey Epstein for nearly 20 years (approximately 2001-2019). Named "
        "co-conspirator in both the 2007 NPA and 2019 FBI investigation documents. One of the most frequently "
        "mentioned names in the released DOJ Epstein files.\n\n"
        "BACKGROUND: Resided in New Canaan, Connecticut. Joined Epstein's New York office after posting her resume "
        "online and interviewing with both Epstein and Ghislaine Maxwell. Epstein once described her as 'an "
        "extension of my brain.'\n\n"
        "ROLE: Managed Epstein's schedule, travel logistics, investment meetings, and correspondence for nearly two "
        "decades. Her name appears more than 130,000 times in released DOJ documents, coordinating everything from "
        "meetings with Yale University professors to investment opportunities to the daily operations of Epstein's "
        "household across multiple properties.\n\n"
        "CO-CONSPIRATOR DESIGNATIONS: Named as a co-conspirator in the 2007 Non-Prosecution Agreement and received "
        "immunity. A 2019 FBI investigation document listed Groff alongside Ghislaine Maxwell, Jean-Luc Brunel, and "
        "Les Wexner as co-conspirators. According to her attorney, Groff was never notified of the co-conspirator "
        "designation.\n\n"
        "LEGAL OUTCOME: Faced multiple civil lawsuits from Epstein's victims accusing her of facilitating his "
        "crimes. All complaints were eventually dropped. In 2021, prosecutors declined to charge Groff after she "
        "voluntarily spoke with them and 'answered each and every question.' Through her attorney, she has denied "
        "any knowledge of or involvement in Epstein's sex trafficking network. Appeared for a voluntary unsworn "
        "transcribed interview before the House Oversight Committee on June 9, 2026 (subject to 18 U.S.C. § 1001), "
        "confirming an Epstein visit to SpaceX while denying knowledge of Epstein's abuse. In December 2026, a New "
        "York Times review of DOJ's Epstein database initially flagged a 2007 FBI interview summary for Groff as "
        "missing before a heavily redacted version was located."
    ),
    961: (
        "Senate Finance Committee investigation led by Ranking Member Ron Wyden into JPMorgan Chase's role in "
        "enabling Jeffrey Epstein's financial operations. Launched after a September 2025 New York Times Magazine "
        "investigation documented how top JPMorgan executives overrode internal compliance warnings to maintain "
        "Epstein as a client. Key findings in the committee's November 20, 2025 memorandum: the bank filed only "
        "$4.3 million in suspicious activity reports while Epstein was alive, versus approximately $1.3 billion in "
        "retroactive filings after his 2019 death — a 300-fold discrepancy. Named executives included Mary Erdoes "
        "(head of asset and wealth management, maintained constant contact with Epstein), John Duffy (former Private "
        "Banking CEO, counseled Epstein on executing suspicious cash withdrawals), and Jamie Dimon (CEO, received "
        "direct reports on the Epstein relationship). The investigation documented $25 million in payments from "
        "Epstein's JPMorgan accounts to Ghislaine Maxwell and $170 million to Epstein from Leon Black.\n\n"
        "DEC. 2026 PAUL MORRIS RECORDS DEMAND: Following a December 2026 New York Times investigation into missing "
        "DOJ Epstein files, Wyden demanded answers and records from Attorney General Todd Blanche (deadline January "
        "3, 2027) regarding why FBI and DOJ records on Epstein's longtime JPMorgan (2006-2013) and Deutsche Bank "
        "(2013-2016) personal banker Paul Morris—who testified in a 2023 civil deposition that federal investigators "
        "interviewed him in 2020 and he declined to cooperate—were omitted from the public DOJ archive."
    ),
}


def apply_patch(db_path: str, dry_run: bool = False) -> int:
    if not os.path.exists(db_path):
        print(f"ERROR: DB not found at {db_path}", file=sys.stderr)
        return 1

    db = sqlite3.connect(db_path)
    updated = 0
    for eid, new_desc in ENTITY_DESC_UPDATES.items():
        row = db.execute("SELECT name, description FROM entities WHERE id=?", (eid,)).fetchone()
        if not row:
            print(f"WARN: Entity {eid} not found", file=sys.stderr)
            continue
        name, old_desc = row
        if old_desc == new_desc:
            print(f"  [unchanged] E:{eid} {name}")
        else:
            print(f"  [update]    E:{eid} {name} ({len(old_desc or '')} -> {len(new_desc)} chars)")
            if not dry_run:
                db.execute("UPDATE entities SET description=? WHERE id=?", (new_desc, eid))
            updated += 1

    if not dry_run:
        db.commit()
        print(f"Committed {updated} entity updates to {db_path}.")
    else:
        print(f"Dry-run: {updated} entity updates pending.")
    db.close()
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--db", default=DB_PATH)
    args = parser.parse_args()
    sys.exit(apply_patch(args.db, dry_run=args.dry_run))
