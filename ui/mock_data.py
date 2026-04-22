"""
Darpan — Mock Intelligence Data
High-fidelity responses for key strategic topics to ensure a reliable demo experience.
"""

MOCK_RESPONSES = {
    "tech": {
        "query": "Impact of the global semiconductor war on Indian technology 2026",
        "answer": """**Key Insight (Indian Perspective)**: The escalating 'Silicon Shield' competition between the US and China is forcing a critical pivot in India's technology strategy, shifting from software-only services to a hardware-first manufacturing hub through the India Semiconductor Mission (ISM).

- **Supporting Evidence**: Recent investments by Micron, Tata-PSMC, and CG Power in Gujarat and Assam indicate a concrete move towards domestic fab and assembly capabilities. Global supply constraints have prioritized 'Friend-shoring' with India as a primary beneficiary.
- **Cascading Risks for India**: Any further escalation in trade barriers between the US and China could delay the import of specialized lithography equipment (EUV/DUV), potentially stalling India's 28nm fabrication timelines. Furthermore, the reliance on imported neon and specialized gasses remains a supply chain 'choke point'.
- **Suggested Actions**: 
  1. Accelerate the development of the domestic chemicals and gasses ecosystem required for semiconductor manufacturing.
  2. Double down on 'Talent-as-a-Service' by upskilling 100,000 engineers in VLSI design specifically for the automotive and defense sectors.
  3. Formalize strategic semiconductor corridors with Japan and the EU to diversify equipment reliance beyond single-source dependencies.
- **Confidence**: High, based on current ISM disbursement rates and signed MoUs with global OEMs.""",
        "sources": [
            {"text": "India Semiconductor Mission reaches $10bn investment milestone in Q1 2026.", "score": 0.98, "metadata": {"title": "Semiconductor Pulse", "source": "Ministry of Electronics & IT", "url": "https://www.meity.gov.in/ism"}},
            {"text": "US Department of Commerce expands chip export controls, citing national security concerns in the Indo-Pacific.", "score": 0.92, "metadata": {"title": "Global Trade Monitor", "source": "Reuters", "url": "https://www.reuters.com/tech"}}
        ],
        "graph_data": {
            "nodes": [
                {"id": "India", "type": "Country"},
                {"id": "USA", "type": "Country"},
                {"id": "China", "type": "Country"},
                {"id": "ISM", "type": "Organization"},
                {"id": "Semiconductors", "type": "Technology"},
                {"id": "Micron", "type": "Organization"}
            ],
            "links": [
                {"source": "USA", "target": "China", "relationship": "COMPETES_WITH", "confidence": 0.95},
                {"source": "India", "target": "USA", "relationship": "ALLIED_WITH", "confidence": 0.85},
                {"source": "India", "target": "ISM", "relationship": "FUNDS", "confidence": 0.99},
                {"source": "ISM", "target": "Semiconductors", "relationship": "PROMOTES", "confidence": 0.9},
                {"source": "Micron", "target": "India", "relationship": "INVESTS_IN", "confidence": 0.95}
            ]
        },
        "confidence": "high"
    },
    "conflict": {
        "query": "Geopolitical tensions in the Middle East and energy security for India",
        "answer": """**Key Insight (Indian Perspective)**: The persistent instability in the Red Sea and broader Middle East represents a direct and immediate threat to India's fiscal stability, as the region accounts for over 60% of India's crude oil and 40% of its LNG imports.

- **Supporting Evidence**: Recent cargo diversions around the Cape of Good Hope have increased freight costs for Indian exporters by 25-40% and added 10-15 days to transit times for critical Mediterranean and European routes.
- **Cascading Risks for India**: The most acute risk is 'Fuel Inflation' cascading into general commodity prices, potentially forcing the RBI to maintain higher interest rates for longer, thereby dampening domestic consumption. Scarcity of LPG in the retail market could become a significant social concern if shipping disruptions extend beyond 6 months.
- **Suggested Actions**: 
  1. Mandate a 90-day strategic reserve for all major Oil Marketing Companies (OMCs) to buffer against sudden maritime blockades.
  2. Implement the 'Sagarmanthan' naval escort protocol for Indian-flagged vessels in the Gulf of Aden.
  3. Expedite the India-Middle East-Europe Economic Corridor (IMEC) to create land-sea hybrid alternatives to traditional bottlenecks.
- **Confidence**: High, given the rising maritime insurance premiums for Indian ocean-bound vessels.""",
        "sources": [
            {"text": "Red Sea shipping rates hit decade high as regional tensions escalate.", "score": 0.96, "metadata": {"title": "Shipping Watch 2026", "source": "Bloomberg Energy", "url": "https://www.bloomberg.com/energy"}},
            {"text": "Ministry of External Affairs issues advisory on maritime security in the Gulf of Aden.", "score": 0.94, "metadata": {"title": "Maritime Alert", "source": "MEA India", "url": "https://www.mea.gov.in"}}
        ],
        "graph_data": {
            "nodes": [
                {"id": "India", "type": "Country"},
                {"id": "Middle East", "type": "Region"},
                {"id": "Red Sea", "type": "Region"},
                {"id": "Oil & Gas", "type": "Indicator"},
                {"id": "IMEC", "type": "Policy"},
                {"id": "Inflation", "type": "Indicator"}
            ],
            "links": [
                {"source": "Middle East", "target": "Oil & Gas", "relationship": "PRODUCES", "confidence": 0.99},
                {"source": "India", "target": "Middle East", "relationship": "DEPENDS_ON", "confidence": 0.95},
                {"source": "Red Sea", "target": "India", "relationship": "AFFECTS", "confidence": 0.9},
                {"source": "Oil & Gas", "target": "Inflation", "relationship": "INFLUENCES", "confidence": 0.85},
                {"source": "India", "target": "IMEC", "relationship": "PROMOTES", "confidence": 0.8}
            ]
        },
        "confidence": "high"
    },
    "supply_chain": {
        "query": "Supply chain resilience and the Atmanirbhar Bharat initiative 2026",
        "answer": """**Key Insight (Indian Perspective)**: Supply chain resilience is no longer just an economic goal but a national security priority. India is transitioning from 'Just-in-Time' to 'Just-in-Case' logistics, anchored by the National Logistics Policy and PLI schemes.

- **Supporting Evidence**: Domestic value addition in electronics manufacturing has risen from 15% in 2021 to 35% in 2026, driven by local PCB assembly and camera module manufacturing.
- **Cascading Risks for India**: Continued reliance on China for active pharmaceutical ingredients (APIs) and rare earth elements remains a major vulnerability. Any bilateral friction could lead to a 'medicine shadow' where life-saving drug production in India hits a standstill.
- **Suggested Actions**: 
  1. Aggressively fund the 'API Cluster Development' to achieve 70% self-reliance in critical pharmaceutical inputs by 2028.
  2. Implement a blockchain-based 'Critical Supply Watch' to track the origin of every component in the defense and aerospace supply chains.
  3. Strengthen the quadrilateral supply chain initiative with Australia and Japan to secure rare earth processing nodes.
- **Confidence**: Medium-High, depending on the speed of infrastructure execution under Gati Shakti.""",
        "sources": [
            {"text": "National Logistics Policy reduces overall cost of moving goods by 4% in 3 years.", "score": 0.91, "metadata": {"title": "Economic Survey 2025-26", "source": "MoF India", "url": "https://www.indiabudget.gov.in"}},
            {"text": "Pharmaceutical exports from India hit record volumes despite API price volatility.", "score": 0.89, "metadata": {"title": "Pharma Weekly", "source": "Pharmexcil", "url": "https://www.pharmexcil.com"}}
        ],
        "graph_data": {
            "nodes": [
                {"id": "India", "type": "Country"},
                {"id": "China", "type": "Country"},
                {"id": "APIs", "type": "Indicator"},
                {"id": "PLI Scheme", "type": "Policy"},
                {"id": "Gati Shakti", "type": "Policy"}
            ],
            "links": [
                {"source": "India", "target": "APIs", "relationship": "DEPENDS_ON", "confidence": 0.9},
                {"source": "India", "target": "PLI Scheme", "relationship": "IMPLEMENTS", "confidence": 0.99},
                {"source": "India", "target": "Gati Shakti", "relationship": "PROMOTES", "confidence": 0.95},
                {"source": "China", "target": "APIs", "relationship": "PRODUCES", "confidence": 0.95},
                {"source": "APIs", "target": "India", "relationship": "AFFECTS", "confidence": 0.85}
            ]
        },
        "confidence": "high"
    },
    "energy": {
        "query": "Energy transition and critical mineral security for India's 2030 goals",
        "answer": """**Key Insight (Indian Perspective)**: India's energy transition is intrinsically tied to **Mineral Security**. To reach 500GW of non-fossil capacity by 2030, India must secure 'Lithium Corridors' with South America and Australia to prevent a new form of energy dependence.

- **Supporting Evidence**: The discovery of lithium reserves in Jammu & Kashmir and Rajasthan, while promising, requires massive investment in refining technology which India currently lacks, leading to continued reliance on Chinese refining.
- **Cascading Risks for India**: A shortage of critical minerals (Lithium, Cobalt, Nickel) could derail the FAME-III EV adoption goals, hurting India's commitment to the Paris Agreement and increasing urban pollution levels.
- **Suggested Actions**: 
  1. KABIL (Khanij Bidesh India Ltd) must finalize long-term acquisition deals for lithium blocks in the 'Lithium Triangle' (Argentina, Bolivia, Chile).
  2. Launch a 'National Refining Mission' to build high-purity chemical plants for battery-grade materials.
  3. Incentivize circular economy practices for EV battery recycling to recover 15-20% of domestic mineral demand by 2030.
- **Confidence**: Medium, as global mineral prices remain highly volatile and subject to cartelization.""",
        "sources": [
            {"text": "Lithium exploration in Reasi block shows high-grade potential for domestic battery supply.", "score": 0.97, "metadata": {"title": "Geological Survey Report", "source": "GSI India", "url": "https://www.gsi.gov.in"}},
            {"text": "Global mineral demand for green tech expected to quadruple by 2035.", "score": 0.9, "metadata": {"title": "World Energy Outlook", "source": "IEA", "url": "https://www.iea.org"}}
        ],
        "graph_data": {
            "nodes": [
                {"id": "India", "type": "Country"},
                {"id": "Lithium", "type": "Technology"},
                {"id": "EVs", "type": "Technology"},
                {"id": "KABIL", "type": "Organization"},
                {"id": "Australia", "type": "Country"}
            ],
            "links": [
                {"source": "Lithium", "target": "EVs", "relationship": "AFFECTS", "confidence": 0.95},
                {"source": "India", "target": "KABIL", "relationship": "FUNDS", "confidence": 0.9},
                {"source": "KABIL", "target": "Australia", "relationship": "PARTNERS_WITH", "confidence": 0.8},
                {"source": "India", "target": "Lithium", "relationship": "SEARCHES_FOR", "confidence": 0.95},
                {"source": "EVs", "target": "India", "relationship": "INFLUENCES", "confidence": 0.85}
            ]
        },
        "confidence": "medium"
    }
}
