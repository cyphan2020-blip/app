from fastapi import FastAPI, APIRouter, HTTPException, Query
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'constitutional_rights')]

# Create the main app without a prefix
app = FastAPI(title="Constitutional Rights API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class Amendment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    number: int
    title: str
    short_description: str
    full_text: str
    detailed_explanation: str
    ratification_date: str
    key_points: List[str]
    practical_applications: List[str]
    is_featured: bool = False

class CaseLaw(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    case_name: str
    year: int
    citation: str
    related_amendments: List[int]
    summary: str
    significance: str
    holding: str
    external_link: str
    tags: List[str]

class FAQ(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str
    answer: str
    related_amendments: List[int]
    category: str
    tags: List[str]

class KnowYourRights(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    scenario: str
    title: str
    description: str
    your_rights: List[str]
    what_to_do: List[str]
    what_not_to_do: List[str]
    related_amendments: List[int]
    related_cases: List[str]

class SearchResult(BaseModel):
    type: str
    id: str
    title: str
    snippet: str
    relevance_score: float

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Constitutional Rights API"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy"}

# Amendment Routes
@api_router.get("/amendments", response_model=List[Amendment])
async def get_all_amendments():
    amendments = await db.amendments.find({}, {"_id": 0}).sort("number", 1).to_list(100)
    return amendments

@api_router.get("/amendments/featured", response_model=List[Amendment])
async def get_featured_amendments():
    amendments = await db.amendments.find({"is_featured": True}, {"_id": 0}).to_list(100)
    return amendments

@api_router.get("/amendments/{number}", response_model=Amendment)
async def get_amendment(number: int):
    amendment = await db.amendments.find_one({"number": number}, {"_id": 0})
    if not amendment:
        raise HTTPException(status_code=404, detail="Amendment not found")
    return amendment

# Case Law Routes
@api_router.get("/cases", response_model=List[CaseLaw])
async def get_all_cases(amendment: Optional[int] = None):
    query = {}
    if amendment:
        query["related_amendments"] = amendment
    cases = await db.cases.find(query, {"_id": 0}).sort("year", -1).to_list(100)
    return cases

@api_router.get("/cases/{case_id}", response_model=CaseLaw)
async def get_case(case_id: str):
    case = await db.cases.find_one({"id": case_id}, {"_id": 0})
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return case

# FAQ Routes
@api_router.get("/faqs", response_model=List[FAQ])
async def get_all_faqs(category: Optional[str] = None, amendment: Optional[int] = None):
    query = {}
    if category:
        query["category"] = category
    if amendment:
        query["related_amendments"] = amendment
    faqs = await db.faqs.find(query, {"_id": 0}).to_list(100)
    return faqs

@api_router.get("/faqs/categories")
async def get_faq_categories():
    categories = await db.faqs.distinct("category")
    return categories

# Know Your Rights Routes
@api_router.get("/know-your-rights", response_model=List[KnowYourRights])
async def get_know_your_rights(scenario: Optional[str] = None):
    query = {}
    if scenario:
        query["scenario"] = scenario
    guides = await db.know_your_rights.find(query, {"_id": 0}).to_list(100)
    return guides

@api_router.get("/know-your-rights/scenarios")
async def get_scenarios():
    scenarios = await db.know_your_rights.distinct("scenario")
    return scenarios

# Search Route
@api_router.get("/search")
async def search(q: str = Query(..., min_length=2)):
    results = []
    search_query = q.lower()
    
    # Search amendments
    amendments = await db.amendments.find({}, {"_id": 0}).to_list(100)
    for a in amendments:
        score = 0
        text = f"{a['title']} {a['short_description']} {a['full_text']} {a['detailed_explanation']}".lower()
        if search_query in text:
            score = text.count(search_query) * 10
            if search_query in a['title'].lower():
                score += 50
            results.append({
                "type": "amendment",
                "id": str(a['number']),
                "title": f"Amendment {a['number']}: {a['title']}",
                "snippet": a['short_description'][:200],
                "relevance_score": score
            })
    
    # Search cases
    cases = await db.cases.find({}, {"_id": 0}).to_list(100)
    for c in cases:
        score = 0
        text = f"{c['case_name']} {c['summary']} {c['significance']} {c['holding']}".lower()
        if search_query in text:
            score = text.count(search_query) * 10
            if search_query in c['case_name'].lower():
                score += 50
            results.append({
                "type": "case",
                "id": c['id'],
                "title": c['case_name'],
                "snippet": c['summary'][:200],
                "relevance_score": score
            })
    
    # Search FAQs
    faqs = await db.faqs.find({}, {"_id": 0}).to_list(100)
    for f in faqs:
        score = 0
        text = f"{f['question']} {f['answer']}".lower()
        if search_query in text:
            score = text.count(search_query) * 10
            if search_query in f['question'].lower():
                score += 50
            results.append({
                "type": "faq",
                "id": f['id'],
                "title": f['question'],
                "snippet": f['answer'][:200],
                "relevance_score": score
            })
    
    # Search Know Your Rights
    guides = await db.know_your_rights.find({}, {"_id": 0}).to_list(100)
    for g in guides:
        score = 0
        text = f"{g['title']} {g['description']} {' '.join(g['your_rights'])}".lower()
        if search_query in text:
            score = text.count(search_query) * 10
            if search_query in g['title'].lower():
                score += 50
            results.append({
                "type": "guide",
                "id": g['id'],
                "title": g['title'],
                "snippet": g['description'][:200],
                "relevance_score": score
            })
    
    # Sort by relevance
    results.sort(key=lambda x: x['relevance_score'], reverse=True)
    return results[:20]

# Seed Data Endpoint (for initial setup)
@api_router.post("/seed")
async def seed_database():
    # Check if already seeded
    count = await db.amendments.count_documents({})
    if count > 0:
        return {"message": "Database already seeded", "amendments": count}
    
    # Seed Amendments
    amendments_data = get_amendments_data()
    if amendments_data:
        await db.amendments.insert_many(amendments_data)
    
    # Seed Case Laws
    cases_data = get_cases_data()
    if cases_data:
        await db.cases.insert_many(cases_data)
    
    # Seed FAQs
    faqs_data = get_faqs_data()
    if faqs_data:
        await db.faqs.insert_many(faqs_data)
    
    # Seed Know Your Rights
    guides_data = get_know_your_rights_data()
    if guides_data:
        await db.know_your_rights.insert_many(guides_data)
    
    return {"message": "Database seeded successfully"}

def get_amendments_data():
    return [
        {
            "id": str(uuid.uuid4()),
            "number": 1,
            "title": "Freedom of Religion, Speech, Press, Assembly, and Petition",
            "short_description": "Protects freedom of religion, speech, press, assembly, and the right to petition the government.",
            "full_text": "Congress shall make no law respecting an establishment of religion, or prohibiting the free exercise thereof; or abridging the freedom of speech, or of the press; or the right of the people peaceably to assemble, and to petition the Government for a redress of grievances.",
            "detailed_explanation": """The First Amendment is one of the most important amendments in the Bill of Rights. It protects five fundamental freedoms:\n\n**Freedom of Religion (Establishment & Free Exercise Clauses)**\nThe government cannot establish an official religion or favor one religion over another. Citizens are free to practice any religion or no religion at all.\n\n**Freedom of Speech**\nCitizens have the right to express opinions without government censorship or punishment. This includes symbolic speech (like wearing armbands) and extends to most forms of expression. However, some speech is not protected: true threats, incitement to imminent lawless action, obscenity, child pornography, and defamation.\n\n**Freedom of the Press**\nThe media and journalists have the right to publish news and opinions without government interference. This serves as a check on government power.\n\n**Right to Assemble**\nCitizens can gather peacefully in public places for protests, rallies, and demonstrations. The government can impose reasonable time, place, and manner restrictions but cannot prohibit assembly based on the message.\n\n**Right to Petition**\nCitizens can make complaints to or seek assistance from the government without fear of retaliation.\n\n**Filming Police and Public Officials**\nThe First Amendment protects the right to record police officers and other public officials performing their duties in public spaces. Courts have consistently held that this right is essential for government accountability. You may record:\n- Police officers during traffic stops\n- Public officials in government buildings open to the public\n- Any activity occurring in a public space\n\nHowever, you may not:\n- Interfere with police operations\n- Enter restricted areas to record\n- Record in areas with legitimate privacy expectations""",
            "ratification_date": "December 15, 1791",
            "key_points": [
                "Protects religious freedom - government cannot establish religion or prohibit its practice",
                "Guarantees freedom of speech including symbolic speech and most online expression",
                "Protects freedom of the press from government censorship",
                "Protects the right to peacefully assemble and protest",
                "Allows citizens to petition the government",
                "Includes the right to film police in public",
                "Does NOT protect: true threats, incitement, obscenity, defamation"
            ],
            "practical_applications": [
                "You can film police officers performing their duties in public",
                "You can peacefully protest on public sidewalks and parks",
                "You can criticize government officials without fear of arrest",
                "You can practice any religion or choose not to practice any",
                "You can share your political views on social media",
                "You can attend public government meetings and record them"
            ],
            "is_featured": True
        },
        {
            "id": str(uuid.uuid4()),
            "number": 2,
            "title": "Right to Bear Arms",
            "short_description": "Protects the right of the people to keep and bear arms.",
            "full_text": "A well regulated Militia, being necessary to the security of a free State, the right of the people to keep and bear Arms, shall not be infringed.",
            "detailed_explanation": "The Second Amendment protects an individual's right to possess firearms independent of service in a state militia and to use that arm for traditionally lawful purposes, such as self-defense within the home. The Supreme Court in District of Columbia v. Heller (2008) confirmed this individual right, while also noting that the right is not unlimited and certain regulations are permissible.",
            "ratification_date": "December 15, 1791",
            "key_points": [
                "Protects individual right to own firearms",
                "Right confirmed by Supreme Court in DC v. Heller (2008)",
                "Right is not unlimited - reasonable regulations allowed",
                "Extended to states via McDonald v. Chicago (2010)"
            ],
            "practical_applications": [
                "You can own firearms for self-defense",
                "States can require background checks and permits",
                "Certain weapons may be regulated or banned",
                "Felons and certain others can be prohibited from ownership"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 3,
            "title": "Quartering of Soldiers",
            "short_description": "Prohibits the government from forcing citizens to house soldiers.",
            "full_text": "No Soldier shall, in time of peace be quartered in any house, without the consent of the Owner, nor in time of war, but in a manner to be prescribed by law.",
            "detailed_explanation": "The Third Amendment was a direct response to the British practice of quartering soldiers in colonists' homes. While rarely litigated today, it represents an important principle of privacy and property rights against government intrusion.",
            "ratification_date": "December 15, 1791",
            "key_points": [
                "Government cannot force you to house soldiers in peacetime",
                "Even in wartime, quartering must follow legal procedures",
                "Reflects broader privacy and property rights"
            ],
            "practical_applications": [
                "Your home is protected from military occupation",
                "Supports broader interpretation of privacy rights"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 4,
            "title": "Protection Against Unreasonable Searches and Seizures",
            "short_description": "Protects against unreasonable searches and seizures and requires warrants based on probable cause.",
            "full_text": "The right of the people to be secure in their persons, houses, papers, and effects, against unreasonable searches and seizures, shall not be violated, and no Warrants shall issue, but upon probable cause, supported by Oath or affirmation, and particularly describing the place to be searched, and the persons or things to be seized.",
            "detailed_explanation": """The Fourth Amendment is a cornerstone of American civil liberties, protecting citizens from government overreach in searches and seizures.\n\n**What is Protected**\n- Your person (body, clothing)\n- Your house (and surrounding area - curtilage)\n- Your papers (documents, files, digital data)\n- Your effects (personal property, vehicles)\n\n**Warrant Requirement**\nGenerally, police need a warrant to conduct a search. A valid warrant requires:\n- Probable cause (reasonable belief crime occurred)\n- Sworn oath or affirmation\n- Specific description of place to search\n- Specific description of items to seize\n\n**Exceptions to Warrant Requirement**\n1. **Consent**: You voluntarily agree to search\n2. **Plain View**: Evidence visible without searching\n3. **Search Incident to Arrest**: Immediate area around arrested person\n4. **Exigent Circumstances**: Emergency situations\n5. **Automobile Exception**: Vehicles due to mobility\n6. **Stop and Frisk (Terry Stop)**: Brief detention with reasonable suspicion\n\n**Traffic Stops and Your Rights**\n- Police need reasonable suspicion to stop your vehicle\n- You must provide license, registration, and insurance\n- You do NOT have to consent to a vehicle search\n- You have the right to remain silent beyond providing documents\n- Police can order you out of the vehicle\n- Police CANNOT search your vehicle without consent, warrant, or exception\n\n**The Exclusionary Rule**\nEvidence obtained through illegal searches generally cannot be used in court (Mapp v. Ohio, 1961). This rule deters police misconduct.\n\n**Digital Privacy**\nThe Fourth Amendment extends to digital data:\n- Police generally need a warrant to search your cell phone (Riley v. California, 2014)\n- Email and cloud storage have varying protections\n- GPS tracking requires a warrant (United States v. Jones, 2012)""",
            "ratification_date": "December 15, 1791",
            "key_points": [
                "Protects against unreasonable searches and seizures",
                "Generally requires a warrant based on probable cause",
                "Warrants must specifically describe what/where to search",
                "Several exceptions exist: consent, plain view, exigent circumstances",
                "You can refuse consent to search your vehicle",
                "Cell phones require a warrant to search",
                "Exclusionary rule prevents illegally obtained evidence from being used"
            ],
            "practical_applications": [
                "You can refuse to consent to a search of your vehicle",
                "Police cannot search your cell phone without a warrant",
                "You can ask 'Am I free to go?' during police encounters",
                "You can refuse to answer questions beyond identification",
                "Evidence from illegal searches can be suppressed in court",
                "You can record the interaction (First Amendment)",
                "You should clearly state 'I do not consent to a search'"
            ],
            "is_featured": True
        },
        {
            "id": str(uuid.uuid4()),
            "number": 5,
            "title": "Rights of Persons (Due Process, Double Jeopardy, Self-Incrimination)",
            "short_description": "Protects against double jeopardy, self-incrimination, and guarantees due process.",
            "full_text": "No person shall be held to answer for a capital, or otherwise infamous crime, unless on a presentment or indictment of a Grand Jury, except in cases arising in the land or naval forces, or in the Militia, when in actual service in time of War or public danger; nor shall any person be subject for the same offence to be twice put in jeopardy of life or limb; nor shall be compelled in any criminal case to be a witness against himself, nor be deprived of life, liberty, or property, without due process of law; nor shall private property be taken for public use, without just compensation.",
            "detailed_explanation": "The Fifth Amendment contains several crucial protections: Grand Jury requirement for serious crimes, protection against double jeopardy (being tried twice for same offense), the right against self-incrimination (Miranda rights), due process of law, and just compensation for eminent domain.",
            "ratification_date": "December 15, 1791",
            "key_points": [
                "Right to grand jury for serious federal crimes",
                "Protection against double jeopardy",
                "Right to remain silent (self-incrimination)",
                "Guarantee of due process",
                "Just compensation for government taking property"
            ],
            "practical_applications": [
                "You can 'plead the Fifth' and refuse to answer questions",
                "You cannot be tried again after acquittal",
                "Miranda warnings must be given before custodial interrogation",
                "Government must pay fair value if taking your property"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 6,
            "title": "Rights of Accused in Criminal Prosecutions",
            "short_description": "Guarantees the right to a speedy trial, impartial jury, and legal counsel.",
            "full_text": "In all criminal prosecutions, the accused shall enjoy the right to a speedy and public trial, by an impartial jury of the State and district wherein the crime shall have been committed, which district shall have been previously ascertained by law, and to be informed of the nature and cause of the accusation; to be confronted with the witnesses against him; to have compulsory process for obtaining witnesses in his favor, and to have the Assistance of Counsel for his defence.",
            "detailed_explanation": "The Sixth Amendment provides essential rights for criminal defendants including speedy and public trial, impartial jury, knowledge of charges, confrontation of witnesses, compulsory process for defense witnesses, and the right to counsel (including court-appointed attorney if cannot afford one per Gideon v. Wainwright).",
            "ratification_date": "December 15, 1791",
            "key_points": [
                "Right to speedy and public trial",
                "Right to impartial jury",
                "Right to know the charges against you",
                "Right to confront witnesses",
                "Right to compel witnesses for your defense",
                "Right to an attorney (appointed if you cannot afford one)"
            ],
            "practical_applications": [
                "You have right to a lawyer even if you cannot afford one",
                "You can cross-examine witnesses against you",
                "The government cannot delay your trial indefinitely",
                "You can call witnesses in your defense"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 7,
            "title": "Right to Jury Trial in Civil Cases",
            "short_description": "Guarantees the right to a jury trial in federal civil cases.",
            "full_text": "In Suits at common law, where the value in controversy shall exceed twenty dollars, the right of trial by jury shall be preserved, and no fact tried by a jury, shall be otherwise re-examined in any Court of the United States, than according to the rules of the common law.",
            "detailed_explanation": "The Seventh Amendment preserves the right to a jury trial in federal civil cases exceeding $20 and prevents courts from overturning jury findings of fact.",
            "ratification_date": "December 15, 1791",
            "key_points": [
                "Right to jury trial in federal civil cases over $20",
                "Jury's factual findings generally cannot be overturned",
                "Does not apply to state courts"
            ],
            "practical_applications": [
                "You can request a jury in federal civil lawsuits",
                "Jury verdicts on facts are given great deference"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 8,
            "title": "Protection Against Excessive Bail and Cruel Punishment",
            "short_description": "Prohibits excessive bail, excessive fines, and cruel and unusual punishment.",
            "full_text": "Excessive bail shall not be required, nor excessive fines imposed, nor cruel and unusual punishments inflicted.",
            "detailed_explanation": "The Eighth Amendment protects against excessive bail (must be proportional to offense and flight risk), excessive fines, and cruel and unusual punishment (torture, barbarous methods, disproportionate sentences).",
            "ratification_date": "December 15, 1791",
            "key_points": [
                "Bail must be proportional to the offense",
                "Fines must not be excessive",
                "Torture and barbarous punishments prohibited",
                "Punishments must be proportional to crime"
            ],
            "practical_applications": [
                "You can challenge excessive bail amounts",
                "You can challenge disproportionate sentences",
                "Certain execution methods have been struck down"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 9,
            "title": "Rights Retained by the People",
            "short_description": "States that listing certain rights does not mean others don't exist.",
            "full_text": "The enumeration in the Constitution, of certain rights, shall not be construed to deny or disparage others retained by the people.",
            "detailed_explanation": "The Ninth Amendment clarifies that the Bill of Rights is not exhaustive - people retain other fundamental rights not specifically listed. This has been used to support rights like privacy.",
            "ratification_date": "December 15, 1791",
            "key_points": [
                "Constitutional rights are not limited to those listed",
                "People retain fundamental rights beyond those enumerated",
                "Supports recognition of unenumerated rights like privacy"
            ],
            "practical_applications": [
                "Supports right to privacy",
                "Basis for recognizing fundamental rights not explicitly stated"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 10,
            "title": "Powers Reserved to States and People",
            "short_description": "Powers not given to federal government are reserved to states or people.",
            "full_text": "The powers not delegated to the United States by the Constitution, nor prohibited by it to the States, are reserved to the States respectively, or to the people.",
            "detailed_explanation": "The Tenth Amendment establishes federalism by reserving to the states or people all powers not specifically granted to the federal government or prohibited to the states.",
            "ratification_date": "December 15, 1791",
            "key_points": [
                "Federal government has limited, enumerated powers",
                "States retain significant sovereign powers",
                "Foundation of federalism"
            ],
            "practical_applications": [
                "States can regulate many areas federal government cannot",
                "Basis for state sovereignty arguments"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 11,
            "title": "Judicial Limits (State Sovereign Immunity)",
            "short_description": "Limits lawsuits against states in federal courts.",
            "full_text": "The Judicial power of the United States shall not be construed to extend to any suit in law or equity, commenced or prosecuted against one of the United States by Citizens of another State, or by Citizens or Subjects of any Foreign State.",
            "detailed_explanation": "The Eleventh Amendment provides states with sovereign immunity from being sued in federal court by citizens of other states or foreign nations without consent.",
            "ratification_date": "February 7, 1795",
            "key_points": [
                "States cannot be sued in federal court without consent",
                "Protects state sovereign immunity",
                "Citizens cannot sue their own state in federal court under diversity jurisdiction"
            ],
            "practical_applications": [
                "Limits ability to sue state governments",
                "States can waive immunity",
                "Congress can abrogate immunity in some circumstances"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 12,
            "title": "Election of President and Vice President",
            "short_description": "Revises presidential election procedures.",
            "full_text": "The Electors shall meet in their respective states and vote by ballot for President and Vice-President...",
            "detailed_explanation": "The Twelfth Amendment changed the Electoral College process so that electors cast separate votes for President and Vice President, preventing the situation in 1800 where the presidential and vice-presidential candidates tied.",
            "ratification_date": "June 15, 1804",
            "key_points": [
                "Separate ballots for President and Vice President",
                "Revised Electoral College procedures",
                "House chooses President if no majority"
            ],
            "practical_applications": [
                "Prevents President and VP from being political rivals",
                "Establishes modern electoral process"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 13,
            "title": "Abolition of Slavery",
            "short_description": "Abolishes slavery and involuntary servitude.",
            "full_text": "Neither slavery nor involuntary servitude, except as a punishment for crime whereof the party shall have been duly convicted, shall exist within the United States, or any place subject to their jurisdiction. Congress shall have power to enforce this article by appropriate legislation.",
            "detailed_explanation": "The Thirteenth Amendment abolished slavery and involuntary servitude (except as criminal punishment) throughout the United States. It was the first of three Reconstruction Amendments.",
            "ratification_date": "December 6, 1865",
            "key_points": [
                "Abolished slavery in the United States",
                "Prohibits involuntary servitude",
                "Exception for punishment for crime",
                "Congress can enforce through legislation"
            ],
            "practical_applications": [
                "Slavery is unconstitutional",
                "Protects against forced labor",
                "Basis for anti-trafficking laws"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 14,
            "title": "Citizenship Rights, Equal Protection, Due Process",
            "short_description": "Defines citizenship, guarantees equal protection and due process.",
            "full_text": "All persons born or naturalized in the United States, and subject to the jurisdiction thereof, are citizens of the United States and of the State wherein they reside. No State shall make or enforce any law which shall abridge the privileges or immunities of citizens of the United States; nor shall any State deprive any person of life, liberty, or property, without due process of law; nor deny to any person within its jurisdiction the equal protection of the laws.",
            "detailed_explanation": "The Fourteenth Amendment is one of the most important and litigated amendments. It defines citizenship, incorporates most Bill of Rights protections against states, guarantees due process, and requires equal protection under law.",
            "ratification_date": "July 9, 1868",
            "key_points": [
                "Defines citizenship (birthright citizenship)",
                "Incorporates Bill of Rights against states",
                "Due Process Clause applies to states",
                "Equal Protection Clause prohibits discrimination",
                "Basis for civil rights protections"
            ],
            "practical_applications": [
                "States must respect most constitutional rights",
                "Government cannot discriminate based on race, etc.",
                "Forms basis for challenging unfair laws"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 15,
            "title": "Voting Rights (Race)",
            "short_description": "Prohibits denying voting rights based on race.",
            "full_text": "The right of citizens of the United States to vote shall not be denied or abridged by the United States or by any State on account of race, color, or previous condition of servitude.",
            "detailed_explanation": "The Fifteenth Amendment prohibits federal and state governments from denying citizens the right to vote based on race, color, or previous condition of servitude.",
            "ratification_date": "February 3, 1870",
            "key_points": [
                "Cannot deny vote based on race",
                "Applies to federal and state governments",
                "Congress can enforce through legislation"
            ],
            "practical_applications": [
                "Racial discrimination in voting is unconstitutional",
                "Basis for Voting Rights Act of 1965"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 16,
            "title": "Income Tax",
            "short_description": "Authorizes federal income tax.",
            "full_text": "The Congress shall have power to lay and collect taxes on incomes, from whatever source derived, without apportionment among the several States, and without regard to any census or enumeration.",
            "detailed_explanation": "The Sixteenth Amendment allows Congress to levy an income tax without apportioning it among the states based on population.",
            "ratification_date": "February 3, 1913",
            "key_points": [
                "Authorizes federal income tax",
                "No requirement for apportionment by population",
                "Overruled Pollock v. Farmers' Loan & Trust Co."
            ],
            "practical_applications": [
                "Federal income tax is constitutional",
                "IRS has authority to collect income taxes"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 17,
            "title": "Direct Election of Senators",
            "short_description": "Establishes direct election of U.S. Senators.",
            "full_text": "The Senate of the United States shall be composed of two Senators from each State, elected by the people thereof, for six years; and each Senator shall have one vote.",
            "detailed_explanation": "The Seventeenth Amendment changed the selection of U.S. Senators from state legislatures to direct popular election.",
            "ratification_date": "April 8, 1913",
            "key_points": [
                "Senators elected directly by voters",
                "Replaced selection by state legislatures",
                "Each state has two senators"
            ],
            "practical_applications": [
                "You can vote directly for your senators",
                "Increased democratic participation"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 18,
            "title": "Prohibition of Alcohol",
            "short_description": "Prohibited manufacture and sale of alcohol (repealed).",
            "full_text": "After one year from the ratification of this article the manufacture, sale, or transportation of intoxicating liquors within, the importation thereof into, or the exportation thereof from the United States and all territory subject to the jurisdiction thereof for beverage purposes is hereby prohibited.",
            "detailed_explanation": "The Eighteenth Amendment established Prohibition, banning the manufacture, sale, and transportation of alcohol. It was later repealed by the 21st Amendment.",
            "ratification_date": "January 16, 1919",
            "key_points": [
                "Banned alcohol manufacture and sale",
                "Known as Prohibition",
                "Repealed by 21st Amendment in 1933"
            ],
            "practical_applications": [
                "Historical - no longer in effect",
                "Only amendment to be repealed"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 19,
            "title": "Women's Suffrage",
            "short_description": "Guarantees women the right to vote.",
            "full_text": "The right of citizens of the United States to vote shall not be denied or abridged by the United States or by any State on account of sex.",
            "detailed_explanation": "The Nineteenth Amendment prohibits denying the right to vote based on sex, guaranteeing women's suffrage throughout the United States.",
            "ratification_date": "August 18, 1920",
            "key_points": [
                "Women cannot be denied the right to vote",
                "Applies to all elections",
                "Result of suffrage movement"
            ],
            "practical_applications": [
                "All adult citizens can vote regardless of sex",
                "Foundation for gender equality in voting"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 20,
            "title": "Presidential and Congressional Terms",
            "short_description": "Changes dates for presidential and congressional terms.",
            "full_text": "The terms of the President and Vice President shall end at noon on the 20th day of January, and the terms of Senators and Representatives at noon on the 3d day of January...",
            "detailed_explanation": "The Twentieth Amendment changed the start dates for presidential and congressional terms, reducing the 'lame duck' period.",
            "ratification_date": "January 23, 1933",
            "key_points": [
                "Presidential term begins January 20",
                "Congressional terms begin January 3",
                "Reduced lame duck period"
            ],
            "practical_applications": [
                "Inauguration Day is January 20",
                "New Congress begins January 3"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 21,
            "title": "Repeal of Prohibition",
            "short_description": "Repealed the 18th Amendment (Prohibition).",
            "full_text": "The eighteenth article of amendment to the Constitution of the United States is hereby repealed.",
            "detailed_explanation": "The Twenty-first Amendment repealed Prohibition (18th Amendment), allowing states to regulate alcohol. It is the only amendment to repeal a previous amendment.",
            "ratification_date": "December 5, 1933",
            "key_points": [
                "Repealed Prohibition",
                "States can regulate alcohol",
                "Only amendment to repeal another"
            ],
            "practical_applications": [
                "Alcohol is legal (subject to state regulation)",
                "States set drinking ages and regulations"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 22,
            "title": "Presidential Term Limits",
            "short_description": "Limits President to two terms.",
            "full_text": "No person shall be elected to the office of the President more than twice, and no person who has held the office of President, or acted as President, for more than two years of a term to which some other person was elected President shall be elected to the office of the President more than once.",
            "detailed_explanation": "The Twenty-second Amendment limits presidents to two elected terms (or a maximum of 10 years if they assumed office mid-term).",
            "ratification_date": "February 27, 1951",
            "key_points": [
                "President limited to two terms",
                "Maximum of 10 years possible",
                "Response to FDR's four terms"
            ],
            "practical_applications": [
                "Presidents cannot serve more than two terms",
                "Ensures regular turnover of executive power"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 23,
            "title": "District of Columbia Voting Rights",
            "short_description": "Grants DC residents electoral votes for President.",
            "full_text": "The District constituting the seat of Government of the United States shall appoint in such manner as the Congress may direct: A number of electors of President and Vice President equal to the whole number of Senators and Representatives in Congress to which the District would be entitled if it were a State...",
            "detailed_explanation": "The Twenty-third Amendment grants Washington D.C. electoral votes for presidential elections, treating it as a state for this purpose.",
            "ratification_date": "March 29, 1961",
            "key_points": [
                "DC gets electoral votes",
                "Currently has 3 electoral votes",
                "DC residents can vote for President"
            ],
            "practical_applications": [
                "DC residents participate in presidential elections",
                "DC has 3 electoral votes"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 24,
            "title": "Abolition of Poll Taxes",
            "short_description": "Prohibits poll taxes in federal elections.",
            "full_text": "The right of citizens of the United States to vote in any primary or other election for President or Vice President, for electors for President or Vice President, or for Senator or Representative in Congress, shall not be denied or abridged by the United States or any State by reason of failure to pay any poll tax or other tax.",
            "detailed_explanation": "The Twenty-fourth Amendment prohibits conditioning the right to vote in federal elections on payment of a poll tax or any other tax, removing a barrier used to disenfranchise poor voters.",
            "ratification_date": "January 23, 1964",
            "key_points": [
                "No poll tax for federal elections",
                "Cannot condition voting on paying taxes",
                "Removed barrier to voting"
            ],
            "practical_applications": [
                "You cannot be charged to vote in federal elections",
                "Voting is free for all citizens"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 25,
            "title": "Presidential Succession and Disability",
            "short_description": "Establishes procedures for presidential succession and disability.",
            "full_text": "In case of the removal of the President from office or of his death or resignation, the Vice President shall become President...",
            "detailed_explanation": "The Twenty-fifth Amendment clarifies presidential succession, establishes procedures for filling VP vacancy, and provides for temporary transfer of power when president is disabled.",
            "ratification_date": "February 10, 1967",
            "key_points": [
                "VP becomes President if office vacant",
                "President nominates new VP if vacancy",
                "Procedures for presidential disability",
                "President can temporarily transfer power"
            ],
            "practical_applications": [
                "Clear succession when President cannot serve",
                "VP confirmed by Congress if vacancy",
                "President can declare temporary inability"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 26,
            "title": "Voting Age (18)",
            "short_description": "Lowers voting age to 18.",
            "full_text": "The right of citizens of the United States, who are eighteen years of age or older, to vote shall not be denied or abridged by the United States or by any State on account of age.",
            "detailed_explanation": "The Twenty-sixth Amendment lowered the voting age from 21 to 18, partly in response to arguments that those old enough to be drafted should be able to vote.",
            "ratification_date": "July 1, 1971",
            "key_points": [
                "Voting age is 18",
                "Applied to all elections",
                "Response to Vietnam War draft"
            ],
            "practical_applications": [
                "Citizens 18 and older can vote",
                "States cannot set higher voting age"
            ],
            "is_featured": False
        },
        {
            "id": str(uuid.uuid4()),
            "number": 27,
            "title": "Congressional Compensation",
            "short_description": "Delays congressional pay raises until next election.",
            "full_text": "No law, varying the compensation for the services of the Senators and Representatives, shall take effect, until an election of Representatives shall have intervened.",
            "detailed_explanation": "The Twenty-seventh Amendment delays congressional pay raises until after the next election, preventing sitting members from immediately benefiting from their own pay raises.",
            "ratification_date": "May 7, 1992",
            "key_points": [
                "Congressional pay raises delayed",
                "Takes effect after next election",
                "Originally proposed in 1789"
            ],
            "practical_applications": [
                "Members cannot immediately raise their own pay",
                "Voters can respond to pay raises at polls"
            ],
            "is_featured": False
        }
    ]

def get_cases_data():
    return [
        {
            "id": str(uuid.uuid4()),
            "case_name": "Glik v. Cunniffe (2011)",
            "year": 2011,
            "citation": "655 F.3d 78 (1st Cir. 2011)",
            "related_amendments": [1],
            "summary": "Established that the First Amendment protects the right to openly record police officers performing their duties in public.",
            "significance": "Landmark case affirming citizens' right to film police. The court held that this right is clearly established and police officers who arrest citizens for recording them can be held liable.",
            "holding": "The First Amendment right to record police performing their duties in public is clearly established. Citizens have the right to openly film police activity in public spaces.",
            "external_link": "https://caselaw.findlaw.com/court/us-1st-circuit/1577570.html",
            "tags": ["filming police", "first amendment", "public recording", "civil rights"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Turner v. Driver (2017)",
            "year": 2017,
            "citation": "848 F.3d 678 (5th Cir. 2017)",
            "related_amendments": [1],
            "summary": "Fifth Circuit confirmed First Amendment right to record police and extended protection even when recording from a distance.",
            "significance": "Extended recording rights to bystanders and confirmed that police cannot retaliate against those who film them, even if the recording is done from a distance.",
            "holding": "The First Amendment protects the right to record police activity, and this right was clearly established by 2017.",
            "external_link": "https://casetext.com/case/turner-v-driver",
            "tags": ["filming police", "first amendment", "bystander rights"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "ACLU v. Alvarez (2012)",
            "year": 2012,
            "citation": "679 F.3d 583 (7th Cir. 2012)",
            "related_amendments": [1],
            "summary": "Struck down Illinois eavesdropping law that criminalized recording police without consent.",
            "significance": "Major victory for recording rights. Court held that audio recording of police is protected by First Amendment and laws criminalizing such recording are unconstitutional.",
            "holding": "Audio recording of police performing public duties is protected speech under the First Amendment.",
            "external_link": "https://casetext.com/case/american-civil-liberties-union-of-illinois-v-alvarez",
            "tags": ["audio recording", "filming police", "first amendment"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Terry v. Ohio (1968)",
            "year": 1968,
            "citation": "392 U.S. 1 (1968)",
            "related_amendments": [4],
            "summary": "Established the 'stop and frisk' doctrine allowing brief detention based on reasonable suspicion.",
            "significance": "Created the Terry stop standard: police may briefly detain a person if they have reasonable articulable suspicion of criminal activity, and may frisk for weapons if they reasonably believe the person is armed and dangerous.",
            "holding": "A police officer may stop and briefly detain a person for investigation if the officer has reasonable suspicion that criminal activity is afoot. The officer may frisk for weapons if there is reasonable belief the person is armed and dangerous.",
            "external_link": "https://supreme.justia.com/cases/federal/us/392/1/",
            "tags": ["stop and frisk", "reasonable suspicion", "fourth amendment", "police stops"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Mapp v. Ohio (1961)",
            "year": 1961,
            "citation": "367 U.S. 643 (1961)",
            "related_amendments": [4, 14],
            "summary": "Applied the exclusionary rule to states, meaning illegally obtained evidence cannot be used in state courts.",
            "significance": "Watershed moment for Fourth Amendment rights. Extended the exclusionary rule to state prosecutions through the 14th Amendment, dramatically affecting police practices nationwide.",
            "holding": "Evidence obtained through an unconstitutional search and seizure is inadmissible in state court.",
            "external_link": "https://supreme.justia.com/cases/federal/us/367/643/",
            "tags": ["exclusionary rule", "fourth amendment", "illegal search", "evidence"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Miranda v. Arizona (1966)",
            "year": 1966,
            "citation": "384 U.S. 436 (1966)",
            "related_amendments": [5, 6],
            "summary": "Established Miranda warnings requirement before custodial interrogation.",
            "significance": "Created the famous Miranda warnings: right to remain silent, anything you say can be used against you, right to attorney, attorney will be appointed if you cannot afford one.",
            "holding": "Police must inform suspects of their rights before custodial interrogation. Statements obtained without proper warnings are inadmissible.",
            "external_link": "https://supreme.justia.com/cases/federal/us/384/436/",
            "tags": ["miranda rights", "right to silence", "fifth amendment", "interrogation"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Riley v. California (2014)",
            "year": 2014,
            "citation": "573 U.S. 373 (2014)",
            "related_amendments": [4],
            "summary": "Police generally need a warrant to search a cell phone seized during arrest.",
            "significance": "Landmark digital privacy case. Recognized that cell phones contain vast amounts of private information and are categorically different from other items that might be searched incident to arrest.",
            "holding": "Police must generally obtain a warrant before searching a cell phone seized incident to arrest.",
            "external_link": "https://supreme.justia.com/cases/federal/us/573/373/",
            "tags": ["cell phone search", "digital privacy", "fourth amendment", "warrant"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Katz v. United States (1967)",
            "year": 1967,
            "citation": "389 U.S. 347 (1967)",
            "related_amendments": [4],
            "summary": "Established the 'reasonable expectation of privacy' test for Fourth Amendment protections.",
            "significance": "Revolutionized Fourth Amendment analysis by focusing on privacy expectations rather than physical trespass. Established that the Fourth Amendment protects people, not places.",
            "holding": "The Fourth Amendment protects people's reasonable expectations of privacy, even in public places like phone booths.",
            "external_link": "https://supreme.justia.com/cases/federal/us/389/347/",
            "tags": ["privacy", "fourth amendment", "wiretapping", "surveillance"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "United States v. Jones (2012)",
            "year": 2012,
            "citation": "565 U.S. 400 (2012)",
            "related_amendments": [4],
            "summary": "GPS tracking device on vehicle constitutes a search requiring a warrant.",
            "significance": "Important case for digital age privacy. Held that attaching a GPS device to a vehicle and using it to monitor movements constitutes a Fourth Amendment search.",
            "holding": "The government's installation of a GPS device on a vehicle and its use to monitor movements is a search under the Fourth Amendment.",
            "external_link": "https://supreme.justia.com/cases/federal/us/565/400/",
            "tags": ["gps tracking", "vehicle surveillance", "fourth amendment", "warrant"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Schneckloth v. Bustamonte (1973)",
            "year": 1973,
            "citation": "412 U.S. 218 (1973)",
            "related_amendments": [4],
            "summary": "Voluntary consent to search does not require knowledge of right to refuse.",
            "significance": "Important consent search case. Established that consent can be voluntary even if the person doesn't know they can refuse, though knowledge is one factor in voluntariness.",
            "holding": "Consent to search is valid if voluntarily given, and the government need not prove the person knew they could refuse.",
            "external_link": "https://supreme.justia.com/cases/federal/us/412/218/",
            "tags": ["consent search", "fourth amendment", "voluntary consent"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Rodriguez v. United States (2015)",
            "year": 2015,
            "citation": "575 U.S. 348 (2015)",
            "related_amendments": [4],
            "summary": "Police cannot extend a completed traffic stop to conduct a dog sniff without reasonable suspicion.",
            "significance": "Limited police authority during traffic stops. Held that authority for the stop ends when tasks tied to the traffic infraction are completed.",
            "holding": "Absent reasonable suspicion, police extension of a traffic stop to conduct a dog sniff violates the Fourth Amendment.",
            "external_link": "https://supreme.justia.com/cases/federal/us/575/348/",
            "tags": ["traffic stop", "dog sniff", "fourth amendment", "reasonable suspicion"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Florida v. Bostick (1991)",
            "year": 1991,
            "citation": "501 U.S. 429 (1991)",
            "related_amendments": [4],
            "summary": "Established test for whether police-citizen encounters are consensual.",
            "significance": "Created framework for analyzing whether a person is 'seized' during a police encounter. Key question: would a reasonable person feel free to decline requests or terminate the encounter?",
            "holding": "A seizure does not occur when police approach someone and ask questions if a reasonable person would feel free to decline to answer or walk away.",
            "external_link": "https://supreme.justia.com/cases/federal/us/501/429/",
            "tags": ["police encounter", "consensual encounter", "fourth amendment", "free to leave"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Carpenter v. United States (2018)",
            "year": 2018,
            "citation": "585 U.S. ___ (2018)",
            "related_amendments": [4],
            "summary": "Government generally needs a warrant to access cell-site location information (CSLI).",
            "significance": "Major digital privacy ruling. Extended Fourth Amendment protections to cell phone location data held by third parties.",
            "holding": "The government must generally obtain a warrant supported by probable cause before acquiring cell-site location information.",
            "external_link": "https://supreme.justia.com/cases/federal/us/585/16-402/",
            "tags": ["cell phone location", "digital privacy", "fourth amendment", "warrant"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Brandenburg v. Ohio (1969)",
            "year": 1969,
            "citation": "395 U.S. 444 (1969)",
            "related_amendments": [1],
            "summary": "Speech can only be prohibited if it incites imminent lawless action.",
            "significance": "Key free speech case establishing high bar for prohibiting speech. Government cannot punish inflammatory speech unless it is directed to inciting imminent lawless action and likely to produce such action.",
            "holding": "Government cannot punish inflammatory speech unless it is directed to inciting or producing imminent lawless action and is likely to incite or produce such action.",
            "external_link": "https://supreme.justia.com/cases/federal/us/395/444/",
            "tags": ["free speech", "first amendment", "incitement", "protected speech"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Texas v. Johnson (1989)",
            "year": 1989,
            "citation": "491 U.S. 397 (1989)",
            "related_amendments": [1],
            "summary": "Flag burning is protected symbolic speech under the First Amendment.",
            "significance": "Confirmed that symbolic speech is protected. Government cannot prohibit expression of ideas simply because society finds the idea offensive.",
            "holding": "Flag desecration as a form of symbolic speech is protected by the First Amendment.",
            "external_link": "https://supreme.justia.com/cases/federal/us/491/397/",
            "tags": ["symbolic speech", "first amendment", "flag burning", "protest"]
        },
        {
            "id": str(uuid.uuid4()),
            "case_name": "Gideon v. Wainwright (1963)",
            "year": 1963,
            "citation": "372 U.S. 335 (1963)",
            "related_amendments": [6, 14],
            "summary": "States must provide attorneys to criminal defendants who cannot afford them.",
            "significance": "Landmark case guaranteeing right to counsel. Applied Sixth Amendment right to counsel to states through Fourteenth Amendment.",
            "holding": "The Sixth Amendment right to counsel is a fundamental right essential to a fair trial and is made obligatory on the states by the Fourteenth Amendment.",
            "external_link": "https://supreme.justia.com/cases/federal/us/372/335/",
            "tags": ["right to counsel", "sixth amendment", "public defender", "fair trial"]
        }
    ]

def get_faqs_data():
    return [
        {
            "id": str(uuid.uuid4()),
            "question": "Can I legally film police officers in public?",
            "answer": "Yes. The First Amendment protects your right to record police officers performing their duties in public spaces. This has been confirmed by multiple federal courts including Glik v. Cunniffe (2011) and Turner v. Driver (2017). You can record openly as long as you don't interfere with police operations. However, you should: (1) Keep a safe distance, (2) Don't obstruct officers, (3) Announce you are recording if asked, (4) Never touch officers or their equipment.",
            "related_amendments": [1],
            "category": "Filming Rights",
            "tags": ["filming police", "recording", "public spaces", "first amendment"]
        },
        {
            "id": str(uuid.uuid4()),
            "question": "Can police search my car without a warrant?",
            "answer": "Generally, police need your consent, a warrant, or an exception to the warrant requirement to search your vehicle. Exceptions include: (1) Probable cause to believe the vehicle contains evidence of a crime (automobile exception), (2) Search incident to arrest of vehicle occupant, (3) Plain view - contraband visible from outside, (4) Inventory search after lawful impoundment. You have the right to clearly state 'I do not consent to a search.' This preserves your rights even if police search anyway.",
            "related_amendments": [4],
            "category": "Vehicle Searches",
            "tags": ["vehicle search", "car search", "consent", "probable cause"]
        },
        {
            "id": str(uuid.uuid4()),
            "question": "Do I have to show ID to police?",
            "answer": "It depends on the situation and your state's laws. During a traffic stop, drivers must provide license, registration, and proof of insurance. During a pedestrian stop, 'stop and identify' laws in about 24 states require you to identify yourself if police have reasonable suspicion of criminal activity. Passengers in a vehicle generally don't have to identify themselves unless they're suspected of a crime. In all cases, you have the Fifth Amendment right to remain silent beyond providing identification when legally required.",
            "related_amendments": [4, 5],
            "category": "Police Encounters",
            "tags": ["identification", "stop and identify", "traffic stop", "ID requirement"]
        },
        {
            "id": str(uuid.uuid4()),
            "question": "Can police search my phone without a warrant?",
            "answer": "No, in most circumstances. The Supreme Court ruled in Riley v. California (2014) that police generally need a warrant to search a cell phone, even during an arrest. The Court recognized that cell phones contain vast amounts of private information deserving strong protection. Exceptions are rare and include emergencies where there's an imminent threat to life. You should: (1) Lock your phone with a password, (2) Clearly state you do not consent to a search, (3) Never unlock your phone for police without a warrant.",
            "related_amendments": [4],
            "category": "Digital Privacy",
            "tags": ["cell phone", "digital privacy", "phone search", "warrant"]
        },
        {
            "id": str(uuid.uuid4()),
            "question": "What are my Miranda rights?",
            "answer": "Miranda rights (from Miranda v. Arizona, 1966) must be read before custodial interrogation. They include: (1) Right to remain silent, (2) Anything you say can be used against you in court, (3) Right to an attorney, (4) If you cannot afford an attorney, one will be appointed. These rights apply during custodial interrogation - when you're in custody and being questioned. You can invoke these rights at any time by clearly stating you wish to remain silent or want an attorney.",
            "related_amendments": [5, 6],
            "category": "Rights During Arrest",
            "tags": ["miranda", "right to silence", "attorney", "interrogation"]
        },
        {
            "id": str(uuid.uuid4()),
            "question": "Can I refuse a search of my home?",
            "answer": "Yes, you can and should refuse consent to search your home. The Fourth Amendment provides strong protection for homes. Police generally need a warrant to enter and search, with limited exceptions: (1) Consent - which you can refuse, (2) Exigent circumstances (emergency), (3) Hot pursuit of a fleeing suspect, (4) Plain view from outside. If police come to your door: don't open it fully, ask if they have a warrant, state clearly you do not consent to a search. If they have a valid warrant, you must allow entry.",
            "related_amendments": [4],
            "category": "Home Privacy",
            "tags": ["home search", "warrant", "consent", "fourth amendment"]
        },
        {
            "id": str(uuid.uuid4()),
            "question": "What should I do during a traffic stop?",
            "answer": "During a traffic stop: (1) Pull over safely and turn off engine, (2) Keep hands visible on steering wheel, (3) Wait for officer to approach, (4) Provide license, registration, insurance when asked, (5) You may decline to answer other questions, (6) Clearly state if you don't consent to a search, (7) You may record the interaction, (8) Ask 'Am I free to go?' if the stop seems extended. Remember: Stay calm, be polite but firm about your rights, don't physically resist even if you believe your rights are violated.",
            "related_amendments": [4, 5],
            "category": "Police Encounters",
            "tags": ["traffic stop", "police encounter", "rights", "vehicle"]
        },
        {
            "id": str(uuid.uuid4()),
            "question": "Can police detain me without arresting me?",
            "answer": "Yes, under Terry v. Ohio (1968), police can briefly detain you if they have 'reasonable articulable suspicion' that you are involved in criminal activity. This is called a Terry stop. During this stop: (1) You must stop, (2) You may be required to identify yourself in some states, (3) Police may frisk you for weapons if they reasonably believe you're armed, (4) The detention must be brief. You should ask: 'Am I being detained or am I free to go?' If detained, ask 'What is your reasonable suspicion?' You have the right to remain silent.",
            "related_amendments": [4, 5],
            "category": "Police Encounters",
            "tags": ["terry stop", "detention", "reasonable suspicion", "stop and frisk"]
        },
        {
            "id": str(uuid.uuid4()),
            "question": "Can I protest on public property?",
            "answer": "Yes, the First Amendment protects peaceful protest on public property like sidewalks, parks, and plazas. These are 'traditional public forums.' Government can impose reasonable 'time, place, and manner' restrictions but cannot ban protest based on the message. Restrictions must be content-neutral, narrowly tailored, and leave open alternative channels. You may need a permit for large gatherings. You cannot block traffic, trespass on private property, or incite violence. Document any interactions with police.",
            "related_amendments": [1],
            "category": "Protest Rights",
            "tags": ["protest", "assembly", "public forum", "first amendment"]
        },
        {
            "id": str(uuid.uuid4()),
            "question": "What is the exclusionary rule?",
            "answer": "The exclusionary rule prevents evidence obtained through unconstitutional searches or seizures from being used in court against you. Established in federal courts in Weeks v. United States (1914) and extended to states in Mapp v. Ohio (1961). If police violate your Fourth Amendment rights, any evidence found may be 'suppressed' - excluded from trial. This also applies to 'fruit of the poisonous tree' - evidence derived from the illegal search. It's a key protection that deters police misconduct.",
            "related_amendments": [4],
            "category": "Legal Protections",
            "tags": ["exclusionary rule", "evidence", "suppression", "fourth amendment"]
        },
        {
            "id": str(uuid.uuid4()),
            "question": "Can I film inside government buildings?",
            "answer": "Generally yes, in areas open to the public, but with more restrictions than outdoor public spaces. Many government buildings allow filming in public areas like lobbies, meeting rooms during public sessions, and hallways. However, restrictions may apply to: courtrooms, secure areas, areas with privacy concerns (like Social Security offices), and when it interferes with government operations. Check specific building policies. If asked to stop by security, comply and document the interaction.",
            "related_amendments": [1],
            "category": "Filming Rights",
            "tags": ["filming", "government buildings", "public access", "recording"]
        },
        {
            "id": str(uuid.uuid4()),
            "question": "What happens if police violate my constitutional rights?",
            "answer": "You have several remedies: (1) Exclusionary rule - evidence may be suppressed in criminal case, (2) Civil lawsuit under 42 U.S.C. § 1983 for damages, (3) Complaint to police internal affairs, (4) Complaint to civilian oversight board if one exists, (5) Report to DOJ Civil Rights Division for pattern violations. Important: Don't resist physically even if you believe your rights are violated - assert your rights verbally, document everything, and address violations through legal channels afterward.",
            "related_amendments": [4, 5, 14],
            "category": "Legal Remedies",
            "tags": ["civil rights", "police misconduct", "lawsuit", "remedies"]
        }
    ]

def get_know_your_rights_data():
    return [
        {
            "id": str(uuid.uuid4()),
            "scenario": "traffic_stop",
            "title": "During a Traffic Stop",
            "description": "Know your rights and responsibilities when pulled over by police during a traffic stop.",
            "your_rights": [
                "Right to remain silent beyond providing license, registration, and insurance",
                "Right to refuse consent to search your vehicle",
                "Right to record the interaction (First Amendment)",
                "Right to ask 'Am I free to go?' when stop seems complete",
                "Right to an attorney if arrested"
            ],
            "what_to_do": [
                "Pull over safely as soon as practical",
                "Turn off engine and turn on interior light if dark",
                "Keep hands visible on steering wheel",
                "Provide license, registration, insurance when asked",
                "Clearly state 'I do not consent to a search' if asked",
                "Stay calm and polite"
            ],
            "what_not_to_do": [
                "Don't reach for documents until asked",
                "Don't argue or become confrontational",
                "Don't physically resist even if you believe rights violated",
                "Don't consent to a search - say 'I do not consent'",
                "Don't answer questions about where you've been or where you're going"
            ],
            "related_amendments": [4, 5],
            "related_cases": ["Terry v. Ohio", "Rodriguez v. United States", "Schneckloth v. Bustamonte"]
        },
        {
            "id": str(uuid.uuid4()),
            "scenario": "filming_police",
            "title": "Filming Police Officers",
            "description": "Your First Amendment right to record police performing their duties in public.",
            "your_rights": [
                "Right to openly record police in public spaces",
                "Right to record from a reasonable distance",
                "Right to keep your recording - police cannot delete it without a warrant",
                "Right to refuse to show recording without a warrant",
                "Right to refuse to stop recording"
            ],
            "what_to_do": [
                "Record openly - don't try to hide it",
                "Maintain a safe distance from officers",
                "Announce you are recording if asked",
                "Stay calm and don't interfere with police actions",
                "Back up recording to cloud if possible",
                "Know your state's specific laws on recording"
            ],
            "what_not_to_do": [
                "Don't physically interfere with police",
                "Don't enter restricted areas to get a better angle",
                "Don't touch police officers or their equipment",
                "Don't become confrontational",
                "Don't delete your recording if asked - comply under protest and note it"
            ],
            "related_amendments": [1],
            "related_cases": ["Glik v. Cunniffe", "Turner v. Driver", "ACLU v. Alvarez"]
        },
        {
            "id": str(uuid.uuid4()),
            "scenario": "home_search",
            "title": "Police at Your Door",
            "description": "Your Fourth Amendment rights when police come to your home.",
            "your_rights": [
                "Right to refuse entry without a warrant",
                "Right to see the warrant before allowing entry",
                "Right to verify warrant details (address, scope)",
                "Right to remain silent",
                "Right to refuse consent to search"
            ],
            "what_to_do": [
                "Ask through the door if they have a warrant",
                "If no warrant, clearly say 'I do not consent to entry'",
                "If they claim a warrant, ask them to slide it under door or show through window",
                "Check warrant has correct address and judge's signature",
                "Step outside and close door to talk if you choose",
                "Document badge numbers and everything said"
            ],
            "what_not_to_do": [
                "Don't open the door wide - speak through it or use chain",
                "Don't consent to search even if you have nothing to hide",
                "Don't physically resist if police force entry",
                "Don't lie to police - silence is better",
                "Don't let nervousness be interpreted as consent"
            ],
            "related_amendments": [4],
            "related_cases": ["Mapp v. Ohio", "Katz v. United States"]
        },
        {
            "id": str(uuid.uuid4()),
            "scenario": "street_stop",
            "title": "Stopped on the Street (Terry Stop)",
            "description": "Your rights during a brief investigatory stop by police.",
            "your_rights": [
                "Right to ask 'Am I being detained or am I free to go?'",
                "Right to know the reason for detention if not free to leave",
                "Right to remain silent",
                "Right to refuse consent to search",
                "Right to an attorney if arrested"
            ],
            "what_to_do": [
                "Ask clearly: 'Am I free to go?'",
                "If detained, ask: 'What is your reasonable suspicion?'",
                "Identify yourself if required by state law",
                "State clearly: 'I wish to remain silent'",
                "Say: 'I do not consent to a search'",
                "Keep hands visible and don't make sudden movements"
            ],
            "what_not_to_do": [
                "Don't run or walk away if detained",
                "Don't physically resist a frisk for weapons",
                "Don't answer questions about where you're going or what you're doing",
                "Don't consent to search pockets or bags",
                "Don't provide false information"
            ],
            "related_amendments": [4, 5],
            "related_cases": ["Terry v. Ohio", "Florida v. Bostick"]
        },
        {
            "id": str(uuid.uuid4()),
            "scenario": "arrest",
            "title": "If You Are Arrested",
            "description": "Your Fifth and Sixth Amendment rights during and after arrest.",
            "your_rights": [
                "Right to remain silent (Miranda rights)",
                "Right to an attorney before and during questioning",
                "Right to appointed attorney if you cannot afford one",
                "Right to know the charges against you",
                "Right to make a phone call",
                "Right to refuse consent to search"
            ],
            "what_to_do": [
                "Clearly state: 'I am invoking my right to remain silent'",
                "Clearly state: 'I want an attorney before any questioning'",
                "Provide identifying information (name, address, DOB)",
                "Comply with booking procedures",
                "Use phone call to contact attorney or family",
                "Document badge numbers and officers involved"
            ],
            "what_not_to_do": [
                "Don't resist arrest physically",
                "Don't answer questions without attorney present",
                "Don't consent to search of phone or belongings",
                "Don't sign anything without understanding it",
                "Don't discuss your case with cellmates",
                "Don't talk to police even if they seem friendly"
            ],
            "related_amendments": [5, 6],
            "related_cases": ["Miranda v. Arizona", "Gideon v. Wainwright"]
        },
        {
            "id": str(uuid.uuid4()),
            "scenario": "protest",
            "title": "At a Protest or Demonstration",
            "description": "Your First Amendment rights to peaceful assembly and protest.",
            "your_rights": [
                "Right to peacefully assemble in public spaces",
                "Right to carry signs and distribute literature",
                "Right to photograph and record",
                "Right to remain silent if questioned",
                "Right to observe police activities"
            ],
            "what_to_do": [
                "Stay on public property (sidewalks, parks, plazas)",
                "Know if permit is required for your event",
                "Bring ID but know you may not have to show it",
                "Document police interactions",
                "Have legal support number written on arm",
                "Stay with a buddy"
            ],
            "what_not_to_do": [
                "Don't block traffic or building entrances",
                "Don't trespass on private property",
                "Don't engage in violence or property destruction",
                "Don't resist arrest if police decide to arrest",
                "Don't bring weapons",
                "Don't antagonize police or counter-protesters"
            ],
            "related_amendments": [1],
            "related_cases": ["Brandenburg v. Ohio", "Texas v. Johnson"]
        }
    ]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    # Auto-seed database on startup if empty
    count = await db.amendments.count_documents({})
    if count == 0:
        logger.info("Seeding database with constitutional rights data...")
        amendments_data = get_amendments_data()
        if amendments_data:
            await db.amendments.insert_many(amendments_data)
        cases_data = get_cases_data()
        if cases_data:
            await db.cases.insert_many(cases_data)
        faqs_data = get_faqs_data()
        if faqs_data:
            await db.faqs.insert_many(faqs_data)
        guides_data = get_know_your_rights_data()
        if guides_data:
            await db.know_your_rights.insert_many(guides_data)
        logger.info("Database seeded successfully!")

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
