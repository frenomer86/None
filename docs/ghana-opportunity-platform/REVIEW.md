# Ghana Opportunity Platform: Expert Review of the Strategy Write-up

**Status:** Review before build · **Date:** 30 November 2026 · **Hosting target:** VPS
**Reviews:** the strategy write-up "I have investigated Ghana's existing entrepreneurship ecosystem…" (sections 1–12 and the final assessment)

---

## 0. Verdict on one page

The write-up's strategy is mostly right. It says data quality matters more than agent count, it measures outcomes instead of downloads, it partners with existing institutions instead of fighting them, it keeps the core free, and it designs for low bandwidth. Keep all of that.

**It is not yet a document you can build from.** It is an analysis, not a specification. It has no architecture, no data model, no cost model, no legal plan, no team plan, no timeline and no acceptance criteria. Several of its facts need fixing, and all of its source links are broken. It also leaves out the competitor that will matter most: free general-purpose AI assistants.

### The 12 changes to make before writing code

| # | Change | Why |
|---|---|---|
| 1 | Fix the factual errors and restore the missing citations (§1). | The doc will go to government and funders. One wrong partner name costs credibility. |
| 2 | Treat **free AI chatbots** (ChatGPT, Gemini, Claude, Meta AI inside WhatsApp) as the main competitor. | A young person in Ho can already ask "what business can I start here?" for free. Our edge has to be things a chatbot can't have: local ground-truth data, real connections and verified outcomes. |
| 3 | **Move the Opportunity and Funding Radar to Phase 1.** | The write-up calls it "a major acquisition feature" and then schedules it fifth. It is the cheapest feature to build, people already search for it, and it needs no local data to be useful. |
| 4 | **Don't spend Phase 1 building a database with no users.** Build the data through the users. | A 12-month data project with nobody using it is how platforms like this die. |
| 5 | Lead with **"money now"** (buyers, prices, tenders, grants) and put discovery second. | For most rural users the binding constraint is capital, market access and skills, not a lack of ideas. Discovery only spreads when it leads to income. |
| 6 | **WhatsApp-first, voice-capable and multilingual** from day one, plus a light web app. Add USSD and radio for reach. | An English, text-heavy web app excludes most of the target users (§3.4). |
| 7 | Write a **legal and regulatory plan**: registration with the Data Protection Commission, payments, securities and liability (§3.5). | Matching investors, handling money or giving financial projections all carry legal exposure in Ghana. |
| 8 | Build **trust and safety** in from the start (§3.6). | Ghana has heavy grant-scam and Ponzi traffic. One scam that runs through the platform can end it. |
| 9 | **Workflows first, agents second.** Do the arithmetic in deterministic code, never in an LLM. Precompute shared intelligence; don't run agents for each user. | This is the difference between about US$3k a month and US$100k+ a month in AI costs at 100k users (§5.5). |
| 10 | **Narrow the scope:** 3 pilot districts × 3–4 value chains. Monitor only the world events that touch Ghana's priority products. | "Every major industry" and "continuously monitor the world" have no limit and can't be built. |
| 11 | **Give the field network an owner, a budget and incentives** (§2.7). | Field validation is the core of the trust model, and the write-up gives nobody the job of doing it. |
| 12 | **Integrate with the MSME Digital Gateway, GEA, NEIP and BizBox** instead of positioning against them. | They have distribution (Digital Champions in every region) and mandates. We can supply the intelligence. |

---

## 1. Fact-check and corrections

I checked the write-up's claims against public sources (listed in Appendix A).

| # | What the write-up says | What I found | Correction |
|---|---|---|---|
| 1 | The MSME Digital Gateway launched on 29 June 2026. | **Confirmed.** It launched in Accra on UN MSME Day and is now being rolled out nationwide. | Keep. |
| 2 | Partners: GEA, UNDP, GI-KACE and "European Union-supported development initiatives". | It is a **UN Joint SDG Fund** programme led by **UNDP** with **GEA, UNCDF, UNCTAD and GI-KACE**. The EU took part in the launch, but I found nothing showing it funds the Gateway. | Replace the partner list. Drop the EU claim unless a source supports it. |
| 3 | The Gateway seeks to reach "at least 25,000 MSMEs". | **25,000 is the target for the whole programme**: women- and youth-led MSMEs, including access to digital financial services. A UNCDF-linked source puts direct advisory support through the Gateway at about **7,500 MSMEs**. | State both numbers. Don't present 25,000 as the Gateway's user target. |
| 4 | The Gateway's feature list. | The list leaves out the Gateway's biggest asset. MSMEs are **onboarded by trained "Digital Champions"** (GEA Business Advisory Centre officers) across all 16 regions. UNDP gave GEA 90 laptops in October 2026 for this. The Gateway also includes an **e-commerce marketplace with an AfCFTA trade component**. | Add both. The Digital Champions are a human distribution network, and that is the Gateway's real competitive advantage. |
| 5 | Adwumawura, "2026 programme… aged 18–40". | It was **launched on 28 April 2025** and is run by NEIP. NEIP's portal says **18–40**, but ministry descriptions say **18–35**. Its goal is **at least 10,000 businesses a year**. First grants went to **3,212 entrepreneurs, including 245 persons with disabilities**, from April 2026. The 2026 application window appears to be closed. | Give the launch year and flag the age discrepancy. |
| 6 | "Adwumawura AI" answers business questions. | **I couldn't find any public source for this.** NEIP does run Adwumawura with the **KNUST DIPPER Lab** (AI, IoT and blockchain). | Confirm on the NEIP portal or remove the claim. If it exists, it is a direct competitor to our Q&A feature. |
| 7 | BizBox: 250,000 young people by 2027. | **Confirmed.** The write-up leaves out that the target is **70% women and 10% persons with disabilities**. The budget is about **US$55m (GHS 660m)** and the programme runs from November 2023 to December 2027. | Add these details. A 70%-women target should shape our product design (§3.7). |
| 8 | Ghana Ecosystem Snapshot: "more than 200 organisations, nearly 150 programmes". | The snapshot exists. It is run by **ANDE with EcoMap** at ghana.ecomap.tech. I couldn't confirm the counts. | Name the operator. Check the counts on the site before quoting them. |
| 9 | GCYE's "National Young Entrepreneurs Directory". | I couldn't find a standalone directory by that name. GCYE has a **business directory inside its app** and runs the **YES summit**, held in Tamale in 2025. | Check the product name and URL. |
| 10 | Every "Website: …" line. | Each one ends in an object-replacement character (`￼`). **The links were lost when the text was pasted.** The document currently cites nothing. | Restore every URL. Add the date each source was accessed. |
| 11 | *(missing)* | **Ghana's National AI Strategy (2025–2035) was launched on 24 April 2026.** It includes a proposed sovereign LLM ("GhanaChat"), a Responsible AI Authority and a National AI Fund. | Add it. This is the policy frame government will judge us against (§7). |
| 12 | *(missing)* Other relevant players. | General AI assistants. **BizAI.me** (a Ghanaian AI business-planning platform with a business directory, launched in 2024). The **Ghana Hubs Network** centralised startup database. Agri-information services (Esoko, Farmerline). Classifieds and marketplaces (Tonaton, Jiji, Jumia). The PPA's public tender portal. GEPA and the AfCFTA Secretariat in Accra. | Add them to the landscape table. |

**Context worth adding to the write-up:**

- **Informal sector.** About 80% of Ghana's workforce works in the informal sector, which produces only about 27% of GDP (GSS). Design for informal businesses first.
- **Internet.** About 26.3 million internet users (74.6% of the population) at the end of 2025, but only about 8.6 million active social media identities in October 2025. Many people are online through a small number of apps.
- **Mobile.** About 45.9 million cellular connections in late 2026, roughly 128% of the population.

---

## 2. Strategic flaws in the write-up

### 2.1 The real competitor is a free chatbot, not the Gateway

The landscape section compares us only with Ghanaian institutions. But for ordinary users the alternative is a general AI assistant, which is free, multilingual and already on their phone. Anything our platform does that a chatbot can also do (explaining PESTLE, drafting a business plan, describing an industry) has **no defensible value**.

**What a chatbot can't do**, so our product must be built around these:

- Current local prices from named markets, collected this week.
- Verified buyers, suppliers and partners who exist and respond.
- Grants and tenders that are verified as still open, with deadlines tracked and scams filtered out.
- Evidence from the field: someone actually visited, asked customers and got supplier quotes.
- A track record: "47 people in Volta did this; here is what happened to them."
- Real referrals into GEA, NEIP, banks and buyers that lead to action.

### 2.2 Discovery is not the main bottleneck

The write-up makes Local Opportunity Discovery the flagship feature ("discover what you can build around you"). In most communities, people already know what is missing locally. What stops them is **capital, market access, skills and risk**. Discovery is a good hook, but it only creates word of mouth when it leads to income.

**Recommendation:** make the flagship promise *"Find money and markets around you"*. Show buyers looking for products, current prices, open tenders, open grants and nearby demand. Put opportunity discovery in the same feed, with each opportunity linked to a next step.

### 2.3 The roadmap contradicts the acquisition strategy

Section 7 calls the Challenge Radar "a major acquisition feature". Section 9 schedules "Competition and Funding Intelligence" for **Phase 5**. The radar should come **first**:

- It works nationally on day one and needs no hyperlocal data.
- People already search for grants, competitions and scholarships every day.
- It is cheap to build: classify, extract, deduplicate and check deadlines.
- It brings in the users whose profiles and contributions later feed the local data.

### 2.4 Phase 1 builds a database with no users

"Phase 1: Ghana Economic Intelligence Database" means months of data work before anyone gets value. Two things go wrong. You run out of money before you have proof. And without users you can't tell which data matters.

**Fix:** get users through the radar and build the data in the same period. The radar brings users; the local data then grows through their profiles, questions, contributions and outcomes.

### 2.5 The scope has no limit

Phrases like "apply this methodology to every major industry", "continuously studies Ghana and the world" and "an implementation pathway for every opportunity" describe a project with no end.

**Fix:** set explicit limits.

- **Value chains:** start with 3–4 where Ghana has volume and the pilot districts have activity. Examples: poultry and feed, tomatoes and vegetables, cassava and gari, shea, and repair services. Add more only after you can show quality on those.
- **Geography:** 3 pilot districts (§9), then 20–30, then all 261 MMDAs (Metropolitan, Municipal and District Assemblies).
- **Global monitoring:** watch only events that touch Ghana's top import and export products (by HS code) and the inputs of the priority value chains, such as feed, fertiliser, fuel, packaging and the exchange rate. Everything else is noise.

### 2.6 "Free for ordinary Ghanaians" has no unit economics

Free is the right choice. But the write-up never asks what a free user costs. If every user can start a multi-agent investigation, AI spend grows with user count and the platform goes broke as it succeeds. §5.5 puts numbers on this: about US$0.03 per monthly active user when designed right, and over US$1 when designed wrong.

**Fix:**

- **Precompute shared intelligence.** Generate each opportunity dossier once per district and value chain, then serve it to everyone who opens it.
- **Personalise at the cheap matching layer**, not the expensive research layer.
- **Meter or charge for on-demand deep investigations.** Give a free monthly allowance, then charge a small Mobile Money fee or let a sponsor pay.

### 2.7 Field validation has no owner or budget

The three evidence tiers (Discovered → Investigated → Field validated) are the best idea in the document. But nobody is assigned to do the validation, and it isn't costed. Without that, every opportunity stays at "Investigated" forever.

**Fix:** combine several sources of field capacity.

- **Users validate.** "Test this opportunity" tasks: interview 10 customers with a guided script, collect 3 supplier quotes, upload a photo of the market, and earn reputation points or small Mobile Money rewards. Users become the validation engine.
- **Institutional partners already in the districts.** GEA Business Advisory Centre officers (the Digital Champions). MoFA agricultural extension officers. National Service personnel. University field programmes, such as UDS's Third Trimester Field Practical Programme, where students live in rural communities.
- **Market leaders.** Market queens and trade associations control much of the local price and supply information. Partner with them; don't route around them.
- **Quality control.** Random spot checks, GPS and timestamps on observations (privacy-safe), duplicate and collusion detection, and contributor reputation scores.

### 2.8 Business monitoring has no data source

Phase 8 ("Business Monitoring") assumes businesses will report their performance. They won't, unless they get something back every day.

**Fix:** give them a free, very simple **sales and expense record** in WhatsApp or the app, with optional links to Mobile Money statements. In return, the business gets:

1. Its own profit and cash-flow picture.
2. A **verified track record it can show lenders** (shared only with its consent).
3. Benchmarks against similar businesses.

That gives the platform outcome data, survival data and credit-readiness data, all collected with consent. Only data that pays back the person who enters it ever gets entered.

---

## 3. What is missing entirely

### 3.1 Technical architecture

The write-up contains none. See §5.

### 3.2 A data model for Ghana's economic reality

Before any agent runs, define the **ontology**: the entities, relationships and identifiers. Ghana-specific problems this must handle:

- **Geography and boundary changes.** The hierarchy runs region → MMDA → community, using GSS localities, GhanaPostGPS and coordinates. The regions went from 10 to 16 in 2018–2019 and districts were re-demarcated, so older statistics don't line up with today's boundaries. You need **crosswalk tables** that map old units to new ones.
- **Products.** HS codes link to trade data and ISIC codes link to economic activities. Add a **local-name dictionary** across languages (gari, shito, kenkey, olonka, and so on).
- **Units.** Market prices are quoted in non-standard units: olonka, bucket, crate, box, bag, "hundred tubers". Without unit normalisation, price data can't be compared or used.
- **Value-chain graph (the "Opportunity Genome").** Nodes are actors and activities. Edges carry flows of goods, money and services, with volumes, margins and sources. Store it in Postgres tables first. You don't need a graph database until queries demand one.
- **Opportunity record.** Each opportunity has a hypothesis, location, value-chain node, evidence links, status, an economic model with editable assumptions, owners and watchers.
- **People and organisations.** Each has a verification level: unverified, phone-verified, Ghana Card-verified, or institution-verified.

### 3.3 An evidence and provenance model

Extend the three tiers so they can be audited:

| Status | Meaning | Who can set it |
|---|---|---|
| Discovered | A hypothesis, generated by AI or a person | System |
| Investigated | Desk evidence supports it, each key claim is cited, and a red-team check has passed | System, plus a human reviewer for anything published |
| Field validated | Real customers, suppliers and costs are documented | Human validator only |
| Active | Users are pursuing it; outcomes are being tracked | System |
| Stale | Key evidence has passed its expiry date | System (automatic) |
| Disproven or retired | Evidence contradicts it, or the market changed | Human reviewer |

**Rules:**

- Every number shown to a user carries a **source, date, method, confidence and expiry**. Prices expire in about 30 days; population figures last years.
- A generated estimate is **visibly different** from observed data, using colour and labels.
- An LLM may never invent a number that has no source. If evidence is missing, it says so.

### 3.4 Language, literacy and channels

The write-up proposes three expertise modes. Language and channel matter more.

- **Languages.** English plus Twi/Akan, Ewe, Ga, Dagbani and Hausa at launch; add Fante, Dagaare, Nzema and others later. Use AI translation with human review for anything published. Evaluate Ghanaian-language AI providers such as GhanaNLP (Khaya) alongside general models.
- **Voice.** Let users ask and receive answers as **WhatsApp voice notes**. This is the biggest single inclusion lever for users with low literacy.
- **Channels, in priority order:**
  1. **WhatsApp bot**, where users already are.
  2. **A light PWA** (progressive web app): under 200 KB first load, works offline, has a data-saver mode.
  3. **USSD and SMS** for alerts and feature phones.
  4. **Community radio** partnerships ("Opportunity of the week" in local languages, plus phone-in segments).
- **Zero-rating.** Ask MTN or Telecel to zero-rate the platform's data. MTN is already partnering with government on MSME digitalisation (July 2026). This is one of the strongest adoption levers available.
- **Default to Simple mode** and let users go deeper section by section. Don't make them choose a mode up front.

### 3.5 Legal and regulatory plan

**This section is not legal advice.** Engage Ghanaian counsel before launch.

| Area | What applies | What to do |
|---|---|---|
| Personal data | **Data Protection Act, 2012 (Act 843).** Data controllers must register with the Data Protection Commission. | Register before collecting data. Write purpose-specific consent and a retention policy. Run a data protection impact assessment for location, income and ID data. Watch for amendments to the law. |
| Cybersecurity | **Cybersecurity Act, 2020 (Act 1038)** and the Cyber Security Authority. | Set up incident response and breach notification. Check whether any licensing applies to us. |
| Payments | **Payment Systems and Services Act, 2019 (Act 987)**, Bank of Ghana. | **Don't hold or move user funds.** Use licensed providers (MTN MoMo, Telecel Cash, AT Money, Hubtel, Paystack). No escrow without a licence or a licensed partner. |
| Investment matching | **Securities Industry Act, 2016 (Act 929)** and SEC rules on soliciting investment and crowdfunding. | The Exchange may connect people, but must not solicit, pool or advertise investments without SEC clearance. |
| Electronic contracts | **Electronic Transactions Act, 2008 (Act 772).** | Make terms of use and click-through agreements valid under the Act. |
| Liability for advice | General law, consumer protection and negligence. | Opportunity dossiers and simulations are **information, not advice**. Show the evidence tier, state the assumptions, and give a clear "verify before you invest" message. Never guarantee returns. |
| Access to public data | **Right to Information Act, 2019 (Act 989).** | Use it, with care, to get district-level data that isn't published online. |
| AI governance | National AI Strategy and the planned Responsible AI Authority. | Publish an AI transparency page now. That puts us ahead of regulation instead of behind it. |
| Scraped content | Copyright and website terms of use. | Prefer data-sharing agreements. Link to and summarise news rather than republishing it. Respect robots.txt. |

### 3.6 Trust and safety

Ghana's information environment includes fake grants, "registration fee" scams, Ponzi schemes and impersonation of government programmes. The platform will attract all of these.

- **Verify every listed opportunity** against the official source. Show "Verified on [date]", "Expired" and "Unverified".
- **Make one rule loud: "Real grants never ask you to pay to apply."** Flag any listing that asks for a fee.
- **Exchange safety.** Graduated verification. Keep phone numbers private until both sides agree. Advise public meeting places. Give women users extra safety controls. Provide reporting, blocking and dispute handling.
- **Protect users' ideas.** People will fear that their business ideas get copied. Make private projects the default, with explicit sharing.
- **Paid placement.** Never sell ranking for opportunities or lenders. Label every sponsored item.
- **Moderators** who speak the local languages.

### 3.7 Inclusion and bias

- **Data-rich areas get better intelligence.** Accra and Kumasi have far more data than Oti or the Savannah Region, so without correction the AI will serve the rich areas better and widen inequality. Mitigate this on purpose: use satellite and open data for data-poor areas (§4, risk R1), invest in field data there first, and report quality metrics by region.
- **Design for women.** BizBox targets 70% women. Women dominate many trading value chains. Design for time-poor users, offer women-only groups and include safety features.
- **Persons with disabilities.** Make the app accessible (screen readers, voice). Adwumawura and BizBox both set disability targets, so partners will ask about this.

### 3.8 How to evaluate the AI's work

"Intelligence quality" is the product, so it has to be measured.

- **Expert panel.** Local experts (BAC officers, extension officers, bankers, traders) grade a sample of dossiers every week against a fixed rubric: accuracy, usefulness, local realism and correct evidence tier.
- **Golden datasets.** A set of known facts (prices, statistics, programme details) that every pipeline change is regression-tested against.
- **Field accuracy.** Compare AI estimates with field-collected values. Publish the error rates internally.
- **Prediction backtests.** Did "investigated" opportunities hold up once someone went to the field?
- **Cost per workflow,** tracked continuously. Quality and cost can then be traded off deliberately.

### 3.9 Team and operating model

The write-up implies the AI does the work. In practice, **most of the effort and cost is people**: partnerships, field operations, data QA, language review, trust and safety, and user support.

A minimum pilot team:

- A product lead.
- 2–3 engineers: backend and data, plus WhatsApp and frontend.
- 1 data/AI engineer.
- 1 partnerships lead.
- 1 field operations coordinator, with paid contributors in each pilot district.
- Part-time legal and data protection support.
- Language reviewers.

### 3.10 Political and continuity risk

Ghanaian programmes get renamed, restructured or defunded when governments change; NBSSI, for example, became GEA. The next general election is due in December 2028.

- **Stay non-partisan.** Anchor in institutions (GSS, GEA, universities, the private sector), not in individual politicians.
- **Diversify partners and funding** so that no single ministry is critical.
- **Don't share individual-level data with government** without the user's consent. Aggregate data is the default. Business mapping must never become a tax-enforcement tool, or informal businesses will stop participating.

---

## 4. What would make the project impractical (risk register)

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | Hyperlocal data doesn't exist, so the AI produces confident fiction. | High | Fatal | Fill gaps with satellite and open data: Google Open Buildings for settlement size, OpenStreetMap for roads and markets, travel time to the nearest market, night-time lights, and WFP market prices where available. Add field contributors and evidence tiers. Show "insufficient evidence" instead of guessing. |
| R2 | AI costs grow with user count. | High | Fatal | Precompute shared dossiers. Route each task to the right model tier. Use batch processing and prompt caching. Meter deep investigations. Set a per-user cost target (§5.5). |
| R3 | No users, because the product is a data project. | High | Fatal | Radar first, WhatsApp-first, and measure outcomes from month 2. |
| R4 | A scam, fraud or harm incident through the Exchange. | Medium | Fatal | §3.6. Verification, no handling of funds, and a safety-first design. |
| R5 | A user loses money acting on a dossier. | Medium | High | Evidence tiers, explicit assumptions, disclaimers and no guaranteed returns. Encourage small tests before big investments. |
| R6 | Government sees us as a rival to the Gateway, or captures the project politically. | Medium | High | Integrate (API and referrals), stay non-partisan, govern with several stakeholders. |
| R7 | Field network quality collapses (fake observations). | Medium | High | Spot checks, GPS and photo evidence, reputation scores, payment only for verified data. |
| R8 | Scraping breaks: government sites are slow, publish scanned PDFs and change without warning. | High | Medium | Source registry with health checks, an OCR pipeline, data-sharing MoUs, RTI requests, and alerts when a source goes stale. |
| R9 | Over-engineering: hundreds of agents and Kubernetes before product–market fit. | High | High | Workflows first. Docker Compose on a few VPS until scale proves the need for more. |
| R10 | Data breach of location, income or ID data. | Medium | High | Collect only what is needed, encrypt sensitive fields, harden admin access, keep audit logs and test backups. |
| R11 | Notification costs (SMS and WhatsApp templates) grow at scale. | Medium | Medium | Free push notifications and in-chat replies first, user-chosen alert frequency, and a budget line for paid messages. |
| R12 | Dependence on one LLM provider (price or policy changes). | Medium | Medium | Keep a thin model-abstraction layer, run evals per model, and keep prompts and pipelines portable. |

---

## 5. VPS architecture: what works and what doesn't

### 5.1 The "huge quantities of data" assumption needs correcting

Ghana's useful economic data is **small in bytes but scarce, scattered and dirty**. Rough sizes:

| Data | Rough size |
|---|---|
| District development plans (261 MMDAs) | A few GB of PDFs |
| Census and survey tables (PHC 2021, AHIES, GLSS) | Under 10 GB |
| News, tenders and programme pages | Tens of GB of raw files per year, stored in object storage |
| Market prices (100 markets × 50 commodities × weekly) | About 260k rows a year, trivial |
| Building footprints and OpenStreetMap for Ghana | A few GB in PostGIS |
| Embeddings (millions of text chunks) | Tens of GB. **RAM for the vector index is the real sizing constraint.** |

**Conclusion:** the "hot" database stays under about 500 GB for the first two years, and raw archives go to object storage. A VPS setup handles this comfortably. **The hard problems are getting the data, cleaning it and paying for the AI, not storing it.**

### 5.2 Reference architecture

```mermaid
flowchart LR
  subgraph Channels
    WA[WhatsApp bot<br/>text + voice]
    PWA[Light PWA<br/>offline-first]
    USSD[USSD / SMS]
    FIELD[Field contributor app]
    ADMIN[Review & moderation console]
  end
  Channels --> CF[CDN / WAF / DDoS protection]
  CF --> API[App & API servers]
  API --> PG[(PostgreSQL<br/>+ PostGIS + pgvector)]
  API --> RD[(Redis<br/>cache, sessions, rate limits)]
  API --> Q[Durable job queue]
  Q --> ING[Ingestion workers<br/>crawl, OCR, extract, dedupe]
  Q --> INT[Intelligence workflows<br/>radar, dossiers, impact, matching]
  Q --> NOT[Notification workers]
  ING --> OBJ[(Object storage<br/>raw docs, snapshots)]
  ING --> PG
  INT --> LLM[LLM API<br/>tiered models, batch, caching]
  INT --> CALC[Deterministic finance<br/>& simulation engine]
  INT --> PG
  PG --> BK[(Encrypted off-site backups)]
  OBS[Observability<br/>metrics, logs, LLM traces & cost] -.-> API
  OBS -.-> INT
```

**Key design rules:**

1. **No GPU on the VPS.** Call LLMs through APIs. Self-hosting models on CPU VPS is slow and costly. If you later need local speech recognition or translation models, rent GPUs on demand.
2. **Durable, resumable jobs.** Agent workflows run for minutes and fail partway through. Every step must save its progress and be safe to retry. Use a Postgres-backed queue, or Celery/RQ with Redis, at pilot scale. Consider Temporal only if the team already knows it.
3. **Separate the tiers onto different VPS:** app, workers and database. This isolates failures and keeps crawler IP bans away from the app server.
4. **All finance and simulation is code.** Break-even, cash flow and scenarios run in a tested, deterministic engine with versioned assumption sets. The LLM explains results; it never calculates them.
5. **Postgres first.** PostGIS for geography, pgvector (with half-precision vectors) for semantic search, and Postgres full-text search. Add a dedicated search or vector database only when measurements show you need it.
6. **Cache aggressively.** Dossiers, district profiles and radar listings are shared content. Render once and serve from the CDN or cache.

### 5.3 Sizing by stage (indicative)

| Stage | Scope | Infrastructure |
|---|---|---|
| Pilot | Up to 10k MAU (monthly active users), 3 districts | 1 app VPS (4 vCPU, 16 GB). 1 worker VPS (4–8 vCPU, 16 GB). 1 database VPS (8 vCPU, 32 GB, NVMe). Object storage, a CDN/WAF, and off-site backups. Expect a few hundred US dollars a month. |
| Regional | Up to 100k MAU, about 30 districts | 2+ app nodes behind a load balancer. 2–4 worker nodes. Database at 16 vCPU / 64 GB with a streaming replica. Redis. Separate staging environment. |
| National | 1M+ MAU, all 261 MMDAs | Dedicated or managed Postgres with replicas. Separate vector/search nodes if measurements require them. Disaster recovery in a second location. Use Kubernetes only if the team can run it. |

**Hosting location.**

- **Measure latency from Accra before choosing a provider.** West African traffic often routes through Europe, so Western European regions can be as fast as South African ones.
- **Government clients may expect data hosted in Ghana.** Keep that option open: the architecture is portable across VPS providers.

### 5.4 Non-negotiables for operations

- **Backups.** Automated, encrypted backups stored off-site, with point-in-time recovery for Postgres. Do a **monthly restore test**. Set recovery targets (how much data you can lose, how fast you must be back up) for each tier.
- **Observability.** Metrics, logs and uptime checks, plus **LLM tracing with cost per workflow and per user cohort**. Langfuse can be self-hosted for this.
- **Security.**
  - CDN/WAF in front of the app, rate limiting and bot protection.
  - SSH keys only; 2FA and least-privilege roles for admins.
  - Secrets kept out of the repository.
  - Encryption for personal fields; audit logs for every admin read of personal data.
- **Environments and deployment.** Separate staging and production, infrastructure as code (Ansible or Terraform), and CI/CD with automated tests.
- **Source registry.** Every data source has an owner, refresh schedule, licence or terms, last success time and health alerts.

### 5.5 AI cost model: designed right vs designed wrong

**Assumptions:**

- An illustrative month at **100k MAU** with national district coverage.
- **Current Claude API list prices (Nov 2026):**

  | Tier | Input ($/MTok) | Output ($/MTok) | Cache reads ($/MTok) |
  |---|---|---|---|
  | Haiku 5.5 | 0.10 | 0.50 | not listed; ~0.01 assumed |
  | Sonnet 5.5 | 2 | 10 | 0.10 |
  | Opus 5.5 | 4 | 20 | 0.20 |

  Batch processing is 50% off. MTok = one million tokens.
- **The design is provider-agnostic.** Rerun these numbers with whatever models you choose.

| Workload | Model tier | Volume per month | Est. cost per month |
|---|---|---|---|
| Document ingestion and extraction | Small, batch | 30k documents | ~$15 |
| Grant, tender and programme radar | Small, batch | 5k listings | ~$2 |
| District dossier refresh: research | Mid | 783 dossiers (¼ of 3,132 per month) | ~$720 |
| District dossier refresh: red-team review | Top | 783 reviews | ~$266 |
| User Q&A, simple (80%) | Small, cached context | 640k questions | ~$316 |
| User Q&A, complex (20%) | Mid, cached context | 160k questions | ~$1,516 |
| Translation of refreshed summaries | Mid | 783 × 5 languages | ~$102 |
| **Total** | | | **~$2,940 (≈ $0.03 per MAU)** |

**The same platform designed wrong:**

- Every user runs one on-demand deep investigation a month (about $1.26 each): **~$126,000 a month at 100k MAU** and **~$1.26M a month at 1M MAU**.
- All Q&A on the top model with no caching: **~$27,000 a month** for Q&A alone.

**Plan for 2–3× the modelled figures.** The model leaves out retries, agent loops that run long, web-search and tool fees, and messaging fees.

**Target:** keep AI spend at or below **US$0.10 per MAU per month**, and track **cost per verified outcome** (§10).

---

## 6. What will bring in ordinary users

People adopt what pays them back quickly and what their friends use. Order the features by **time to first value**:

| Time to value | Feature | Why it pulls people in |
|---|---|---|
| Minutes | **Opportunity Radar:** grants, competitions, scholarships, tenders and programmes, matched to the user's profile, with deadlines and scam flags | People already search for these. Alerts bring them back every week. |
| Minutes | **Market prices:** this week's prices in nearby markets, in local units, by voice note | Immediate commercial value for traders and farmers. |
| Days | **Buyer and supplier requests:** "Buyers looking for 200 crates of tomatoes in Kumasi" | Direct path to income. Creates two-sided network effects. |
| Days | **Local opportunity feed** with evidence tiers and "who else is interested" | The discovery hook from the write-up, now tied to action. |
| Weeks | **Test this opportunity:** guided demand-testing tasks with templates | Users validate cheaply, and the platform gets field data. |
| Weeks | **Simple business records** with a lender-ready profile | Daily habit, a path to credit, and outcome data. |
| Months | **Execution pathway:** skills, registration, referrals to GEA/NEIP, funding matches | Turns intent into a business. |

**Growth loops:**

- Users share opportunity cards to WhatsApp groups, with each card linking back to the platform.
- "Invite a partner" from inside the Exchange.
- Success stories in each user's own district.
- Community radio segments.
- District Opportunity Champions, recruited from top contributors.
- Joint onboarding with the GEA Digital Champions.

**Trust signals on every screen:**

- Verified sources, with the date each was checked.
- Evidence tier badges.
- "We never charge you to apply."
- Plain-language privacy promises.

---

## 7. What will bring in government and institutions

Governments adopt platforms that help them **deliver their mandates and prove results**. Offer these:

1. **District Economic Profiles, free for all 261 MMDAs.**
   - What it is: local production, prices, missing services, investment opportunities, and youth and women engagement.
   - What it does for assemblies: helps with their medium-term development plans (prepared under NDPC guidelines), investor brochures and local economic development work.
2. **Programme outcome tracking**, with participants' consent.
   - Who it serves: Adwumawura, BizBox and the Gateway all need evidence on jobs, survival and income.
   - What it does: offers verified outcome tracking for their beneficiaries, which DFIs (development finance institutions) and ministries will pay for.
3. **Intelligence API for the MSME Digital Gateway.**
   - What it does: feeds verified opportunities, prices and programme matches into the Gateway, and refers users to its Digital Champions and BACs.
   - The effect: a potential rival becomes the biggest distribution channel.
4. **Policy impact briefs**, the write-up's Opportunity Impact Engine narrowed to a usable scope. Example: "If the feed import duty changes, here are the poultry businesses affected, by district."
   - Who uses them: MoTAI, the Ministry of Finance and the 24-Hour Economy Secretariat.
5. **Alignment with national priorities.**
   - Position the platform as a flagship applied-AI case under the **National AI Strategy**: local-language AI, responsible-AI transparency, and data sovereignty options.
   - Map features to flagship programmes (24-Hour Economy, Feed Ghana, Adwumawura, the National Apprenticeship Programme).
6. **A quarterly "Ghana Opportunity Index"**: district rankings, price indices and an opportunity pipeline.
   - Media cover it, government quotes it, and it establishes the platform as the reference source.
7. **Open aggregate data.** Publish aggregated datasets openly for researchers and government. Keep the granular, real-time and verified layer as the proprietary asset.
8. **Independent impact evaluation** with a research partner such as IPA (Innovations for Poverty Action) Ghana or a university. Credible evidence opens government and donor budgets.

**Boundaries that protect user trust:** government gets aggregates by default and never individual records without explicit consent. State this publicly.

---

## 8. How to become number one

The number of agents and the choice of LLM are **not** moats, because anyone can copy them. These are:

| Moat | How to build it |
|---|---|
| **Proprietary local ground-truth data** | Field contributors, user validation tasks, weekly market prices, business records and outcome data. It compounds every month and a competitor can't scrape it. |
| **An outcome track record** | Publish verified outcomes by district and value chain. "Cost per verified outcome" is the number funders and government understand. |
| **Two-sided liquidity in specific value chains** | Win one value chain in one region completely (enough buyers and sellers that requests get answered) before going wide. |
| **Institutional integration** | Become the intelligence layer behind the Gateway, NEIP, banks, MFIs (microfinance institutions) and assemblies through APIs and MoUs. |
| **A trust brand** | Scam-free, verified and transparent about methods and errors. In a market full of fake opportunities, trust is the brand. |
| **Reach in local languages and channels** | WhatsApp, voice, local languages, radio and zero-rated data. |

**The flywheel:**

> More users → more field observations, prices and outcomes → better local intelligence → more real results → stories, press and institutional endorsement → more users and more buyers, funders and partners on the Exchange → …

**The positioning line:** *"Find money and markets around you, verified."* Avoid "an AI-powered multi-agent platform". The write-up is right about this.

**Revenue that doesn't compromise free access:**

1. **B2G and DFI contracts.** District dashboards, programme outcome tracking and policy briefs.
2. **Institutional data subscriptions.** Banks, MFIs, FMCG distributors, agribusiness offtakers, NGOs and consultancies.
3. **Lead and referral fees from licensed lenders and service providers.**
   - Disclose every fee.
   - Ranking is never for sale.
   - Monitor that the platform isn't pushing loans because they pay.
4. **Premium deep investigations and professional analytics,** paid by Mobile Money.
5. **Grants for the public-good layer during the first 18–24 months.** Plan to depend on grants less over time.

---

## 9. Revised roadmap with exit criteria

| Phase | When | Build | Exit criteria (all must hold before moving on) |
|---|---|---|---|
| 0. Foundations | Weeks 0–6 | Legal entity. Data Protection Commission registration. 1–2 partnership MoUs. Choose pilot districts and value chains. Ontology v1. Source registry. Eval rubric. Architecture skeleton and CI. | Registration filed. At least 1 signed partner. Rubric agreed with the expert panel. |
| 1. Radar | Months 2–4 | National Opportunity Radar on WhatsApp and the PWA: grants, competitions, programmes and tenders. Verification and expiry. Scam flags. Profile matching. English plus 2 local languages. | 10k users. At least 25% active weekly. At least 1,000 tracked "applied" actions. Under 2% stale listings. |
| 2. Local intelligence pilot | Months 3–7 | Profiles for 3 pilot districts (Accra, Ho, 1 rural district, as the write-up proposes). Weekly price collection. Dossiers for 3–4 value chains with evidence tiers. Deterministic simulator. "Test this opportunity" tasks. | Expert panel scores at least 4/5. At least 20 opportunities field-validated. Price coverage of at least 80% for target markets. |
| 3. Exchange and execution | Months 6–10 | Buyer and supplier requests. Partner matching with verification. Referrals to GEA BACs, NEIP and lenders. Simple business records. | At least 100 verified matches. First verified sales, contracts and loans through partners. No serious safety incidents. |
| 4. Regional scale and institutions | Months 9–15 | 20–30 districts. Narrow Impact Engine (priority HS codes and input prices). District dashboards. First institutional subscriptions. Gateway API pilot. | Cost per MAU within target. At least 2 paying institutional clients. 30% of districts served by active contributors. |
| 5. National | Months 15–24 | All 261 MMDAs. Public API. Quarterly Ghana Opportunity Index. Independent impact study starts. | Outcome evidence published. Revenue covers infrastructure and AI costs. |

---

## 10. Revised metrics

**North star:** *verified economic outcomes per month.* These are first sales, contracts, funding received, business registrations and hires that the platform verifiably contributed to.

**Funnel:**

| Stage | Definition |
|---|---|
| Reached | Saw the platform |
| Activated | Set up a profile and saw local opportunities |
| Engaged | Active weekly |
| Acted | Applied, contacted someone, tested demand or listed something |
| Outcome | A verified result |
| Sustained | Business still trading at 12 and 24 months |

**Guardrails:**

- Scam reports and safety incidents.
- Stale listings (%).
- Dossier accuracy against field data.
- AI cost per MAU and **cost per verified outcome**.
- Outcome distribution by region, gender and disability.
- Contributor data quality score.

The write-up's outcome list (businesses started, survival at 12 and 24 months, jobs, income change) is correct. Keep it, and add **baselines**: you can't claim income change without knowing the starting point.

---

## 11. Decisions the founders need to make before building

1. **Legal and governance form:** for-profit, social enterprise, or a foundation plus an operating company? This affects which grants you can get and whether institutions trust you.
2. **Primary channel:** WhatsApp-first (recommended) or app-first?
3. **Pilot districts and 3–4 value chains:** which ones, chosen by data availability and partner presence.
4. **Relationship with the MSME Digital Gateway, GEA and NEIP:** integrate (recommended), coexist or compete?
5. **Will the platform ever touch money?** Recommended: no. Partner with licensed providers.
6. **AI provider and data processing location,** and what users are told about it in consent screens.
7. **Funding for the first 18–24 months:** grants, founders' capital, pilot contracts, or a mix?
8. **Who owns field operations,** and the budget for it.

---

## Appendix A: Sources checked (accessed November 2026)

- UNDP Ghana. *MSME Digital Gateway Launched to Connect Entrepreneurs to Business Support, Finance, and Markets.* https://www.undp.org/ghana/press-releases/msme-digital-gateway-launched-connect-entrepreneurs-business-support-finance-and-markets
- UNDP Ghana. *Digital Champions Driving MSME Digital Growth Across Ghana.* https://www.undp.org/ghana/news/digital-champions-driving-msme-digital-growth-across-ghana
- UNDP. *UNDP Hands Over 90 Laptops to GEA to Strengthen Digital Support for MSMEs.* https://www.undp.org/node/611396
- UN Ghana. *Driving Growth for Ghana's MSMEs: A Comprehensive Approach to Digital Transformation.* https://ghana.un.org/en/284927-driving-growth-ghana%E2%80%99s-msmes-comprehensive-approach-digital-transformation
- GNA. *Government, MTN deepen digital push to accelerate MSME growth* (July 2026). https://gna.org.gh/2026/07/government-mtn-deepen-digital-push-to-accelerate-msme-growth/
- GNA. *President Mahama launches Adwumawura Programme* (April 2025). https://gna.org.gh/2025/04/president-mahama-launches-adwumawura-programme-to-empower-youth-entrepreneurs/
- YEN. *Gov't Funding Young Entrepreneurs Aged 18 to 40.* https://yen.com.gh/ghana/315443-govt-funding-young-entrepreneurs-aged-18-40-qualifies-how-apply/
- News Ghana. *Ghana Begins Paying Grants to 3,212 Youth Entrepreneurs Under Adwumawura.* https://www.newsghana.com.gh/ghana-begins-paying-grants-to-3212-youth-entrepreneurs-under-adwumawura/
- KNUST DIPPER Lab. *Introducing Adwumawura.* https://dipperlab.knust.edu.gh/introducing-adwumawura
- Mastercard Foundation. *GEA and the Mastercard Foundation Partner to Empower 250,000 Young Ghanaians through BizBox Program.* https://mastercardfdn.org/en/news/gea-and-the-mastercard-foundation-partner-to-empower-250000-young-ghanaians-through-bizbox-program/
- Mastercard Foundation. *BizBox.* https://mastercardfdn.org/en/what-we-do/our-programs/bizbox/
- ANDE / EcoMap. *Ghana Ecosystem.* https://ghana.ecomap.tech/
- Youth Business International. *Ghana Chamber of Young Entrepreneurs (GCYE).* https://youthbusiness.org/members/ghana-chamber-of-young-entrepreneurs-gcye/
- GNA. *GCYE opens YES 2025 in Tamale.* https://gna.org.gh/2025/10/ghana-chamber-of-young-entrepreneurs-opens-yes-2025-in-tamale/
- Ministry of Communication. *Ghana launches National AI Strategy* (24 April 2026). https://moc.gov.gh/2026/04/24/ghana-launches-national-ai-strategy-to-drive-digital-transformation-and-economic-growth/
- Citi Newsroom. *National AI Strategy: does Ghana understand what it just committed to?* https://citinewsroom.com/2026/04/national-ai-strategy-does-ghana-understand-what-it-just-committed-to-article/
- MyJoyOnline. *BizAI.me launches business AI platform in Ghana.* https://www.myjoyonline.com/bizai-me-launches-revolutionary-business-ai-platform-in-ghana-democratizing-entrepreneurship/
- MyJoyOnline. *Ghana Hubs Network building centralized database for startups and hubs.* https://myjoyonline.com/ghana-hubs-network-building-centralized-database-for-startup-and-hubs
- DataReportal. *Digital 2026: Ghana.* https://datareportal.com/reports/digital-2026-ghana
- DataReportal. *Digital 2027: Ghana.* https://datareportal.com/reports/digital-2027-ghana
- Citi Newsroom. *Ghana's informal sector holds 80% of jobs, contributes just 27% to GDP – GSS* (Feb 2025). https://citinewsroom.com/2025/02/ghanas-informal-sector-holds-80-of-jobs-contributes-just-27-to-gdp-gss/

The cost figures in §5.5 come from [`cost_model.py`](./cost_model.py), which uses Anthropic's published API list prices as of November 2026. Re-run it with your actual provider, volumes and prices.
