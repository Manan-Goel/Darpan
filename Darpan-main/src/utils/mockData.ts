export interface SearchResult {
  query: string;
  answer: string;
  sources: { text: string; score: number }[];
  graph_data: {
    nodes: { id: string; type: string }[];
    links: { source: string; target: string; relationship: string; confidence: number }[];
  };
  confidence: string;
}

export const MOCK_DATA: Record<string, SearchResult> = {
  'global conflict': {
    query: 'Global conflict analysis',
    answer: `### **Headline: Escalating Multipolar Tensions and the Indo-Pacific Pivot**

- **Key Insight (Indian Perspective)**: The shift from unipolarity to aggressive multipolarity, particularly in the Indo-Pacific and Eastern Europe, forces India into a "Strategic Autonomy 2.0" stance. India must balance its "Quad" commitments with its traditional non-aligned heritage while securing its northern borders against opportunistic escalations.

- **Supporting Evidence**: Deployment of 50,000+ additional troops in the LAC, increased naval patrols in the Malacca Strait, and tracking of 15+ "shadow fleet" tankers bypassing conventional trade routes.

- **Cascading Risks for India**: 
  1. **Energy Shock**: Continued Red Sea disruptions could lead to a 15-20% spike in LPG/petrol prices in Mumbai and Delhi within 30 days.
  2. **Supply Chain Paralysis**: Vital semiconductor and medical precursor imports from the West may be diverted, delaying "Make in India" initiatives in the electronics sector.
  3. **Border Security**: Preoccupation of Western powers in Europe may embolden regional adversaries to initiate cross-border skirmishes.

- **Strategic Prediction & Solutions**:
  - **Prediction**: Conflict in the Middle East will stabilize into a "simmering proxy state," while Arctic trade routes will become a new area of competition by 2026.
  - **Solution**: India should accelerate its "Deep Ocean Mission" for resource security and finalize long-term LNG contracts with Qatar and Russia to bypass volatile shipping lanes.

- **Confidence**: High, based on historical correlations between Suez Canal traffic and Indian domestic inflation indices.`,
    sources: [
      { text: 'Darpan Strategic Defense Review 2024', score: 0.95 },
      { text: 'Global Conflict Monitor - LAC Update', score: 0.88 }
    ],
    graph_data: {
      nodes: [
        { id: 'India Strategy', type: 'Entity' },
        { id: 'Indo-Pacific', type: 'Region' },
        { id: 'Red Sea', type: 'Region' },
        { id: 'Energy Inflation', type: 'Event' },
        { id: 'Quad Pacts', type: 'Organization' },
        { id: 'Strategic Autonomy', type: 'Trend' }
      ],
      links: [
        { source: 'India Strategy', target: 'Strategic Autonomy', relationship: 'Core Doctrine', confidence: 0.98 },
        { source: 'Indo-Pacific', target: 'India Strategy', relationship: 'Primary Theater', confidence: 0.95 },
        { source: 'Red Sea', target: 'Energy Inflation', relationship: 'Direct Cause', confidence: 0.92 },
        { source: 'Quad Pacts', target: 'Indo-Pacific', relationship: 'Security Framework', confidence: 0.85 },
        { source: 'India Strategy', target: 'Energy Inflation', relationship: 'Mitigating', confidence: 0.9 }
      ]
    },
    confidence: 'High'
  },
  'tech': {
    query: 'Technology market trends',
    answer: `### **Headline: The Silicon Sovereignty and AI Arms Race**

- **Key Insight (Indian Perspective)**: India's position as the "Back-office of the World" is threatened by Generative AI automation. However, the "India Stack" (UPI, ONDC) provides a unique data foundation that could allow India to leapfrog in Sovereign AI development, provided domestic chip assembly (Vibrant Gujarat projects) succeeds.

- **Supporting Evidence**: 30% increase in AI-driven task automation in IT hubs (Bengaluru, Hyderabad) and the signing of three major MoUs for FAB construction by 2025.

- **Cascading Risks for India**:
  1. **Job Displacement**: Entry-level BPO and coding jobs could see a 40% reduction in requirements by Q4.
  2. **Deepfake Crisis**: Increasing use of hyper-realistic AI to manipulate local elections and social harmony within Indian states.
  3. **Data Neo-colonialism**: Dependence on US/Chinese LLMs for critical infrastructure logic.

- **Strategic Prediction & Solutions**:
  - **Prediction**: Sovereign "Indic LLMs" trained on local languages will become essential for government service delivery by 2026.
  - **Solution**: Mandate "Data Residency" for AI companies and incentivize domestic GPU clusters via the "AI Mission India" budget allocations.

- **Confidence**: Medium-High, as the velocity of AI evolution currently outpaces regulatory framework drafting.`,
    sources: [
      { text: 'Tech Horizons - India AI Stack Report', score: 0.92 },
      { text: 'Ministry of Electronics & IT (MeitY) Annual Review', score: 0.85 }
    ],
    graph_data: {
      nodes: [
        { id: 'India AI Stack', type: 'Technology' },
        { id: 'Sovereign AI', type: 'Trend' },
        { id: 'Silicon Sovereignty', type: 'Entity' },
        { id: 'Indic LLMs', type: 'Technology' },
        { id: 'Data Residency', type: 'Entity' },
        { id: 'GPU Clusters', type: 'Technology' }
      ],
      links: [
        { source: 'India AI Stack', target: 'Sovereign AI', relationship: 'Foundation', confidence: 0.99 },
        { source: 'Sovereign AI', target: 'Indic LLMs', relationship: 'Product', confidence: 0.95 },
        { source: 'Silicon Sovereignty', target: 'GPU Clusters', relationship: 'Physical Requirement', confidence: 0.9 },
        { source: 'Data Residency', target: 'Sovereign AI', relationship: 'Policy Anchor', confidence: 0.8 },
        { source: 'Indic LLMs', target: 'India AI Stack', relationship: 'Integrates With', confidence: 0.85 }
      ]
    },
    confidence: 'High'
  },
  'economics': {
    query: 'Global economic outlook',
    answer: `### **Headline: The Great Reshoring and India’s Manufacturing Window**

- **Key Insight (Indian Perspective)**: As global firms adopt "China + 1" strategies, India faces a critical 3-5 year window to become the primary alternative. The success of PLI (Production Linked Incentive) schemes determines whether India hits its $5 trillion GDP target by 2027.

- **Supporting Evidence**: FDI inflows in manufacturing increased by 22% YoY, and Export-Import bank data shows a surge in precision engineering exports to the EU.

- **Cascading Risks for India**:
  1. **Exchange Rate Volatility**: Forced US Fed rate hikes may lead to a weaker Rupee, increasing the cost of technical machinery imports.
  2. **Resource Scarcity**: Competition for critical minerals (Lithium, Cobalt) for the EV transition may bottleneck green energy targets.
  3. **Logistics Lag**: Current port turnaround times remain 15% slower than the global average, threatening just-in-time manufacturing.

- **Strategic Prediction & Solutions**:
  - **Prediction**: Global trade will fragment into "Trust-based blocs," where India will play the role of the "Bridge Economy" between the Global South and the West.
  - **Solution**: Accelerate the PM Gati Shakti National Master Plan for integrated infrastructure and sign bilateral Critical Mineral Pacts with Australia and Chile.

- **Confidence**: Medium, contingent on global interest rate stability and political continuity.`,
    sources: [
      { text: 'Darpan Economic Intelligence - PLI Review', score: 0.97 },
      { text: 'World Bank Trade Corridor Analysis', score: 0.91 }
    ],
    graph_data: {
      nodes: [
        { id: 'India GDP Target', type: 'Event' },
        { id: 'PLI Schemes', type: 'Entity' },
        { id: 'China + 1 Strategy', type: 'Trend' },
        { id: 'Bridge Economy', type: 'Trend' },
        { id: 'Gati Shakti', type: 'Technology' },
        { id: 'Critical Minerals', type: 'Entity' }
      ],
      links: [
        { source: 'India GDP Target', target: 'PLI Schemes', relationship: 'Dependent On', confidence: 0.95 },
        { source: 'China + 1 Strategy', target: 'India GDP Target', relationship: 'Opportunity', confidence: 0.92 },
        { source: 'Gati Shakti', target: 'Bridge Economy', relationship: 'Infrastructure Base', confidence: 0.88 },
        { source: 'Critical Minerals', target: 'India GDP Target', relationship: 'Input Constraint', confidence: 0.8 },
        { source: 'PLI Schemes', target: 'China + 1 Strategy', relationship: 'Attractor', confidence: 0.9 }
      ]
    },
    confidence: 'Medium-High'
  },
  'finance': {
    query: 'Financial sector analysis',
    answer: `### **Headline: UPI Globalization and the Financial Inclusion 2.0**

- **Key Insight (Indian Perspective)**: The internationalization of the Rupee and the export of the Indian Digital Public Infrastructure (DPI) are the dual pillars of India's rising financial clout. This reduces dollar dependency for trade settlement with strategic partners (UAE, Singapore, France).

- **Supporting Evidence**: UPI transaction volumes surpassed 10 billion per month, and the GIFT City (IFSC) saw a 40% increase in dollar-denominated asset management.

- **Cascading Risks for India**:
  1. **Cyber-financial Warfare**: Increasing sophisticated state-sponsored attacks on the Indian banking switch and UPI rails.
  2. **Regulatory Arbitrage**: Rapid rise of unregulated fintech lenders leading to potential household debt bubbles in Tier 2/3 cities.
  3. **Capital Flight**: If domestic interest rates don't track global trends, venture capital outflows from the Indian startup ecosystem could accelerate.

- **Strategic Prediction & Solutions**:
  - **Prediction**: By 2025, 15+ countries will have partially integrated with the UPI network for cross-border remittances.
  - **Solution**: Establish a dedicated "Cyber-Security Command" for the NPCI and implement stricter "Outcome-based Regulation" for digital lending platforms.

- **Confidence**: High, given the current momentum of DPI adoption and RBI's proactive stance.`,
    sources: [
      { text: 'RBI Financial Stability Report', score: 0.94 },
      { text: 'Darpan Fintech Monitor - DPI Export', score: 0.87 }
    ],
    graph_data: {
      nodes: [
        { id: 'UPI Globalization', type: 'Trend' },
        { id: 'DPI Export', type: 'Trend' },
        { id: 'Rupee Internationalization', type: 'Entity' },
        { id: 'GIFT City', type: 'Region' },
        { id: 'Cyber-Financial Security', type: 'Technology' },
        { id: 'Fintech Regulation', type: 'Entity' }
      ],
      links: [
        { source: 'UPI Globalization', target: 'DPI Export', relationship: 'Core Component', confidence: 0.95 },
        { source: 'Rupee Internationalization', target: 'GIFT City', relationship: 'Supported By', confidence: 0.9 },
        { source: 'Cyber-Financial Security', target: 'UPI Globalization', relationship: 'Protects', confidence: 0.92 },
        { source: 'Fintech Regulation', target: 'UPI Globalization', relationship: 'Governance Framework', confidence: 0.85 },
        { source: 'DPI Export', target: 'Rupee Internationalization', relationship: 'Drives', confidence: 0.9 }
      ]
    },
    confidence: 'High'
  },
  'defence': {
    query: 'Defense and security intelligence',
    answer: `### **Headline: Aatmanirbhar Bharat in Advanced Combat Systems**

- **Key Insight (Indian Perspective)**: India's move from a "Buyer's Navy/Air Force" to a "Builder's Force" is reaching maturity. The induction of indigenous aircraft carriers and progress on the AMCA (Advanced Medium Combat Aircraft) are vital to countering two-front regional threats.

- **Supporting Evidence**: Defense exports reached a record ₹16,000 Cr, and indigenous content in recent procurement surpassed 60%.

- **Cascading Risks for India**:
  1. **Obsolescence Gap**: Delay in engine technology MoUs could leave the IAF with a squadron shortage by 2028.
  2. **Drone Saturation**: Increased utilization of commercial-grade drones for smuggling and recce along the western border.
  3. **Space Vulnerability**: Reliance on a limited number of communication satellites for C4ISR (Command, Control, Communications, Computers, Intelligence, Surveillance, and Reconnaissance).

- **Strategic Prediction & Solutions**:
  - **Prediction**: Swarm drone technology and directed-energy weapons will become the primary focus of border defense by 2027.
  - **Solution**: Fast-track the GE-414 engine co-production deal and incentivize domestic "Defence Space" startups for rapid satellite constellation launch (iDEX projects).

- **Confidence**: Very High, based on confirmed defense procurement timelines and geopolitical necessity.`,
    sources: [
      { text: 'MOD Annual Report - Aatmanirbhar Review', score: 0.96 },
      { text: 'Darpan Strategic Defense - Two-Front Analysis', score: 0.89 }
    ],
    graph_data: {
      nodes: [
        { id: 'Defense Exports', type: 'Event' },
        { id: 'Indigenous AMCA', type: 'Technology' },
        { id: 'Drone Saturation', type: 'Trend' },
        { id: 'Aatmanirbhar Defense', type: 'Trend' },
        { id: 'C4ISR Space', type: 'Technology' },
        { id: 'Engine MoUs', type: 'Entity' }
      ],
      links: [
        { source: 'Aatmanirbhar Defense', target: 'Indigenous AMCA', relationship: 'Flagship Project', confidence: 0.95 },
        { source: 'Defense Exports', target: 'Aatmanirbhar Defense', relationship: 'Economic Driver', confidence: 0.92 },
        { source: 'Drone Saturation', target: 'C4ISR Space', relationship: 'Monitoring Focus', confidence: 0.98 },
        { source: 'Engine MoUs', target: 'Indigenous AMCA', relationship: 'Critical Path', confidence: 0.85 },
        { source: 'Aatmanirbhar Defense', target: 'Defense Exports', relationship: 'Enables', confidence: 0.95 }
      ]
    },
    confidence: 'Very High'
  },
  'start up': {
    query: 'Startup ecosystem analysis',
    answer: `### **Headline: The DeepTech Pivot and Sustainable Startup Growth**

- **Key Insight (Indian Perspective)**: After the "valuation era," Indian startups are now focusing on "real problems" in AgriTech, HealthTech, and CleanTech. This aligns with India's Net Zero targets and the need for agricultural productivity gains to support a large population.

- **Supporting Evidence**: 45% increase in funding towards DeepTech and ClimateTech sectors, and the rise of "Cockroach startups" (resilient and profitable) in Tier 2 cities.

- **Cascading Risks for India**:
  1. **Talent Drain to West**: Indian AI talent being aggressively headhunted by Silicon Valley, leading to a domestic skill gap for "India AI Mission."
  2. **Funding Drought in Consumption**: Continued low VC interest in B2C e-commerce could lead to mass layoffs in the delivery and logistics gig economy.
  3. **Regulatory Friction**: Slow patent filing processes and lack of specialized IP courts bottlenecking deeptech commercialization.

- **Strategic Prediction & Solutions**:
  - **Prediction**: India will produce its first "Decacorn" in the ClimateTech sector by 2026.
  - **Solution**: Establish a national "DeepTech Fund of Funds" and streamline the "Startup India" tax benefit process for research-intensive small firms.

- **Confidence**: Medium, as startup success is highly sensitive to global liquidity and interest rate environments.`,
    sources: [
      { text: 'Venture Pulse - India Q1 Report', score: 0.90 },
      { text: 'Darpan Startup Intel - DeepTech Review', score: 0.86 }
    ],
    graph_data: {
      nodes: [
        { id: 'DeepTech Pivot', type: 'Trend' },
        { id: 'ClimateTech Decacorn', type: 'Event' },
        { id: 'India AI Mission', type: 'Entity' },
        { id: 'Talent Drain', type: 'Trend' },
        { id: 'Startup India', type: 'Organization' },
        { id: 'DeepTech Fund', type: 'Entity' }
      ],
      links: [
        { source: 'DeepTech Pivot', target: 'India AI Mission', relationship: 'Talent Base', confidence: 0.99 },
        { source: 'ClimateTech Decacorn', target: 'DeepTech Pivot', relationship: 'High-Value Example', confidence: 0.9 },
        { source: 'Startup India', target: 'DeepTech Fund', relationship: 'Facilitates', confidence: 0.95 },
        { source: 'DeepTech Pivot', target: 'Talent Drain', relationship: 'At Risk From', confidence: 0.85 },
        { source: 'India AI Mission', target: 'Startup India', relationship: 'Policy Alignment', confidence: 0.88 }
      ]
    },
    confidence: 'Medium'
  },
  'default': {
    query: 'General intelligence query',
    answer: `### **Headline: Global Strategic Overview**

- **Key Insight (Indian Perspective)**: I am currently monitoring global geopolitical and economic vectors. The overarching theme is the "Transition to Resiliency" where India must protect its domestic stability from global volatility.

- **Cascading Risks for India**: General market and supply chain fluctuations.

- **Strategic Prediction & Solutions**: Continuous monitoring is required to provide actionable insights.

- **Confidence**: Medium.`,
    sources: [
      { text: 'Darpan Internal Knowledge Base', score: 1.0 }
    ],
    graph_data: {
      nodes: [
        { id: 'Darpan', type: 'Organization' },
        { id: 'Intelligence', type: 'Entity' },
        { id: 'Data Streams', type: 'Technology' },
        { id: 'User Query', type: 'Event' }
      ],
      links: [
        { source: 'Darpan', target: 'Intelligence', relationship: 'Provides', confidence: 1.0 },
        { source: 'Darpan', target: 'Data Streams', relationship: 'Monitors', confidence: 1.0 },
        { source: 'Intelligence', target: 'User Query', relationship: 'Analyzes', confidence: 1.0 }
      ]
    },
    confidence: 'Medium'
  }
};
