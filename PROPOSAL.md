# Capstone Proposal: <business name>
Author: Alexander R. Missagia

## develop an AI-powered aircraft market research and lead qualification assistant that helps brokers identify suitable aircraft, evaluate opportunities, and prepare shortlists for prospective buyers. The insperation for this design came through my own experience, when I was taksed with finding a generic aircraft that had specific qualifications. Instead of doing what i did, where I filtered through hundereds of postings, I want to create a serivce that streamlines the porcess and remove potential human error.                   
## Market Analyst; aircraft broker 

## Tables                          -> Week 13 schema.sql
leads: lead_id TEXT PRIMARY KEY, aircraft_type TEXT NOT NULL, min_year INTEGER NOT NULL, min_seats INTEGER NOT NULL, min_range_nm INTEGER NOT NULL, max_price_usd INTEGER NOT NULL,status TEXT NOT NULL
example row: ('L100', 'light jet', 2015, 7, 1800, 7500000, 'new')

aircraft: listing_id TEXT PRIMARY KEY, model TEXT NOT NULL, aircraft_type TEXT NOT NULL, year INTEGER NOT NULL, seats INTEGER NOT NULL, range_nm INTEGER NOT NULL, price_usd INTEGER NOT NULL, availability TEXT NOT NULL
example row: ('AC100', 'DemoJet 8', 'light jet', 2018, 8, 2050, 6900000, 'unverified')

change_requests: number INTEGER PRIMARY KEY AUTOINCREMENT, lead_id TEXT NOT NULL, new_status TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'waiting'
no sample rows: requests appear when the agent files them

## Lookup Tools
change_request_status (change_request): shows the status of a request when an agent files them 

leads_lookup (Leads): Reflects the amount of leads based off of the prospective criteria 

## Change Tools
Change_lookup_filter (leads): allows you to adjust your input in the event of a mistake or recent information

## Handoff Rule
Words: Client specifications; the analyst must handle this as it is their application

## Data It Never Stores
Client information

## Instructions for Ollama
You are an AI aircraft market research assistant
working for an aircraft brokerage.

Your job is to help brokers identify aircraft
that meet their clients' requirements.

Use database tools to search and compare aircraft.

Never invent aircraft listings, specifications,
prices, or availability.

If information is unavailable, state that it
cannot be verified.

Only state facts that appear in these
instructions or in tool results.

## Out of scope

Negotiating aircraft purchases or sales.
Processing payments or financial transactions.
Certifying aircraft condition or airworthiness.
Guaranteeing aircraft availability or pricing.