# Project Charter: Assembly and Drilling Jig for a Fuselage Frame Segment

| | |
|---|---|
| **Project ID** | JIG-2027-001 |
| **Client** | Nordwerk Aerostructures GmbH, Hamburg (fictional) |
| **Project manager** | Ian Sony Cherian |
| **Budget at completion** | EUR 450,000 |
| **Planned duration** | 37 weeks, 11 Jan 2027 to 24 Sep 2027 |
| **Approach** | Plan-driven, phase-gated |

> All data in this project is fictional. This is a self-directed portfolio project.
> Numbers come from [`00_project_data/project_data.yaml`](../00_project_data/project_data.yaml).

---

## 1. Business case

The client is ramping up production of a fuselage frame segment. Holes are drilled today with manual templates, which causes rework and long cycle times. A dedicated assembly and drilling jig positions each frame and guides all 48 holes through drill bushings.

| Benefit (client estimate, fictional) | Value |
|---|---|
| Drilling time saved per frame | 6 hours |
| Rework cost avoided per year | EUR 300,000 |
| Payback of EUR 450,000 investment | under 2 years |

**Critical success factors:** frozen interface at PDR, a capable machining supplier, and early booking of metrology resources.

## 2. Goals (SMART)

| # | Goal | Measure | Deadline |
|---|---|---|---|
| G1 | Deliver an accepted jig | Customer acceptance signed after trial on 3 frames | 17 Sep 2027 (week 36) |
| G2 | Stay within budget | Actual cost at completion within EUR 450,000 plus approved risk reserve | Project closure |
| G3 | Meet hole position accuracy | All 48 holes within +/-0.10 mm, confirmed at first article inspection (AS9102) | 3 Sep 2027 (week 34) |
| G4 | Pass FAI first time | Zero major non-conformances at FAI | 3 Sep 2027 (week 34) |

**Goal conflict (time vs. cost):** If the machining supplier is late, recovering the schedule (G1) needs extra money (G2). The month-5 status report shows how this conflict is decided, with three options priced against the weeks they recover.

## 3. Project classification

| Criterion | Classification |
|---|---|
| Project type | External customer project: development and manufacture |
| Complexity | Medium: 3 sites, 2 countries, 1 external supplier |
| Novelty | Adaptation of known jig concepts to a new frame |
| Risk level | Medium (expected risk cost about 9% of budget) |
| Chosen approach | Plan-driven with formal gates (PDR, CDR, Release to Manufacture, FAI, Acceptance). Reason: fixed scope, fixed price, hardware with long lead times, and regulated quality requirements. |

## 4. Scope

**In scope**
- Requirements and interface definition with the client
- Concept and detailed 3D design, stiffness and tolerance analysis
- Manufacturing drawings, bill of materials
- Procurement of machined and standard parts
- Machining, assembly, laser tracker alignment
- First article inspection per AS9102
- Customer trial on 3 frames, acceptance
- Tool documentation, user manual, handover

**Out of scope**
- Installation of the jig on the client's assembly line
- Drilling tools and drilling machines
- Operator training beyond a 1-day handover
- Maintenance after acceptance

## 5. Stakeholders

| Stakeholder | Role | Power | Interest | Strategy |
|---|---|---|---|---|
| Client tooling manager (Hamburg) | Customer, accepts the jig | High | High | Manage closely: weekly call, monthly steering committee |
| Client quality department | Approves FAI | High | Medium | Keep satisfied: involve in FAI plan at CDR |
| Client production (assembly line) | End user of the jig | Medium | High | Keep informed: invite to PDR, CDR and trial |
| Design team (Toulouse) | Designs the jig | Medium | High | Manage closely: weekly sync, design reviews |
| Machining supplier (Bremen) | Manufactures parts | Medium | Medium | Keep satisfied: weekly progress call during machining |
| Metrology team | Aligns and measures the jig | Low | High | Keep informed: resource booking at CDR |
| Consultancy management | Owns budget and margin | High | Medium | Keep satisfied: monthly status report |

## 6. Organisation and responsibilities (RACI)

R = Responsible, A = Accountable, C = Consulted, I = Informed

| Activity | Project Manager | Client | Design Lead (Toulouse) | Procurement Lead | Machining Supplier | Metrology Lead | Quality Lead |
|---|---|---|---|---|---|---|---|
| Project plan and baseline | A/R | C | C | C | I | I | I |
| Requirements and interfaces | A | C | R | I | I | I | C |
| Design and analysis | A | C | R | I | C | C | C |
| PDR / CDR | A/R | C | R | I | I | C | C |
| Sourcing and orders | A | I | C | R | C | I | I |
| Machining and assembly | A | I | C | C | R | I | I |
| Alignment and measurement | A | I | I | I | C | R | C |
| First article inspection | A | C | C | I | C | C | R |
| Customer trial and acceptance | A/R | C | C | I | I | R | C |
| Change control | A/R | C | C | C | I | I | C |
| Status reporting | A/R | I | C | C | C | C | C |

## 7. Communication plan (Germany / France)

| Meeting / report | Participants | Frequency | Language | Owner |
|---|---|---|---|---|
| Project sync | PM, Design Lead, Procurement Lead | Weekly | English | Project Manager |
| Client call | PM, Client tooling manager | Weekly | German | Project Manager |
| Steering committee | PM, Client, Consultancy management | Monthly | German | Project Manager |
| Design reviews (PDR, CDR) | All leads, Client quality and production | At gate | English | Design Lead |
| Supplier progress call | PM, Procurement Lead, Supplier | Weekly during machining | German | Procurement Lead |
| Status report | Client, Consultancy management | Monthly | German and English | Project Manager |

**Cultural note:** The Toulouse team works in French and English, the client in German. One shared interface document in English is the single reference for all technical decisions. Every decision is confirmed in writing within 24 hours.

## 8. Phases and gates

| Phase | Ends with gate | Planned date |
|---|---|---|
| Initiation and planning | Kick-off | 11 Jan 2027 |
| Concept | Preliminary Design Review (PDR) | 12 Mar 2027 (week 9) |
| Detailed design | Critical Design Review (CDR), Release to manufacture | 14 May 2027 (week 18) |
| Procurement and manufacturing | Jig assembled | 13 Aug 2027 (week 31) |
| Verification | FAI passed | 3 Sep 2027 (week 34) |
| Acceptance | Customer acceptance | 17 Sep 2027 (week 36) |
| Closure | Handover, lessons learned | 24 Sep 2027 (week 37) |

## 9. Approval

| Role | Name | Date |
|---|---|---|
| Client tooling manager | (fictional) | |
| Project manager | Ian Sony Cherian | |
