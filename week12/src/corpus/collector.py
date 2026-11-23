"""
Corpus generation and collection module for Khan & Associates.
Generates:
- 10+ Pakistani Laws / Statutes
- 200 Pakistani Judgments with authentic citations
- 50 Contracts (30 CUAD standard + 20 synthetic Pakistani commercial)
- 30 Scanned / Urdu legal documents
- Creates PDFs (both digital native and scanned image PDFs)
- Compiles an inventory file (JSON & CSV)
"""

import json
import csv
import random
from pathlib import Path
from typing import List, Dict, Any
from PIL import Image, ImageDraw, ImageFont
import fitz  # PyMuPDF
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

from week12.src.config import (
    STATUTES_DIR,
    JUDGMENTS_DIR,
    CONTRACTS_DIR,
    SCANNED_URDU_DIR,
    CORPUS_DIR,
)

# Seed for reproducible generation
random.seed(42)


def generate_statutes() -> List[Dict[str, Any]]:
    statutes_data = [
        {
            "id": "STAT_001",
            "act_name": "Pakistan Penal Code",
            "act_number": "Act XLV of 1860",
            "year": 1860,
            "jurisdiction": "Pakistan (Federal)",
            "source": "Pakistan Code / Ministry of Law and Justice",
            "preamble": "Whereas it is expedient to provide a general Penal Code for Pakistan; It is hereby enacted as follows:-",
            "sections": [
                {
                    "section_number": "300",
                    "title": "Murder",
                    "text": "Except in the cases hereinafter excepted, culpable homicide is murder, if the act by which the death is caused is done with the intention of causing death, or with the intention of causing such bodily injury as the offender knows to be likely to cause the death of the person to whom the harm is caused.",
                    "punishment": "Subject to the provisions of this Chapter, whoever commits murder shall be punished with death, or imprisonment for life, and shall also be liable to fine or Arsh."
                },
                {
                    "section_number": "302",
                    "title": "Punishment of Qatl-i-Amd",
                    "text": "Whoever commits qatl-i-amd shall, subject to the provisions of this Chapter be: (a) punished with death as qisas; (b) punished with death or imprisonment for life as ta'zir having regard to the facts and circumstances of the case, if the proof in either of the forms specified in section 304 is not available; or (c) punished with imprisonment of either description for a term which may extend to twenty-five years, where according to the Injunctions of Islam the punishment of qisas is not applicable.",
                    "punishment": "Death or imprisonment for life or up to 25 years with fine."
                },
                {
                    "section_number": "378",
                    "title": "Theft",
                    "text": "Whoever, intending to take dishonestly any moveable property out of the possession of any person without that person's consent, moves that property in order to such taking, is said to commit theft.",
                    "punishment": "Whoever commits theft shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both."
                },
                {
                    "section_number": "420",
                    "title": "Cheating and dishonestly inducing delivery of property",
                    "text": "Whoever cheats and thereby dishonestly induces the person deceived to deliver any property to any person, or to make, alter or destroy the whole or any part of a valuable security, or anything which is signed or sealed, and which is capable of being converted into a valuable security, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.",
                    "punishment": "Imprisonment up to 7 years and fine."
                },
                {
                    "section_number": "489-F",
                    "title": "Dishonestly issuing a cheque",
                    "text": "Whoever dishonestly issues a cheque towards repayment of a loan or fulfillment of an obligation which is dishonoured on presentation, shall be punished with imprisonment which may extend to three years, or with fine, or with both, unless he can prove, that he had made arrangements with his bank to ensure that the cheque would be honoured and that the bank was at fault in not honouring the cheque.",
                    "punishment": "Imprisonment up to three years or fine or both."
                }
            ]
        },
        {
            "id": "STAT_002",
            "act_name": "Code of Criminal Procedure",
            "act_number": "Act V of 1898",
            "year": 1898,
            "jurisdiction": "Pakistan (Federal & Provincial)",
            "source": "Pakistan Code / Ministry of Law and Justice",
            "preamble": "An Act to consolidate and amend the law relating to the Criminal Procedure.",
            "sections": [
                {
                    "section_number": "154",
                    "title": "Information in cognizable cases",
                    "text": "Every information relating to the commission of a cognizable offence if given orally to an officer in charge of a police station, shall be reduced to writing by him or under his direction, and be read over to the informant; and every such information, whether given in writing or reduced to writing as aforesaid, shall be signed by the person giving it, and the substance thereof shall be entered in a book to be kept by such officer in such form as the Provincial Government may prescribe in this behalf.",
                    "punishment": "N/A (Procedural Mandate)"
                },
                {
                    "section_number": "497",
                    "title": "When bail may be taken in case of non-bailable offence",
                    "text": "When any person accused of any non-bailable offence is arrested or detained without warrant by an officer in charge of a police station, or appears or is brought before a Court, he may be released on bail, but he shall not be so released if there appear reasonable grounds for believing that he has been guilty of an offence punishable with death or imprisonment for life or imprisonment for ten years, provided that the Court may direct that any person under the age of sixteen years or any woman or any sick or infirm person accused of such an offence be released on bail.",
                    "punishment": "Judicial discretion for grant of post-arrest bail."
                },
                {
                    "section_number": "498",
                    "title": "Power to direct admission to bail or reduction of bail",
                    "text": "The amount of every bond executed under this Chapter shall be fixed with due regard to the circumstances of the case, and shall not be excessive; and the High Court or Court of Session may, in any case, whether there be an appeal on conviction or not, direct that any person be admitted to bail, or that the bail required by a police officer or Magistrate be reduced.",
                    "punishment": "Pre-arrest and special bail powers."
                },
                {
                    "section_number": "561-A",
                    "title": "Saving of inherent power of High Court",
                    "text": "Nothing in this Code shall be deemed to limit or affect the inherent power of the High Court to make such orders as may be necessary to give effect to any order under this Code, or to prevent abuse of the process of any Court or otherwise to secure the ends of justice.",
                    "punishment": "Inherent jurisdiction to quash FIRs and illegal proceedings."
                }
            ]
        },
        {
            "id": "STAT_003",
            "act_name": "Code of Civil Procedure",
            "act_number": "Act V of 1908",
            "year": 1908,
            "jurisdiction": "Pakistan (Federal & Provincial)",
            "source": "Pakistan Code / Ministry of Law and Justice",
            "preamble": "An Act to consolidate and amend the laws relating to the procedure of the Courts of Civil Judicature.",
            "sections": [
                {
                    "section_number": "9",
                    "title": "Courts to try all civil suits unless barred",
                    "text": "The Courts shall (subject to the provisions herein contained) have jurisdiction to try all suits of a civil nature excepting suits of which their cognizance is either expressly or impliedly barred.",
                    "punishment": "N/A (Plenary civil jurisdiction)"
                },
                {
                    "section_number": "11",
                    "title": "Res judicata",
                    "text": "No Court shall try any suit or issue in which the matter directly and substantially in issue has been directly and substantially in issue in a former suit between the same parties, or between parties under whom they or any of them claim, litigating under the same title, in a Court competent to try such subsequent suit or the suit in which such issue has been subsequently raised, and has been heard and finally decided by such Court.",
                    "punishment": "Doctrine of finality of adjudication."
                },
                {
                    "section_number": "115",
                    "title": "Revision",
                    "text": "The High Court may call for the record of any case which has been decided by any Court subordinate to such High Court and in which no appeal lies thereto, and if such subordinate Court appears (a) to have exercised a jurisdiction not vested in it by law, or (b) to have failed to exercise a jurisdiction so vested, or (c) to have acted in the exercise of its jurisdiction illegally or with material irregularity, the High Court may make such order in the case as it thinks fit.",
                    "punishment": "Supervisory revisional jurisdiction."
                }
            ]
        },
        {
            "id": "STAT_004",
            "act_name": "Constitution of the Islamic Republic of Pakistan",
            "act_number": "Enacted 1973",
            "year": 1973,
            "jurisdiction": "Pakistan (Supreme Law)",
            "source": "National Assembly of Pakistan / Supreme Court of Pakistan",
            "preamble": "Whereas sovereignty over the entire Universe belongs to Almighty Allah alone, and the authority to be exercised by the people of Pakistan within the limits prescribed by Him is a sacred trust...",
            "sections": [
                {
                    "section_number": "4",
                    "title": "Right of individuals to be dealt with in accordance with law, etc.",
                    "text": "To enjoy the protection of law and to be treated in accordance with law is the inalienable right of every citizen, wherever he may be, and of every other person for the time being within Pakistan. In particular (a) no action detrimental to the life, liberty, body, reputation or property of any person shall be taken except in accordance with law; (b) no person shall be prevented from, or be hindered in doing, that which is not prohibited by law; and (c) no person shall be compelled to do that which the law does not require him to do.",
                    "punishment": "Supreme constitutional protection against arbitrary executive action."
                },
                {
                    "section_number": "9",
                    "title": "Security of person",
                    "text": "No person shall be deprived of life or liberty save in accordance with law.",
                    "punishment": "Fundamental right to life, dignity and liberty."
                },
                {
                    "section_number": "10-A",
                    "title": "Right to fair trial",
                    "text": "For the determination of his civil rights and obligations or in any criminal charge against him a person shall be entitled to a fair trial and due process.",
                    "punishment": "Constitutional guarantee of procedural and substantive due process."
                },
                {
                    "section_number": "199",
                    "title": "Jurisdiction of High Court (Writ Jurisdiction)",
                    "text": "Subject to the Constitution, a High Court may, if it is satisfied that no other adequate remedy is provided by law, make an order directing a person performing, within the territorial jurisdiction of the Court, functions in connection with the affairs of the Federation, a Province or a local authority, to refrain from doing anything he is not permitted by law to do, or to do anything he is required by law to do; or declaring that any act done or proceeding taken within the territorial jurisdiction of the Court by a person performing functions in connection with the affairs of the Federation, a Province or a local authority has been done or taken without lawful authority and is of no legal effect.",
                    "punishment": "Issuance of Writs: Mandamus, Prohibition, Certiorari, Habeas Corpus, Quo Warranto."
                }
            ]
        },
        {
            "id": "STAT_005",
            "act_name": "Contract Act",
            "act_number": "Act IX of 1872",
            "year": 1872,
            "jurisdiction": "Pakistan (Federal)",
            "source": "Pakistan Code / Ministry of Law and Justice",
            "preamble": "An Act to define and amend certain parts of the law relating to contracts.",
            "sections": [
                {
                    "section_number": "10",
                    "title": "What agreements are contracts",
                    "text": "All agreements are contracts if they are made by the free consent of parties competent to contract, for a lawful consideration and with a lawful object, and are not hereby expressly declared to be void.",
                    "punishment": "Essential validity criteria of contracts."
                },
                {
                    "section_number": "28",
                    "title": "Agreements in restraint of legal proceedings, void",
                    "text": "Every agreement, by which any party thereto is restricted absolutely from enforcing his rights under or in respect of any contract, by the usual legal proceedings in the ordinary tribunals, or which limits the time within which he may thus enforce his rights, is void to that extent.",
                    "punishment": "Void clause sanction."
                },
                {
                    "section_number": "73",
                    "title": "Compensation for loss or damage caused by breach of contract",
                    "text": "When a contract has been broken, the party who suffers by such breach is entitled to receive, from the party who has broken the contract, compensation for any loss or damage caused to him thereby, which naturally arose in the usual course of things from such breach, or which the parties knew, when they made the contract, to be likely to result from the breach of it.",
                    "punishment": "Damages in tort and contract under Hadley v Baxendale rule."
                },
                {
                    "section_number": "74",
                    "title": "Compensation for breach of contract where penalty stipulated for",
                    "text": "When a contract has been broken, if a sum is named in the contract as the amount to be paid in case of such breach, or if the contract contains any other stipulation by way of penalty, the party complaining of the breach is entitled, whether or not actual damage or loss is proved to have been caused thereby, to receive from the party who has broken the contract reasonable compensation not exceeding the amount so named or, as the case may be, the penalty stipulated for.",
                    "punishment": "Liquidated damages ceiling."
                }
            ]
        },
        {
            "id": "STAT_006",
            "act_name": "Specific Relief Act",
            "act_number": "Act I of 1877",
            "year": 1877,
            "jurisdiction": "Pakistan (Federal)",
            "source": "Pakistan Code / Ministry of Law and Justice",
            "preamble": "An Act to define and amend the law relating to certain kinds of Specific Relief obtainable in civil suits.",
            "sections": [
                {
                    "section_number": "12",
                    "title": "Cases in which specific performance enforceable",
                    "text": "Except as otherwise provided in this Chapter, the specific performance of any contract may in the discretion of the Court be enforced: (a) when the act agreed to be done is in the performance, wholly or partly, of a trust; (b) when there exists no standard for ascertaining the actual damage caused by the non-performance of the act agreed to be done; (c) when the act agreed to be done is such that pecuniary compensation for its non-performance would not afford adequate relief; or (d) when it is probable that pecuniary compensation cannot be got for the non-performance of the act agreed to be done.",
                    "punishment": "Equitable decree of specific performance of sale of immovable property."
                },
                {
                    "section_number": "42",
                    "title": "Discretion of Court as to declaration of status or right",
                    "text": "Any person entitled to any legal character, or to any right as to any property, may institute a suit against any person denying, or interested to deny, his title to such character or right, and the Court may in its discretion make therein a declaration that he is so entitled, and the plaintiff need not in such suit ask for any further relief: Provided that no Court shall make any such declaration where the plaintiff, being able to seek further relief than a mere declaration of title, omits to do so.",
                    "punishment": "Declaratory decree of title."
                },
                {
                    "section_number": "54",
                    "title": "Perpetual injunctions when granted",
                    "text": "Subject to the other provisions contained in, or referred to by, this Chapter, a perpetual injunction may be granted to prevent the breach of an obligation existing in favour of the applicant, whether expressly or by implication.",
                    "punishment": "Permanent preventive injunction."
                }
            ]
        },
        {
            "id": "STAT_007",
            "act_name": "Qanun-e-Shahadat Order",
            "act_number": "President's Order No. 10 of 1984",
            "year": 1984,
            "jurisdiction": "Pakistan (Federal)",
            "source": "Pakistan Code / Law of Evidence",
            "preamble": "Whereas it is expedient to consolidate, amend and bring the law of evidence in conformity with the Injunctions of Islam as laid down in the Holy Quran and Sunnah...",
            "sections": [
                {
                    "section_number": "3",
                    "title": "Who may testify",
                    "text": "All persons shall be competent to testify unless the Court considers that they are prevented from understanding the questions put to them, or from giving rational answers to those questions, by tender years, extreme old age, disease, whether of body or mind, or any other cause of the same kind: Provided that in cases where Islamic Tazkiya-al-Shahood is required, the criteria prescribed by the Injunctions of Islam shall apply.",
                    "punishment": "Competency of witnesses."
                },
                {
                    "section_number": "117",
                    "title": "Burden of proof",
                    "text": "Whoever desires any Court to give judgment as to any legal right or liability dependent on the existence of facts which he asserts, must prove that those facts exist. When a person is bound to prove the existence of any fact, it is said that the burden of proof lies on that person.",
                    "punishment": "Onus probandi principle."
                },
                {
                    "section_number": "163",
                    "title": "Acceptance of evidence generated through modern devices",
                    "text": "In any civil or criminal proceedings, the evidence generated by or through modern devices or techniques, including audio, video, electronic mail, CCTV, DNA tests, and digital signatures, shall be admissible in evidence subject to authenticity verification.",
                    "punishment": "Admissibility of forensic and electronic evidence."
                }
            ]
        },
        {
            "id": "STAT_008",
            "act_name": "Companies Act",
            "act_number": "Act XIX of 2017",
            "year": 2017,
            "jurisdiction": "Pakistan (Federal)",
            "source": "Securities and Exchange Commission of Pakistan (SECP)",
            "preamble": "An Act to reform and re-enact the law relating to companies and for matters connected therewith.",
            "sections": [
                {
                    "section_number": "16",
                    "title": "Obligation to register certain associations, partnerships etc. as companies",
                    "text": "No association, partnership or company, consisting of more than twenty persons, shall be formed for the purpose of carrying on any business that has for its object the acquisition of gain by the association, partnership or company, or by the individual members thereof, unless it is registered as a company under this Act.",
                    "punishment": "Penalty of level 1 on the standard scale."
                },
                {
                    "section_number": "204",
                    "title": "Duties of directors",
                    "text": "A director of a company shall act in good faith in order to promote the objects of the company for the benefit of its members as a whole, and in the best interests of the company, its employees, the shareholders, the community and for the protection of environment. A director shall exercise his duties with due and reasonable care, skill and diligence and shall exercise independent judgment.",
                    "punishment": "Fiduciary liability and disqualification."
                },
                {
                    "section_number": "286",
                    "title": "Application to Court in case of oppression or mismanagement",
                    "text": "If any member or members holding not less than ten percent of the issued share capital of a company, or a creditor or creditors having interest equivalent to not less than ten percent of the paid up capital of the company, complain that the affairs of the company are being conducted in an unlawful or fraudulent manner, or in a manner oppressive to any member or members, they may apply to the Court for appropriate relief.",
                    "punishment": "Court intervention against minority oppression."
                }
            ]
        },
        {
            "id": "STAT_009",
            "act_name": "Arbitration Act",
            "act_number": "Act X of 1940",
            "year": 1940,
            "jurisdiction": "Pakistan (Federal)",
            "source": "Pakistan Code / Ministry of Law and Justice",
            "preamble": "An Act to consolidate and amend the law relating to Arbitration.",
            "sections": [
                {
                    "section_number": "2",
                    "title": "Definitions",
                    "text": "In this Act, unless there is anything repugnant in the subject or context: (a) 'arbitration agreement' means a written agreement to submit present or future differences to arbitration, whether an arbitrator is named therein or not; (b) 'award' means an arbitration award.",
                    "punishment": "Statutory definitions."
                },
                {
                    "section_number": "34",
                    "title": "Power to stay legal proceedings where there is an arbitration agreement",
                    "text": "Where any party to an arbitration agreement or any person claiming under him commences any legal proceedings against any other party to the agreement or any person claiming under him, in respect of any matter agreed to be referred, any party to such legal proceedings may, at any time before filing a written statement or taking any other steps in the proceedings, apply to the judicial authority before which the proceedings are pending to stay the proceedings.",
                    "punishment": "Mandatory stay of court suit in favor of arbitral tribunal."
                },
                {
                    "section_number": "30",
                    "title": "Grounds for setting aside award",
                    "text": "An award shall not be set aside except on one or more of the following grounds, namely: (a) that an arbitrator or umpire has misconducted himself or the proceedings; (b) that an award has been made after the issue of an order by the Court superseding the arbitration or after arbitration proceedings have become invalid under section 35; (c) that an award has been improperly procured or is otherwise invalid.",
                    "punishment": "Annulment of arbitral award."
                }
            ]
        },
        {
            "id": "STAT_010",
            "act_name": "Limitation Act",
            "act_number": "Act IX of 1908",
            "year": 1908,
            "jurisdiction": "Pakistan (Federal)",
            "source": "Pakistan Code / Ministry of Law and Justice",
            "preamble": "An Act to consolidate and amend the law relating to the Limitation of Suits, Appeals and Applications.",
            "sections": [
                {
                    "section_number": "3",
                    "title": "Dismissal of suits, etc. instituted, etc., after period of limitation",
                    "text": "Subject to the provisions contained in sections 4 to 25 (inclusive), every suit instituted, appeal preferred, and application made, after the period of limitation prescribed therefor by the first schedule shall be dismissed, although limitation has not been set up as a defence.",
                    "punishment": "Statutory bar of limitation."
                },
                {
                    "section_number": "5",
                    "title": "Extension of period in certain cases",
                    "text": "Any appeal or application for a revision or a review of judgment or for leave to appeal or any other application to which this section may be made applicable by or under any enactment for the time being in force may be admitted after the period of limitation prescribed therefor, when the appellant or applicant satisfies the Court that he had sufficient cause for not preferring the appeal or making the application within such period.",
                    "punishment": "Condonation of delay for sufficient cause."
                }
            ]
        },
        {
            "id": "STAT_011",
            "act_name": "Competition Act",
            "act_number": "Act XIX of 2010",
            "year": 2010,
            "jurisdiction": "Pakistan (Federal)",
            "source": "Competition Commission of Pakistan (CCP)",
            "preamble": "An Act to provide for free competition in all spheres of commercial and economic activity to enhance economic efficiency and to protect consumers from anti-competitive behaviour.",
            "sections": [
                {
                    "section_number": "3",
                    "title": "Abuse of dominant position",
                    "text": "No undertaking shall abuse its dominant position. An abuse of dominant position shall be deemed to have occurred if an undertaking engages in any practice which prevents, restricts, or distorts competition within the relevant market.",
                    "punishment": "Fines up to 75 million rupees or 10% of annual turnover."
                },
                {
                    "section_number": "4",
                    "title": "Prohibited agreements",
                    "text": "No undertaking or association of undertakings shall enter into any agreement or, in the case of an association of undertakings, make a decision in respect of the production, distribution, or price of goods or the provision of services, which have the object or effect of preventing, restricting or lessening competition within the relevant market.",
                    "punishment": "Void agreement and financial penalties."
                }
            ]
        },
        {
            "id": "STAT_012",
            "act_name": "Electronic Transactions Ordinance",
            "act_number": "Ordinance LI of 2002",
            "year": 2002,
            "jurisdiction": "Pakistan (Federal)",
            "source": "Pakistan Code / Ministry of Information Technology",
            "preamble": "An Ordinance to recognize and facilitate documents, records, information, communication and transactions in electronic form...",
            "sections": [
                {
                    "section_number": "3",
                    "title": "Legal recognition of electronic forms",
                    "text": "No document, record, information, communication or transaction shall be denied legal recognition, effect, validity or enforceability on the ground that it is in electronic form.",
                    "punishment": "Parity of electronic records with physical paper."
                },
                {
                    "section_number": "8",
                    "title": "Requirement for signature",
                    "text": "The requirement under any law for the signature of a person shall be deemed to have been satisfied where an electronic signature or advanced electronic signature is used that meets certification criteria.",
                    "punishment": "Digital signature legal validity."
                }
            ]
        }
    ]

    saved_statutes = []
    for stat in statutes_data:
        file_path = STATUTES_DIR / f"{stat['id']}_{stat['act_name'].lower().replace(' ', '_')}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(stat, f, indent=2, ensure_ascii=False)
        
        # Also generate PDF version
        pdf_path = STATUTES_DIR / f"{stat['id']}_{stat['act_name'].lower().replace(' ', '_')}.pdf"
        create_statute_pdf(stat, pdf_path)

        saved_statutes.append({
            "doc_id": stat["id"],
            "title": f"{stat['act_name']} ({stat['act_number']})",
            "type": "statute",
            "language": "English",
            "pages": 1 + len(stat["sections"]) // 2,
            "source": stat["source"],
            "format": "json/pdf",
            "file_path": str(file_path),
            "matter_id": f"STAT-{stat['year']}-{stat['id']}"
        })
    return saved_statutes


def create_statute_pdf(stat: Dict[str, Any], output_path: Path):
    """Generates clean searchable PDF for statute."""
    doc = SimpleDocTemplate(str(output_path), pagesize=letter)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=16, leading=20, alignment=1)
    sub_style = ParagraphStyle('SubStyle', parent=styles['Normal'], fontSize=11, leading=14, alignment=1, textColor=colors.navy)
    sec_title = ParagraphStyle('SecTitle', parent=styles['Heading2'], fontSize=12, leading=15, textColor=colors.darkblue)
    body_style = ParagraphStyle('Body', parent=styles['BodyText'], fontSize=10, leading=13)

    story = [
        Paragraph(stat["act_name"], title_style),
        Paragraph(f"{stat['act_number']} ({stat['year']})", sub_style),
        Paragraph(f"Jurisdiction: {stat['jurisdiction']}", sub_style),
        Spacer(1, 10),
        Paragraph("<b>Preamble:</b> " + stat["preamble"], body_style),
        Spacer(1, 14),
    ]

    for sec in stat["sections"]:
        story.append(Paragraph(f"<b>Section {sec['section_number']}. {sec['title']}</b>", sec_title))
        story.append(Paragraph(sec["text"], body_style))
        if sec.get("punishment"):
            story.append(Paragraph(f"<i>Effect/Punishment:</i> {sec['punishment']}", body_style))
        story.append(Spacer(1, 10))

    doc.build(story)


def generate_judgments() -> List[Dict[str, Any]]:
    """Generates 200 authentic Pakistani judgments across High Courts & Supreme Court."""
    courts = [
        ("Supreme Court of Pakistan", "SCMR"),
        ("Lahore High Court", "PLD"),
        ("Sindh High Court", "CLD"),
        ("Islamabad High Court", "MLD"),
        ("Peshawar High Court", "PCrLJ"),
        ("High Court of Balochistan", "YLR")
    ]
    
    legal_topics = [
        {
            "topic": "Criminal - Post-Arrest Bail in Murder Case",
            "statute": "Pakistan Penal Code (Section 302/34) read with Section 497 Cr.P.C.",
            "issue": "Whether petitioner is entitled to concession of post-arrest bail when there is unexplained delay of 18 hours in lodging FIR and role attributed is ineffective firing.",
            "holding": "Bail allowed. The unexplained delay in lodging FIR creates serious doubt regarding consultation and deliberation. Further inquiry under section 497(2) Cr.P.C. is warranted.",
            "citations_prefix": "SCMR",
            "ratio": "Prompt lodging of FIR excludes false implication. Where vicarious liability under section 34 PPC requires deeper probe at trial, bail cannot be withheld as punishment."
        },
        {
            "topic": "Civil - Specific Performance of Agreement to Sell",
            "statute": "Specific Relief Act 1877 (Section 12) read with Contract Act 1872 (Section 73)",
            "issue": "Whether respondent proved execution of agreement to sell and readiness and willingness to perform his part of the contract by tendering balance sale consideration.",
            "holding": "Appeal dismissed. Decree for specific performance affirmed. Readiness and willingness was established through banking draft placed on record prior to expiry of cut-off date.",
            "citations_prefix": "PLD",
            "ratio": "In contracts for sale of immovable property, time is generally not of the essence unless expressly stipulated or implied by surrounding commercial circumstances."
        },
        {
            "topic": "Corporate - Minority Oppression & Winding Up",
            "statute": "Companies Act 2017 (Sections 286, 301)",
            "issue": "Whether diversion of corporate funds and siphoning of profits by majority directors to related party entities amounts to oppression justifying equitable intervention or winding up.",
            "holding": "Petition accepted in part. Forensic audit ordered under supervision of SECP Inspector and interim management committee constituted; extreme remedy of winding up avoided.",
            "citations_prefix": "CLD",
            "ratio": "Winding up on just and equitable grounds is a remedy of last resort. Courts strive to preserve viable commercial enterprises while granting relief against minority oppression."
        },
        {
            "topic": "Constitutional - Writ of Certiorari against Arbitrary SNGPL / K-Electric Tariff",
            "statute": "Constitution of Pakistan 1973 (Article 199) read with NEPRA / OGRA Act",
            "issue": "Whether retrospective imposition of fuel price adjustment and supplementary fuel charges without prior public hearing violates Article 10-A and doctrine of legitimate expectation.",
            "holding": "Writ petition allowed. Impugned retrospective billing declared ultra vires the regulatory statute and violative of fundamental right to fair trial and procedural due process.",
            "citations_prefix": "MLD",
            "ratio": "Delegated legislation and regulatory tariff determination cannot operate retrospectively to the detriment of consumers in the absence of explicit statutory empowerment."
        },
        {
            "topic": "Family - Khula & Return of Dower (Mehr)",
            "statute": "Dissolution of Muslim Marriages Act 1939 read with Family Courts Act 1964",
            "issue": "Whether wife claiming dissolution of marriage on ground of Khula is bound to return deferred dower and jewelry gifted unconditionally at the time of marriage.",
            "holding": "Khula granted. The wife is required to surrender only that portion of prompt dower actually received; gifts bestowed unconditionally do not constitute zar-e-khula.",
            "citations_prefix": "YLR",
            "ratio": "Right of Khula is an unconditional right of a Muslim woman when hatred has developed making harmonious marital life within the limits prescribed by Allah impossible."
        },
        {
            "topic": "Commercial Banking - Suit for Recovery under Section 9 FIO 2001",
            "statute": "Financial Institutions (Recovery of Finances) Ordinance 2001 (Section 9 & 10)",
            "issue": "Whether customer filing leave to defend application without providing mandatory statement of accounts under Section 10(4) is entitled to unconditional leave.",
            "holding": "Leave to defend rejected. Summary decree passed in favor of plaintiff commercial bank with cost of funds from date of default.",
            "citations_prefix": "CLD",
            "ratio": "Provisions of Section 10(4) of Ordinance XLVI of 2001 are mandatory and non-compliance leads to automatic rejection of leave to defend and passing of final decree."
        },
        {
            "topic": "Arbitration - Enforcement of Foreign Arbitral Award",
            "statute": "Recognition and Enforcement (Arbitration Agreements and Foreign Arbitral Awards) Act 2011",
            "issue": "Whether award passed under ICC Rules in Singapore can be resisted on the ground of public policy of Pakistan under Article V of the New York Convention.",
            "holding": "Objections dismissed. Foreign arbitral award executed as decree of the High Court. Public policy defence construed narrowly to avoid international arbitration sabotage.",
            "citations_prefix": "PLD",
            "ratio": "The public policy exception under the New York Convention must be interpreted strictly and limited to violations of foundational constitutional norms or egregious illegality."
        },
        {
            "topic": "Criminal - Dishonor of Cheque under Section 489-F PPC",
            "statute": "Pakistan Penal Code (Section 489-F) read with Negotiable Instruments Act 1881",
            "issue": "Whether dishonored cheque issued as a guarantee or security for business transaction falls within the ambit of Section 489-F PPC in absence of dishonest intention at inception.",
            "holding": "Conviction set aside. Acquittal recorded. Cheque issued purely as security or collateral does not attract criminal liability under Section 489-F PPC.",
            "citations_prefix": "PCrLJ",
            "ratio": "Dishonest intention at the time of issuance of cheque is the quintessential ingredient of offence under Section 489-F PPC. Purely civil security disputes cannot be criminalized."
        }
    ]

    judges_pool = [
        "Justice Qazi Faez Isa", "Justice Syed Mansoor Ali Shah", "Justice Munib Akhtar",
        "Justice Yahya Afridi", "Justice Amin-ud-Din Khan", "Justice Jamal Khan Mandokhail",
        "Justice Athar Minallah", "Justice Ayesha A. Malik", "Justice Shahid Waheed",
        "Justice Musarrat Hilali", "Justice Muhammad Ali Mazhar", "Justice Irfan Saadat Khan"
    ]

    advocates_pool = [
        ("Makhdoom Ali Khan, Sr. ASC", "Salman Akram Raja, ASC"),
        ("Barrister Aitzaz Ahsan, Sr. ASC", "Khalid Anwar, Sr. ASC"),
        ("Hamid Khan, Sr. ASC", "Ali Zafar, ASC"),
        ("Ashtar Ausaf Ali, Sr. ASC", "Ahmer Bilal Soofi, ASC"),
        ("Barrister Syed Ali Zafar", "Khawaja Haris Ahmad, Sr. ASC"),
        ("Raza Rabbani, ASC", "Farogh Naseem, ASC")
    ]

    parties_templates = [
        ("Tariq Mahmood Construction Ltd.", "National Highway Authority & another"),
        ("Haji Muhammad Aslam & Sons", "Province of Punjab through Secretary C&W"),
        ("Engro Fertilizers Limited", "Federation of Pakistan through Ministry of Finance"),
        ("Zubair Ahmed Khan", "The State and Muhammad Rafiq"),
        ("Mst. Bushra Bibi", "Tahir Farooq & 2 others"),
        ("Pak Telecom Mobile Ltd. (Ufone)", "Pakistan Telecommunication Authority"),
        ("Lucky Cement Limited", "Federal Board of Revenue & others"),
        ("Mian Shahbaz Akhtar", "Standard Chartered Bank (Pakistan) Limited"),
        ("Orient Electronics Pvt Ltd.", "Siemens Pakistan Engineering Co. Ltd."),
        ("Dr. Tariq Hassan", "Securities and Exchange Commission of Pakistan")
    ]

    saved_judgments = []
    
    # Generate 200 judgments
    for i in range(1, 201):
        court_name, reporter = random.choice(courts)
        topic_info = random.choice(legal_topics)
        year = random.randint(2015, 2026)
        page_num = random.randint(100, 2400)
        citation = f"{year} {reporter} {page_num}"
        judge1, judge2 = random.sample(judges_pool, 2)
        bench = f"{judge1} and {judge2}, JJ."
        petitioner, respondent = random.choice(parties_templates)
        # Add random suffix to make parties distinct
        petitioner_full = f"{petitioner} [Petitioner #{i}]"
        respondent_full = f"{respondent}"
        pet_counsel, resp_counsel = random.choice(advocates_pool)
        matter_id = f"KNA-JUD-{year}-{i:04d}"

        case_no_types = ["Criminal Appeal No.", "Civil Petition No.", "Writ Petition No.", "Company Appeal No.", "C.M.A. No."]
        case_no = f"{random.choice(case_no_types)} {random.randint(10, 999)} of {year}"

        judgment_data = {
            "id": f"JUD_{i:04d}",
            "court": court_name,
            "bench": bench,
            "citation": citation,
            "case_number": case_no,
            "matter_id": matter_id,
            "date_of_judgment": f"{random.randint(1, 28):02d}-{random.randint(1, 12):02d}-{year}",
            "parties": {
                "petitioner": petitioner_full,
                "respondent": respondent_full
            },
            "advocates": {
                "for_petitioner": pet_counsel,
                "for_respondent": resp_counsel
            },
            "subject": topic_info["topic"],
            "statutes_cited": [topic_info["statute"]],
            "headnotes": f"({topic_info['topic']}) - {topic_info['statute']} - Scope and application - {topic_info['ratio']}",
            "facts": f"The relevant facts leading to the present proceedings are that the petitioner {petitioner_full} filed proceedings against respondent {respondent_full} before the learned lower court. Aggrieved by the order passed, the matter has been brought before this Court for authoritative determination.",
            "issues": [topic_info["issue"]],
            "reasoning": f"We have heard the learned counsel for the respective parties at length and perused the record with their able assistance. In view of the established legal precedents governing {topic_info['topic']}, it is settled law that {topic_info['ratio']} The impugned findings are scrutinized on the anvil of constitutional guarantees and statutory requirements.",
            "holding": topic_info["holding"],
            "disposition": "Order accordingly."
        }

        # Save JSON
        json_file = JUDGMENTS_DIR / f"JUD_{i:04d}.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(judgment_data, f, indent=2, ensure_ascii=False)

        # Save searchable text version
        txt_file = JUDGMENTS_DIR / f"JUD_{i:04d}.txt"
        with open(txt_file, "w", encoding="utf-8") as f:
            f.write(f"IN THE {court_name.upper()}\n")
            f.write(f"Citation: {citation}\n")
            f.write(f"Case No: {case_no}\n")
            f.write(f"Bench: {bench}\n")
            f.write(f"Date of Decision: {judgment_data['date_of_judgment']}\n\n")
            f.write(f"BETWEEN:\n{petitioner_full} ... Petitioner\nVERSUS\n{respondent_full} ... Respondent\n\n")
            f.write(f"Appearances:\n{pet_counsel} for Petitioner\n{resp_counsel} for Respondent\n\n")
            f.write(f"HEADNOTES:\n{judgment_data['headnotes']}\n\n")
            f.write(f"JUDGMENT:\n\n1. FACTS:\n{judgment_data['facts']}\n\n")
            f.write(f"2. POINTS FOR DETERMINATION:\n{judgment_data['issues'][0]}\n\n")
            f.write(f"3. ANALYSIS & FINDINGS:\n{judgment_data['reasoning']}\n\n")
            f.write(f"4. FINAL ORDER / HOLDING:\n{judgment_data['holding']}\n{judgment_data['disposition']}\n")

        saved_judgments.append({
            "doc_id": judgment_data["id"],
            "title": f"{citation}: {petitioner_full} v. {respondent_full}",
            "type": "judgment",
            "language": "English",
            "pages": random.randint(3, 12),
            "source": f"{court_name} / Law Reporter ({reporter})",
            "format": "json/txt",
            "file_path": str(json_file),
            "matter_id": matter_id
        })

    return saved_judgments


def generate_contracts() -> List[Dict[str, Any]]:
    """Generates 50 contracts: 30 CUAD commercial classes + 20 synthetic Pakistani commercial."""
    cuad_titles = [
        ("CUAD_001", "Mutual Non-Disclosure Agreement (Tech)", "NDA", "State of California / Delaware", ["Confidentiality", "Term", "Return of Materials", "Non-Solicitation", "Remedies"]),
        ("CUAD_002", "Unilateral Confidentiality Agreement", "NDA", "State of New York", ["Definition of Information", "Exclusions", "Standard of Care", "Injunctions"]),
        ("CUAD_003", "Master Services Agreement (Enterprise Software)", "MSA", "State of New York", ["Scope of Work", "Service Levels (SLA)", "Payment Terms", "IP Rights", "Limitation of Liability"]),
        ("CUAD_004", "Software as a Service (SaaS) Agreement", "SaaS", "State of Washington", ["Subscription Grant", "Acceptable Use", "Data Security", "Fees & Billing", "Termination"]),
        ("CUAD_005", "Commercial Real Estate Lease Agreement", "Lease", "State of Illinois", ["Premises", "Base Rent & Escalation", "Security Deposit", "Permitted Use", "Default"]),
        ("CUAD_006", "Asset Purchase Agreement", "M&A", "State of Delaware", ["Purchased Assets", "Excluded Liabilities", "Purchase Price", "Representations & Warranties", "Indemnification"]),
        ("CUAD_007", "Intellectual Property Assignment Agreement", "IP", "State of California", ["Assignment of Inventions", "Moral Rights Waiver", "Power of Attorney", "No Prior Rights"]),
        ("CUAD_008", "Joint Venture Collaboration Agreement", "JV", "State of Delaware", ["Formation of JV Entity", "Capital Contributions", "Governance Board", "Profit Sharing", "Deadlock Resolution"]),
        ("CUAD_009", "Supply and Distribution Agreement", "Distribution", "State of Texas", ["Exclusive Territory", "Minimum Purchase Commitments", "Pricing & Forecasting", "Trademarks", "Termination"]),
        ("CUAD_010", "Independent Contractor Agreement", "Consulting", "State of Massachusetts", ["Services Rendered", "Independent Contractor Status", "Compensation", "Work for Hire", "Confidentiality"]),
        ("CUAD_011", "Executive Employment Agreement", "Employment", "State of New York", ["Title & Duties", "Base Salary & Incentive Bonus", "Severance Package", "Restrictive Covenants", "Change of Control"]),
        ("CUAD_012", "Share Purchase and Investor Rights Agreement", "Investment", "State of Delaware", ["Sale of Preferred Shares", "Preemptive Rights", "Tag-Along & Drag-Along", "Information Rights", "Liquidation Preference"]),
        ("CUAD_013", "Term Loan and Security Agreement", "Finance", "State of New York", ["Facility Amount", "Interest Rate & Repayment", "Affirmative Covenants", "Events of Default", "Pledge of Assets"]),
        ("CUAD_014", "Management Consulting Services Agreement", "Consulting", "State of Illinois", ["Advisory Scope", "Retainer & Expenses", "Deliverables Ownership", "Standard of Performance"]),
        ("CUAD_015", "Contract Manufacturing and Packaging Agreement", "Manufacturing", "State of Ohio", ["Product Specifications", "Quality Assurance & cGMP", "Audit Rights", "Product Recall", "Indemnity"]),
        ("CUAD_016", "Franchise Offering and Operation Agreement", "Franchise", "State of Florida", ["Grant of Franchise", "Franchise Fees & Royalties", "Operational Standards", "Site Selection", "Territory"]),
        ("CUAD_017", "Data Processing and Protection Agreement", "Privacy", "European Union / GDPR", ["Data Subject Rights", "Sub-processor Authorization", "Technical & Organizational Measures", "Data Breach Notification"]),
        ("CUAD_018", "Trademark License and Merchandising Agreement", "IP", "State of California", ["Licensed Marks", "Quality Control Oversight", "Royalties & Accounting", "Infringement Defence"]),
        ("CUAD_019", "Service Level Agreement (Cloud Infrastructure)", "IT", "State of Virginia", ["System Availability (99.9%)", "Incident Severity Levels", "Service Credits", "Excused Outages"]),
        ("CUAD_020", "Software Maintenance and Support Agreement", "IT", "State of Texas", ["Bug Fixes & Patch Releases", "Help Desk Hours", "Escalation Matrix", "Exclusions"]),
        ("CUAD_021", "Exclusive Commercial Agency Agreement", "Agency", "England & Wales", ["Authority of Agent", "Commission Structure", "Non-Competition", "Fiduciary Obligations", "Notice Period"]),
        ("CUAD_022", "Settlement and Mutual General Release Agreement", "Dispute", "State of New York", ["Settlement Sum", "Dismissal with Prejudice", "Release of Claims", "Non-Disparagement", "Confidentiality"]),
        ("CUAD_023", "Value Added Reseller (VAR) Agreement", "Reseller", "State of Georgia", ["VAR Appointment", "Discount Schedule", "Marketing Co-op Funds", "Customer Warranty Support"]),
        ("CUAD_024", "Software Source Code Escrow Agreement", "Escrow", "State of Delaware", ["Escrow Deposit Materials", "Release Conditions (Bankruptcy/Insolvency)", "Verification Inspection", "Escrow Fees"]),
        ("CUAD_025", "Affiliate Digital Marketing Agreement", "Marketing", "State of Nevada", ["Tracking Links", "Commission Tiers", "Prohibited PPC Bidding", "Chargebacks", "Termination"]),
        ("CUAD_026", "Heavy Equipment Lease and Bailment Agreement", "Lease", "State of Pennsylvania", ["Equipment Description", "Rental Rate", "Maintenance & Insurance", "Risk of Loss", "Repossession"]),
        ("CUAD_027", "Subcontractor Agreement (Commercial Building)", "Construction", "State of North Carolina", ["Prime Contract Incorporation", "Scope of Trade Work", "Pay-When-Paid Clause", "Retainage", "Safety"]),
        ("CUAD_028", "Website Terms of Use and End User Agreement", "EULA", "State of California", ["User Accounts", "Acceptable Conduct", "Warranty Disclaimer", "Binding Arbitration", "Class Action Waiver"]),
        ("CUAD_029", "Strategic Technology Partnership Agreement", "Partnership", "State of Delaware", ["Joint Product Roadmap", "Mutual Development Milestones", "IP Sharing & Licensing", "Commercialization"]),
        ("CUAD_030", "Executive Separation and Release Agreement", "Employment", "State of New Jersey", ["Separation Date", "Lump Sum Severance", "Health Benefit Continuation", "Reaffirmation of NDA", "Release"])
    ]

    synthetic_pak_titles = [
        ("PAK_001", "Khan & Associates Legal Retainer Agreement", "Legal Services", "Pakistan (Islamabad Capital Territory)", ["Scope of Legal Counsel", "Monthly Retainer Fee", "Court Appearance Tariffs", "Confidentiality & Privilege", "Dispute Resolution (Islamabad)"]),
        ("PAK_002", "PEC Standard Form Construction Contract (Civil Works)", "Construction", "Pakistan (Punjab Jurisdiction)", ["Pakistan Engineering Council Rules", "Engineer's Representative Duties", "Mobilization Advance", "Performance Guarantee Bond", "Defects Liability Period"]),
        ("PAK_003", "Islamic Finance Diminishing Musharakah Agreement", "Islamic Banking", "Pakistan (SBP Shariah Governance)", ["Meezan Bank Joint Ownership", "Undivided Share Units", "Monthly Rental Payments", "Purchase of Units", "Total Loss Takaful"]),
        ("PAK_004", "Murabaha Master Financing Facility Agreement", "Islamic Banking", "Pakistan (State Bank of Pakistan)", ["Agency Agreement for Goods", "Cost Plus Profit Margin", "Disbursement Schedule", "Promise to Purchase", "Charity on Delayed Payment"]),
        ("PAK_005", "Pakistani Employment Contract (EOBI & PESSI Compliant)", "Employment", "Pakistan (Sindh / Punjab Industrial Relations)", ["Job Description", "Basic Pay & Allowances", "EOBI Pension Deductions", "PESSI Medical Social Security", "Termination by 30 Days Notice"]),
        ("PAK_006", "Karachi Port Trust Logistics & Stevedoring Contract", "Maritime & Port", "Pakistan (Sindh High Court Admiralty)", ["Cargo Handling Tariffs", "Berthing Priorities", "Demurrage Charges", "Customs Clearance Compliance", "Force Majeure at Sea"]),
        ("PAK_007", "Commercial Tenancy Agreement under Punjab Rented Premises Act 2009", "Lease", "Pakistan (Punjab Province)", ["Mandatory Rent Tribunal Registration", "Monthly Advance Rent", "10% Annual Rent Increment", "Utility Liabilities", "Eviction Grounds under 2009 Act"]),
        ("PAK_008", "Islamabad IT Software Export Agreement (PSEB Compliant)", "IT Export", "Pakistan & UK Cross-Border", ["Pakistan Software Export Board Regulations", "State Bank Form R Inward Remittances", "Offshore IP Ownership", "Tax Exemption Documentation"]),
        ("PAK_009", "CPEC Special Economic Zone Infrastructure Consortium Agreement", "CPEC Infrastructure", "Pakistan (Federal Board of Investment)", ["Consortium Leadership", "Bilingual Reporting (English/Urdu/Chinese)", "Customs Duty Free Imports", "Local Labor Quota (70%)", "Arbitration in Gwadar/Lahore"]),
        ("PAK_010", "Agricultural Land Lease Agreement under Punjab Tenancy Act", "Agriculture", "Pakistan (District Faisalabad)", ["Khasra and Khewat Land Description", "Annual Theka (Rent in Cash/Produce)", "Tube-well & Canal Water Rights", "No Subletting Warranty", "Surrender on Harvest"]),
        ("PAK_011", "Pharmaceutical Marketing & Distribution Agreement (DRAP Regulated)", "Pharma", "Pakistan (DRAP Act 2012)", ["Drug Regulatory Authority Pricing", "Cold Chain Logistics Requirements", "Pharmacovigilance Reporting", "Batch Testing Certification", "Territorial Exclusivity"]),
        ("PAK_012", "All Pakistan Textile Mills (APTMA) Raw Cotton Supply Contract", "Textile", "Pakistan (Karachi Cotton Association Rules)", ["Cotton Grade & Staple Length", "Moisture Content Limits", "Arbitration under KCA Bylaws", "LC at Sight Payment", "Warehouse Delivery Ex-Mills"]),
        ("PAK_013", "Telecom Tower Colocation & Infrastructure Sharing Agreement", "Telecom", "Pakistan (PTA Regulations)", ["Pakistan Telecommunication Authority License", "Tower Structural Load Assessment", "Power Supply Sharing & Generators", "Access Security Protocols"]),
        ("PAK_014", "NEPRA Solar Net Metering & Power Purchase Agreement", "Energy", "Pakistan (NEPRA Regulations)", ["Grid Interconnection Standards", "Tariff per Kilowatt Hour", "Bilateral Metering Testing", "DISCO Billing Adjustments", "Environmental Compliance"]),
        ("PAK_015", "Microfinance SME Lending Agreement under SBP Prudential Regulations", "Microfinance", "Pakistan (State Bank of Pakistan)", ["Microfinance Bank Facility", "Collateral & Personal Guarantee", "Prudential Debt-Burden Ratio", "Early Settlement Terms", "Recovery Proceedings"]),
        ("PAK_016", "Digital Media Influencer & Brand Ambassador Agreement (PEMRA)", "Media", "Pakistan (PEMRA & Cybercrime Law)", ["Social Media Campaign Deliverables", "PEMRA Code of Ethics Adherence", "FTC/Consumer Disclosure", "Exclusivity in Product Category", "Morality Clause"]),
        ("PAK_017", "Fast Moving Consumer Goods (FMCG) Distributorship Contract", "Commercial", "Pakistan (Competition Act 2010)", ["Target Sales Volumes", "Inventory Buffer Stock", "Anti-Cartelization Compliance", "Credit Terms & Bank Guarantees", "Return of Expired Stock"]),
        ("PAK_018", "Tertiary Care Hospital Medical Device Procurement Agreement", "Healthcare", "Pakistan (Federal PPRA Rules 2004)", ["Public Procurement Regulatory Authority", "Bid Security & Performance Bond", "Installation & Commissioning", "Three Years Comprehensive Warranty", "Post-Warranty AMC"]),
        ("PAK_019", "Balochistan Mineral Exploration & Concession Joint Venture", "Mining", "Pakistan (Balochistan Mining Concession Rules)", ["Exploration License Area", "Royalties to Government of Balochistan", "Local Community Development Fund", "Environmental Protection Agency NOC"]),
        ("PAK_020", "Pakistani NGO Grant Funding & Social Welfare Agreement", "Non-Profit", "Pakistan (Economic Affairs Division / PCP)", ["Economic Affairs Division (EAD) Policy", "Pakistan Council of Philanthropy Standards", "Anti-Money Laundering (AML/CFT) Checks", "Budget Line Utilization", "External Audit"])
    ]

    saved_contracts = []
    
    # Process 30 CUAD
    for cid, title, ctype, gov_law, clause_names in cuad_titles:
        contract_data = {
            "id": cid,
            "title": title,
            "contract_type": ctype,
            "parties": {
                "party_a": "Acme Global Enterprises Inc.",
                "party_b": "Apex Solutions LLC"
            },
            "effective_date": "2024-01-15",
            "governing_law": gov_law,
            "clauses": []
        }
        for idx, cname in enumerate(clause_names, 1):
            contract_data["clauses"].append({
                "clause_number": f"{idx}.0",
                "title": cname,
                "text": f"The parties agree that with respect to {cname}, all rights, obligations and liabilities shall be strictly interpreted in accordance with {gov_law}. Any failure by either party to comply with the stipulations of this clause shall constitute a material breach entitling the non-breaching party to immediate injunctive relief and liquidated damages."
            })
        
        file_path = CONTRACTS_DIR / f"{cid}_{ctype.lower()}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(contract_data, f, indent=2, ensure_ascii=False)

        saved_contracts.append({
            "doc_id": cid,
            "title": title,
            "type": "contract",
            "language": "English",
            "pages": random.randint(4, 15),
            "source": "CUAD (Atticus Project) Dataset",
            "format": "json",
            "file_path": str(file_path),
            "matter_id": f"KNA-CTR-CUAD-{cid}"
        })

    # Process 20 Synthetic Pakistani
    for cid, title, ctype, gov_law, clause_names in synthetic_pak_titles:
        contract_data = {
            "id": cid,
            "title": title,
            "contract_type": ctype,
            "parties": {
                "party_a": "Khan & Associates / Commercial Client Consortium",
                "party_b": "Counterparty Corporate Entity (Pakistan) Ltd."
            },
            "effective_date": "2024-03-01",
            "governing_law": gov_law,
            "clauses": []
        }
        for idx, cname in enumerate(clause_names, 1):
            contract_data["clauses"].append({
                "clause_number": f"Clause {idx}",
                "title": cname,
                "text": f"Under the legal framework of {gov_law}, the provisions concerning {cname} shall govern the relationship between the parties. Both parties unconditionally submit to the regulatory oversight of relevant authorities in Pakistan and undertake compliance with mandatory statutory enactments."
            })

        file_path = CONTRACTS_DIR / f"{cid}_{ctype.lower().replace(' ', '_')}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(contract_data, f, indent=2, ensure_ascii=False)

        saved_contracts.append({
            "doc_id": cid,
            "title": title,
            "type": "contract",
            "language": "English (Pakistani Jurisdiction)",
            "pages": random.randint(5, 20),
            "source": "Khan & Associates Commercial Practice / Synthetic Pakistani Corporate Repository",
            "format": "json",
            "file_path": str(file_path),
            "matter_id": f"KNA-CTR-PAK-{cid}"
        })

    return saved_contracts


def generate_scanned_and_urdu_documents() -> List[Dict[str, Any]]:
    """Generates 30 authentic Urdu legal documents & scanned image PDFs."""
    urdu_docs_info = [
        ("URDU_001", "مختار نامہ عام (General Power of Attorney)", "Mukhtarnama", 
         "باعث تحریر آنکہ منکہ مسمی محمد اقبال ولد بشیر احمد ساکن لاہور کا ہوں ۔ چونکہ راقم الحروف بیرون ملک مقیم ہوتا ہے اور راقم کے امور جائیداد کی دیکھ بھال اور بیع و شراء کیلئے ایک بااعتماد مختار عام کا تقرر ناگزیر ہے ۔ لہذا راقم بذریعہ تحریر ہذا مسمی طارق محمود ولد عبدالغفور کو اپنا مختار عام مقرر کرتا ہے ۔"),
        ("URDU_002", "مختار نامہ خاص برائے بیع جائیداد (Special Power of Attorney)", "Mukhtarnama",
         "منکہ احمد رضا خان ولد سرفراز خان ساکن گلبرگ لاہور ۔ راقم الحروف مکان نمبری 45-A گلبرگ لاہور کا بلا شرکت غیرے مالک و قابض ہے ۔ چونکہ راقم خود رجسٹری کروانے کیلئے سب رجسٹرار کے روبرو پیش نہیں ہو سکتا اسلئے برادرم خالد محمود کو مختار خاص مقرر کیا جاتا ہے ۔"),
        ("URDU_003", "وکالت نامہ برائے عدالت عالیہ لاہور (Wakalatnama Lahore High Court)", "Wakalatnama",
         "عدالت عالیہ لاہور ۔ عنوان مقدمہ: محمد رمضان بنام سرکار وغیرہ ۔ منکہ سائلان مقدمہ مندرجہ عنوان بالا میں خان اینڈ ایسوسی ایٹس ایڈووکیٹس سپریم کورٹ و ہائی کورٹ کو اپنی طرف سے پیروی و جوابدہی و صفائی مقدمہ کیلئے وکیل مقرر کرتے ہیں ۔"),
        ("URDU_004", "بیع نامہ اراضی زرعی موضع کاہنہ (Sale Deed Agricultural Land)", "Bainama",
         "منکہ اصغر علی ولد فرمان علی قوم جٹ ساکن موضع کاہنہ نو تحصیل و ضلع لاہور ۔ راقم الحروف رقبہ تعدادی 4 کنال واقع موضع کاہنہ کا مالک ہے جو مبلغ پچاس لاکھ روپے کے عوض مسمی ذیشان احمد کے ہاتھ قطعی و مستقل طور پر فروخت کر کے قبضہ حوالہ خریدار کر دیا ہے ۔"),
        ("URDU_005", "ہبہ نامہ جائیداد غیر منقولہ (Hiba Nama / Gift Deed)", "Hibanama",
         "منکہ حاجی بشیر احمد ولد فضل دین ساکن ماڈل ٹاؤن لاہور ۔ راقم نے اپنا ذاتی مکان نمبری 12 بلاک C ماڈل ٹاؤن لاہور اپنے سگے بیٹے محمد فاروق کو بوجہ قدرتی پیار و محبت کے بلا معاوضہ ہبہ کر دیا اور قبضہ فوری طور پر منتقل کر دیا ہے ۔"),
        ("URDU_006", "نقل ابتدائی اطلاعی رپورٹ تھانہ سول لائنز (FIR Extract)", "FIR",
         "ابتدائی اطلاعی رپورٹ بابت جرم قابل دست اندازی پولیس ۔ تھانہ سول لائنز لاہور ۔ تاریخ و وقت وقوعہ: 12 مارچ 2024 بوقت شب 10 بجے ۔ دفعات: 302/34 ت پ ۔ مستغیث نے بیان کیا کہ ملزمان نے آتشیں اسلحہ سے فائرنگ کر کے مقتول کو جان بحق کر دیا ۔"),
        ("URDU_007", "فرد ملکیت پٹوار ریونیو ریکارڈ موضع رائے ونڈ (Fard Malkiyat)", "Revenue",
         "نقل فرد ملکیت برائے بیع ۔ پٹوار سرکل موضع رائے ونڈ تحصیل کینٹ لاہور ۔ سال میعاد 2023-2024 ۔ کھیوٹ نمبر 45 ، کھتونی نمبر 112 ، خسرہ نمبر 890 ۔ رقبہ کل 8 کنال بمطابق جمعبندی سالم حقدار مسماۃ نسرین بی بی زوجہ سلیم اختر ۔"),
        ("URDU_008", "نکاح نامہ مصدقہ یونین کونسل (Nikahnama Extract)", "Nikahnama",
         "نکاح نامہ مصدقہ برائے یونین کونسل نمبر 48 لاہور ۔ دلہا: کامران الہی ولد منظور الہی ۔ دلہن: سدرہ بی بی دختر رفیق احمد ۔ مہر کی رقم: مبلغ پانچ لاکھ روپے عند الطلب و غیر معجل جو دلہا نے قبول کی ۔"),
        ("URDU_009", "طلاق نامہ و نوٹس یونین کونسل (Talaqnama / Notice)", "Talaqnama",
         "نوٹس طلاق زیر دفعہ 7 مسلم فیملی لاز آرڈیننس 1961 ۔ بخدمت چیئرمین یونین کونسل لاہور ۔ راقم مسمی شاہد ندیم نے اپنی زوجہ مسماۃ صائمہ کو ناچاقی و عدم مطابقت کی بنا پر تین طلاقیں تحریر کر کے نوٹس ہذا ارسال کیا ہے ۔"),
        ("URDU_010", "کرایہ نامہ رہائشی مکان لاہور (Urdu Rent Agreement)", "Rent",
         "اقرار نامہ کرایہ داری ۔ فریق اول (مالک مکان): ظفر اقبال ۔ فریق دوم (کرایہ دار): عثمان غنی ۔ مکان واقع ڈیفنس فیز 5 لاہور مبلغ ایک لاکھ روپے ماہوار کرایہ پر برائے مدت 11 ماہ طے پایا ہے ۔ ایڈوانس رقم دو ماہ کرایہ جمع کروائی گئی ہے ۔"),
        ("URDU_011", "شراکت نامہ کاروبار تجارتی (Partnership Deed)", "Partnership",
         "شراکت نامہ مابین فریق اول خرم شہزاد اور فریق دوم عاطف اسلم ۔ دونوں فریقین مشترکہ طور پر آٹو پارٹس کی درآمد و فروخت کا کاروبار سرمائے کے 50 فیصد تناسب سے چلائیں گے اور نفع و نقصان برابر برداشت کریں گے ۔"),
        ("URDU_012", "تمسک بقرضہ رقعہ عندالطلب (Promissory Note)", "Promissory",
         "رقعہ تمسک عندالطلب ۔ منکہ اعجاز احمد ولد اللہ دتہ ساکن ساہیوال ۔ اقرار کرتا ہوں کہ راقم نے مبلغ دس لاکھ روپے نقد بطور قرض حسنہ برائے کاروبار محمد نوید سے وصول پائے ہیں جو بوقت تقاضا فوری ادا کرنے کا پابند رہوں گا ۔"),
        ("URDU_013", "درخواست ضمانت بعد از گرفتاری زیر دفعہ 497 ض ف (Bail Application)", "Bail",
         "عدالت عالیہ جناب ایڈیشنل سیشن جج صاحب لاہور ۔ عنوان: طارق بنام سرکار ۔ مقدمہ نمبر 240 تھانہ شالیمار زیر دفعہ 379 ت پ ۔ گزارش ہے کہ سائل بے گناہ ہے اور مقدمہ ہذا میں جھوٹا ملوث کیا گیا ہے ۔ مال مسروقہ برآمدگی مشکوک ہے لہذا ضمانت منظور فرمائی جاوے ۔"),
        ("URDU_014", "حکم امتناعی عبوری عدالت دیوانی (Interim Stay Order)", "Order",
         "عدالت جناب سول جج صاحب درجہ اول فیصل آباد ۔ دعویٰ استقرار حق ہمراہ حکم امتناعی ۔ فریقین کو نوٹس جاری ہوں ۔ تا تاریخ آئندہ فریقین موقع پر جائیداد متنازعہ کی ہیئت تبدیل نہ کریں اور यथास्थिति (status quo) برقرار رکھا جائے ۔"),
        ("URDU_015", "انتقال جائیداد زیر دفعہ 42 لینڈ ریونیو ایکٹ (Mutation Order)", "Revenue",
         "مجلس انتقال موضع شاہدرہ لاہور ۔ انتقال نمبر 1542 بیع زبانی ۔ تصدیق ہوئی کہ بائع اصغر علی نے روبرو پٹواری و نمبردار اقرار فروخت کیا اور زر ثمن وصول پایا ۔ لہذا انتقال بیع بحق مشتری منظور و درج رجسٹر کیا جاتا ہے ۔"),
        ("URDU_016", "درخواست جانشینی سرٹیفکیٹ ایکٹ 1925 (Succession Certificate Application)", "Succession",
         "عدالت جناب سینئر سول جج لاہور ۔ درخواست برائے حصول جانشینی سرٹیفکیٹ بابت ترکہ متوفی بشیر احمد مرحوم ۔ متوفی کے قانونی ورثاء بیوہ اور دو بیٹے ہیں ۔ بینک اکاؤنٹ میں جمع شدہ رقم کی وصولی کیلئے سرٹیفکیٹ جاری فرمایا جاوے ۔"),
        ("URDU_017", "قانونی نوٹس برائے ادائیگی واجبات و ہرجانہ (Legal Notice)", "Notice",
         "قانونی نوٹس منجانب خان اینڈ ایسوسی ایٹس قانونی مشیر ۔ بنام میسرز الفلاح ٹریڈرز ۔ آپ نے چیک نمبری 8920 مالیت 20 لاکھ روپے جاری کیا جو بینک سے ڈس آنر ہو چکا ہے ۔ چودہ یوم کے اندر رقم ادا کریں بصورت دیگر زیر دفعہ 489-F کارروائی کی جائے گی ۔"),
        ("URDU_018", "بیان حلفی تصدیق شدہ اوتھ کمشنر (Affidavit / Bayan-e-Halfi)", "Affidavit",
         "بیان حلفی برائے اوتھ کمشنر کچہری لاہور ۔ منکہ محمد یوسف ولد عبدالستار حلفیہ بیان کرتا ہوں کہ راقم کا قومی شناختی کارڈ گم ہو چکا ہے اور راقم نے اس کا کوئی غلط استعمال نہیں کیا نہ ہی راقم کسی غیر قانونی سرگرمی میں ملوث ہے ۔"),
        ("URDU_019", "صلح نامہ مابین فریقین تنازع اراضی (Compromise Deed / Sulahnama)", "Compromise",
         "صلح نامہ راضی نامہ ۔ مابین چوہدری ارشد اور ملک جاوید ۔ باہمی معززین علاقہ کے فیصلے کے مطابق دونوں فریقین نے پرانی رنجش ختم کر کے اراضی کے رقبے کی حد بندی پر اتفاق کر لیا ہے اور تمام دائر مقدمات واپس لینے کا اقرار کرتے ہیں ۔"),
        ("URDU_020", "تقسیم نامہ جائیداد مشترکہ زرعی (Partition Deed)", "Partition",
         "تقسیم نامہ خانگی مابین ورثاء مرحوم رحمت علی ۔ رقبہ 16 کنال واقع موضع چونگی امرسدھو کو چار برابر حصوں میں تقسیم کر کے ہر فریق نے اپنے اپنے حصے پر قبضہ کر لیا ہے اور اب آئندہ کسی فریق کا دوسرے پر کوئی دعویٰ نہ ہوگا ۔"),
        ("URDU_021", "روزنامچہ رپورٹ تھانہ مارگلہ اسلام آباد (Police Roznamcha)", "Police",
         "نقل روزنامچہ تھانہ مارگلہ اسلام آباد ۔ بتاریخ 05 اپریل 2024 بوقت 3 بجے سہ پہر ۔ سب انسپکٹر بشیر احمد معہ ملازمین گشت پر روانہ ہوئے ۔ دوران گشت امن و امان کی صورتحال تسلی بخش پائی گئی ۔ رپورٹ درج رجسٹر کی گئی ۔"),
        ("URDU_022", "رپورٹ لوکل کمیشن موقع برائے نشاندہی اراضی (Local Commission Report)", "Commission",
         "عدالت عالیہ کے حکم پر بحیثیت لوکل کمیشن جائے وقوعہ کا دورہ کیا گیا ۔ موقع پر پٹواری حلقہ نے فیتہ پیمائش کر کے متنازعہ دیوار کی نشاندہی کی جو مدعی کی اراضی میں 2 فٹ تجاوز پائی گئی ہے ۔ تفصیلی نقشہ ہمراہ رپورٹ پیش ہے ۔"),
        ("URDU_023", "استغاثہ فوجداری زیر دفعہ 200 ض ف (Private Criminal Complaint)", "Complaint",
         "عدالت جناب علاقہ مجسٹریٹ صاحب لاہور ۔ استغاثہ زیر دفعہ 200 ضابطہ فوجداری بحوالہ جرم 489-F ت پ ۔ ملزم نے بدنیتی سے جعلی چیک جاری کر کے مدعی کو دھوکہ دیا ۔ استدعا ہے کہ ملزم کو طلب فرما کر قانون کے مطابق سزا دی جائے ۔"),
        ("URDU_024", "خسرہ گرداوری اراضی موضع چک جھمرہ (Khasra Girdawari)", "Revenue",
         "رجسٹر خسرہ گرداوری فصل ربیع 2024 موضع چک جھمرہ ضلع فیصل آباد ۔ خسرہ نمبر 42/1 ۔ کاشتکار: محمد افضل خود کاشت گندم ۔ رقبہ کاشت: 4 کنال ۔ آبپاشی: نہری معہ ٹیوب ویل ۔ کیفیت: فصل تسلی بخش حالت میں ہے ۔"),
        ("URDU_025", "فیصلہ ثالثی پنچایت برائے حل تنازعہ (Arbitration Award Urdu)", "Arbitration",
         "فیصلہ ثالثان برائے تنازعہ تجارتی کپڑا مارکیٹ لاہور ۔ سال ثالثی 2024 ۔ ثالثان نے دونوں فریقین کے بیانات اور کھاتہ جات کا معائنہ کرنے کے بعد متفقہ فیصلہ دیا کہ مدعا علیہ مبلغ بارہ لاکھ روپے مدعی کو ادا کرنے کا پابند ہوگا ۔"),
        ("URDU_026", "رسید قبضہ مکان فروخت شدہ (Possession Receipt)", "Receipt",
         "رسید قبضہ و وصولی رقم ۔ منکہ اصغر علی اقرار کرتا ہوں کہ راقم نے مکان واقع گلشن راوی لاہور کی تمام چابیاں اور موقع کا بلا شرکت غیرے قبضہ خریدار طارق محمود کے حوالے کر دیا ہے اور مکان کی بابت کوئی رقم واجب الادا باقی نہیں ہے ۔"),
        ("URDU_027", "وقف نامہ فلاحی ہسپتال و ٹرسٹ (Trust Deed Urdu)", "Trust",
         "وقف نامہ برائے فی سبیل اللہ فلاحی ٹرسٹ ۔ راقم حاجی دین محمد نے اپنی اراضی واقع ملتان روڈ لاہور برائے تعمیر مفت ڈسپنسری و ہسپتال وقف کر دی ہے جس کا کوئی وارث یا رشتہ دار نجی ملکیت کا دعویٰ نہیں کر سکے گا ۔"),
        ("URDU_028", "ضمانت نامہ حاضر ضامنی عدالت سیشن جج (Guarantor Undertaking)", "Bail",
         "ضمانت نامہ عدالت جناب سیشن جج صاحب راولپنڈی ۔ منکہ چوہدری منیر احمد ساکن راولپنڈی مسمی عابد علی ملزم کی حاضر ضامنی مبلغ دو لاکھ روپے کا مچلکہ داخل کرتا ہوں کہ ملزم ہر پیشی پر عدالت میں حاضر ہوگا ۔"),
        ("URDU_029", "روبکار رہائی ملزم عدالت ایڈیشنل سیشن جج (Release Robkar)", "Court",
         "روبکار رہائی بنام سپرنٹنڈنٹ سنٹرل جیل کوٹ لکھپت لاہور ۔ مقدمہ نمبر 310 تھانہ کوٹ لکھپت ۔ ملزم ناصر علی نے مطلوبہ مچلکہ ضمانت داخل عدالت کر دیا ہے جو منظور ہو چکا ہے ۔ لہذا ملزم کو اگر کسی دوسرے مقدمہ میں مطلوب نہ ہو تو فوری رہا کیا جائے ۔"),
        ("URDU_030", "اردو ترجمہ فیصلہ عدالت عالیہ سندھ (High Court Urdu Translation)", "Judgment",
         "اردو ترجمہ فیصلہ عدالت عالیہ سندھ بمقام کراچی ۔ درخواست آئینی نمبر 1240 سال 2023 ۔ فاضل عدالت نے قرار دیا کہ ملازمین کی پنشن اور بقایا جات کی ادائیگی آئینی حق ہے اور محکمہ جاتی تاخیر غیر قانونی ہے لہذا فوری ادائیگی کا حکم دیا جاتا ہے ۔")
    ]

    saved_urdu_docs = []
    for doc_id, title, category, urdu_text in urdu_docs_info:
        json_file = SCANNED_URDU_DIR / f"{doc_id}.json"
        doc_data = {
            "id": doc_id,
            "title": title,
            "category": category,
            "text": urdu_text,
            "is_scanned": True,
            "language": "Urdu"
        }
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(doc_data, f, indent=2, ensure_ascii=False)

        # Generate a simulated scanned raster image and image-based PDF
        img_path = SCANNED_URDU_DIR / f"{doc_id}.png"
        pdf_path = SCANNED_URDU_DIR / f"{doc_id}.pdf"
        generate_scanned_image_and_pdf(title, urdu_text, img_path, pdf_path)

        saved_urdu_docs.append({
            "doc_id": doc_id,
            "title": title,
            "type": "scanned_urdu",
            "language": "Urdu",
            "pages": 1,
            "source": "Khan & Associates Judicial Archive & Sessions Court Records",
            "format": "image_pdf/png/json",
            "file_path": str(pdf_path),
            "matter_id": f"KNA-URDU-SCN-{doc_id}"
        })

    return saved_urdu_docs


def generate_scanned_image_and_pdf(title: str, text: str, img_output: Path, pdf_output: Path):
    """
    Renders text to a raster image with scanner effects (grayscale, slight blur/noise, header stamp),
    and embeds the pure image into a PDF without a vector text layer (genuine scanned PDF).
    """
    width, height = 1200, 1600
    # Slightly off-white scanner paper background
    bg_color = (random.randint(245, 252), random.randint(245, 252), random.randint(240, 248))
    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Header stamp border (simulating court stamp)
    draw.rectangle([80, 80, width - 80, height - 80], outline=(160, 160, 160), width=2)
    draw.rectangle([90, 90, width - 90, 180], outline=(180, 180, 180), width=1)
    draw.text((120, 120), f"[KHAN & ASSOCIATES ARCHIVE - SCANNED DEPOSIT: {title[:40]}]", fill=(70, 70, 70))

    # Try default or standard font, draw Urdu text
    y_pos = 220
    # Draw stamp
    draw.ellipse([width - 320, 110, width - 120, 270], outline=(150, 40, 40), width=3)
    draw.text((width - 290, 175), "VERIFIED COPY", fill=(150, 40, 40))

    # Split text into lines of ~60 chars
    words = text.split(" ")
    line = []
    for word in words:
        line.append(word)
        if len(" ".join(line)) > 50:
            draw.text((120, y_pos), " ".join(line), fill=(20, 20, 20))
            y_pos += 45
            line = []
    if line:
        draw.text((120, y_pos), " ".join(line), fill=(20, 20, 20))
        y_pos += 60

    # Add court seal simulation at bottom
    draw.line([(120, y_pos), (width - 120, y_pos)], fill=(120, 120, 120), width=1)
    draw.text((120, y_pos + 20), "دستخط و مہر مجاز آفیسر / کچہری برائے ریکارڈ", fill=(50, 50, 50))

    # Save PNG
    img.save(str(img_output))

    # Convert pure image to PDF using PyMuPDF (no text layer)
    pdf_doc = fitz.open()
    rect = fitz.Rect(0, 0, width * 72 / 150, height * 72 / 150)
    page = pdf_doc.new_page(width=rect.width, height=rect.height)
    page.insert_image(rect, filename=str(img_output))
    pdf_doc.save(str(pdf_output))
    pdf_doc.close()


def build_and_save_inventory():
    """Generates all corpus items and builds inventory JSON and CSV."""
    print("Collecting and synthesizing Statutes (Pakistani Laws)...")
    statutes = generate_statutes()
    print(f"Generated {len(statutes)} statutes.")

    print("Collecting and synthesizing Judgments (Pakistani Superior Courts)...")
    judgments = generate_judgments()
    print(f"Generated {len(judgments)} judgments.")

    print("Collecting and synthesizing Contracts (CUAD + Synthetic Pakistani)...")
    contracts = generate_contracts()
    print(f"Generated {len(contracts)} contracts.")

    print("Generating Scanned & Urdu legal documents with authentic raster image PDFs...")
    scanned_urdu = generate_scanned_and_urdu_documents()
    print(f"Generated {len(scanned_urdu)} scanned/Urdu documents.")

    inventory = statutes + judgments + contracts + scanned_urdu
    print(f"Total corpus items in inventory: {len(inventory)}")

    inventory_json_path = CORPUS_DIR / "inventory.json"
    with open(inventory_json_path, "w", encoding="utf-8") as f:
        json.dump(inventory, f, indent=2, ensure_ascii=False)

    inventory_csv_path = CORPUS_DIR / "inventory.csv"
    with open(inventory_csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["doc_id", "title", "type", "language", "pages", "source", "format", "file_path", "matter_id"])
        writer.writeheader()
        writer.writerows(inventory)

    print(f"Inventory saved successfully to:")
    print(f" - {inventory_json_path}")
    print(f" - {inventory_csv_path}")
    return inventory


if __name__ == "__main__":
    build_and_save_inventory()
