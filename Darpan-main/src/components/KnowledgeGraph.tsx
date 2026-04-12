import { ZoomIn, ZoomOut, Focus, Download } from 'lucide-react';

// Custom animations for the Knowledge Graph
const GraphStyles = () => (
  <style>{`
    @keyframes float {
      0%, 100% { transform: translate(-50%, -50%) translateY(0); }
      50% { transform: translate(-50%, -50%) translateY(-10px); }
    }
    @keyframes float-reverse {
      0%, 100% { transform: translate(-50%, -50%) translateY(0); }
      50% { transform: translate(-50%, -50%) translateY(10px); }
    }
    @keyframes flow {
      from { stroke-dashoffset: 20; }
      to { stroke-dashoffset: 0; }
    }
    @keyframes popIn {
      from { transform: translate(-50%, -50%) scale(0); opacity: 0; }
      to { transform: translate(-50%, -50%) scale(1); opacity: 1; }
    }
    @keyframes pulse-glow {
      0%, 100% { opacity: 0.4; filter: blur(2px); }
      50% { opacity: 0.8; filter: blur(4px); }
    }
    .node-animate-float {
      animation: float 6s ease-in-out infinite;
    }
    .node-animate-float-reverse {
      animation: float-reverse 7s ease-in-out infinite;
    }
    .node-animate-pop {
      animation: popIn 0.5s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
    }
    .edge-animate-flow {
      animation: flow 2s linear infinite;
    }
    .bg-grid-pattern {
      background-image: radial-gradient(circle at 1px 1px, rgba(99, 102, 241, 0.1) 1px, transparent 0);
      background-size: 20px 20px;
    }
  `}</style>
);

interface RawNode {
  id: string;
  type?: string;
}

interface RawLink {
  source: string;
  target: string;
  relationship?: string;
  confidence?: number;
}

interface KnowledgeGraphProps {
  focusMode?: boolean;
  focusTarget?: 'dashboard' | 'statistics' | 'sources' | 'knowledge-graph';
  graphData?: {
    nodes: RawNode[];
    links: RawLink[];
  };
  sampleType?: 'trade' | 'defense';
}

interface RenderNode extends RawNode {
  label: string;
  x: number;
  y: number;
  size: 'large' | 'medium' | 'small';
  color: string;
}

export default function KnowledgeGraph({
  focusMode = false,
  focusTarget = 'knowledge-graph',
  graphData,
  sampleType = 'trade',
}: KnowledgeGraphProps) {
  return (
    <>
      <GraphStyles />
      <KnowledgeGraphContent 
        focusMode={focusMode} 
        focusTarget={focusTarget} 
        graphData={graphData} 
        sampleType={sampleType}
      />
    </>
  );
}

function KnowledgeGraphContent({
  focusMode = false,
  focusTarget = 'knowledge-graph',
  graphData,
  sampleType = 'trade',
}: KnowledgeGraphProps) {

  // 🔧 Normalize IDs (CRITICAL FIX)
  const normalize = (val: string) => String(val).trim().toLowerCase();

  const typeColorMap: Record<string, string> = {
    country: 'indigo',
    organization: 'violet',
    person: 'cyan',
    event: 'indigo',
    technology: 'cyan',
    entity: 'indigo'
  };

  const getSizeClass = (size: string) => {
    switch (size) {
      case 'large': return 'w-16 h-16 sm:w-24 sm:h-24';
      case 'medium': return 'w-12 h-12 sm:w-16 sm:h-16';
      default: return 'w-12 h-12 sm:w-16 sm:h-16';
    }
  };

  const getColorClass = (color: string) => {
    switch (color) {
      case 'indigo': return 'from-indigo-500 to-indigo-600 border-indigo-300';
      case 'violet': return 'from-violet-500 to-violet-600 border-violet-300';
      case 'cyan': return 'from-cyan-500 to-cyan-600 border-cyan-300';
      default: return 'from-indigo-500 to-indigo-600 border-indigo-300';
    }
  };

  const getDynamicNodes = (): RenderNode[] => {
    // 🌍 HARDCODED DEMO DATA: Trade & Economics
    const demoNodes1: RawNode[] = [
      { id: 'World Trade Org', type: 'Organization' },
      { id: 'United States', type: 'Country' },
      { id: 'China', type: 'Country' },
      { id: 'European Union', type: 'Organization' },
      { id: 'Semiconductors', type: 'Technology' },
      { id: 'Supply Chains', type: 'Entity' },
      { id: 'Digital Currency', type: 'Technology' },
      { id: 'Bilateral Trade', type: 'Event' },
      { id: 'Trade Regulations', type: 'Event' }
    ];

    // 🛡️ HARDCODED DEMO DATA: Defense & Geopolitics
    const demoNodes2: RawNode[] = [
      { id: 'NATO', type: 'Organization' },
      { id: 'Russia', type: 'Country' },
      { id: 'Ukraine', type: 'Country' },
      { id: 'Arctic Council', type: 'Organization' },
      { id: 'Intelligence Sharing', type: 'Technology' },
      { id: 'Defense Spending', type: 'Event' },
      { id: 'Missile Systems', type: 'Technology' },
      { id: 'Baltic States', type: 'Country' },
      { id: 'Energy Security', type: 'Entity' },
      { id: 'Naval Deployments', type: 'Event' }
    ];

    const demoNodes = (sampleType === 'defense') ? demoNodes2 : demoNodes1;

    const displayNodes = (!graphData || !graphData.nodes || graphData.nodes.length === 0) 
      ? demoNodes 
      : graphData.nodes;

    return displayNodes.map((node, i) => {
      // Center the first node (Global Economy)
      if (i === 0) {
        return {
          ...node,
          label: node.id,
          x: 50,
          y: 50,
          size: 'large',
          color: typeColorMap[node.type?.toLowerCase() || 'entity'] || 'indigo',
        };
      }

      // Distribute others in two concentric circles for better visual density
      const isInnerCircle = i <= 5;
      const totalInCircle = isInnerCircle ? 5 : (displayNodes.length - 6);
      const angle = (2 * Math.PI * (i - (isInnerCircle ? 1 : 6))) / totalInCircle;
      const radius = isInnerCircle ? 25 : 40;

      return {
        ...node,
        label: node.id,
        x: 50 + radius * Math.cos(angle),
        y: 50 + radius * Math.sin(angle),
        size: isInnerCircle ? 'medium' : 'small',
        color: typeColorMap[node.type?.toLowerCase() || 'entity'] || 'indigo',
      };
    });
  };

  const nodes = getDynamicNodes();

  // 🔧 Build lookup map (CRITICAL FIX)
  const nodeMap = new Map(
    nodes.map(n => [normalize(n.id), n])
  );

  const connections = (() => {
    // 🌍 HARDCODED DEMO LINKS: Trade & Economics
    const demoLinks1 = [
      { from: 'United States', to: 'China', relationship: 'Trade Partner' },
      { from: 'United States', to: 'European Union', relationship: 'Strategic Ally' },
      { from: 'China', to: 'Semiconductors', relationship: 'Major Producer' },
      { from: 'United States', to: 'Semiconductors', relationship: 'Key Market' },
      { from: 'World Trade Org', to: 'Trade Regulations', relationship: 'Enforces' },
      { from: 'Supply Chains', to: 'Bilateral Trade', relationship: 'Supports' },
      { from: 'Digital Currency', to: 'Bilateral Trade', relationship: 'Next-Gen' },
      { from: 'World Trade Org', to: 'United States', relationship: 'Member' },
      { from: 'China', to: 'Bilateral Trade', relationship: 'Engages In' },
      { from: 'European Union', to: 'Bilateral Trade', relationship: 'Engages In' }
    ];

    // 🛡️ HARDCODED DEMO LINKS: Defense & Geopolitics
    const demoLinks2 = [
      { from: 'Russia', to: 'Ukraine', relationship: 'Conflict' },
      { from: 'NATO', to: 'Ukraine', relationship: 'Security Assistance' },
      { from: 'NATO', to: 'Baltic States', relationship: 'Collective Defense' },
      { from: 'Arctic Council', to: 'Naval Deployments', relationship: 'Monitoring' },
      { from: 'Intelligence Sharing', to: 'NATO', relationship: 'Strategic Asset' },
      { from: 'Missile Systems', to: 'Defense Spending', relationship: 'Cost Factor' },
      { from: 'Energy Security', to: 'Russia', relationship: 'Leverage' },
      { from: 'Energy Security', to: 'Baltic States', relationship: 'Strategic Risk' },
      { from: 'Naval Deployments', to: 'NATO', relationship: 'Projection' },
      { from: 'Missile Systems', to: 'Russia', relationship: 'Capability' }
    ];

    const demoLinks = (sampleType === 'defense') ? demoLinks2 : demoLinks1;

    if (!graphData || !graphData.links || graphData.links.length === 0) {
      return demoLinks.map(link => ({
        from: link.from,
        to: link.to,
        relationship: link.relationship
      }));
    }

    return graphData.links
      .map(link => {
        const from = nodeMap.get(normalize(link.source));
        const to = nodeMap.get(normalize(link.target));

        // 🔴 Drop invalid edges safely
        if (!from || !to) return null;

        return {
          from: from.id,
          to: to.id,
          relationship: link.relationship || '',
        };
      })
      .filter(Boolean) as {
        from: string;
        to: string;
        relationship: string;
      }[];
  })();

  return (
    <div id="knowledge-graph-section" className="max-w-screen-2xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8">
      <div
        className={`bg-gradient-to-br from-gray-50 to-white border rounded-3xl shadow-2xl overflow-hidden transition-all duration-300 ${focusMode
          ? focusTarget === 'knowledge-graph'
            ? 'opacity-100 border-indigo-400 ring-4 ring-indigo-200/70 scale-[1.01]'
            : 'opacity-30 grayscale blur-[1px]'
          : 'border-gray-200/50'
          }`}
      >
        {/* HEADER */}
        <div className="p-6 border-b border-gray-200/50 flex items-center justify-between">
          <div>
            <h3 className="text-xl sm:text-2xl font-bold text-gray-900">Knowledge Graph</h3>
            <p className="text-sm text-gray-600 mt-1">
              {graphData && graphData.nodes && graphData.nodes.length > 0
                ? `Showing ${nodes.length} entities and ${connections.length} relations`
                : (sampleType === 'defense') 
                  ? 'Defense & Geopolitics Analysis (Sample)' 
                  : 'Trade & Economics Analysis (Sample)'}
            </p>
          </div>
        </div>

        {/* GRAPH AREA */}
        <div className="relative h-96 sm:h-[500px] overflow-hidden bg-gradient-to-br from-indigo-50/20 to-violet-50/20">

          {/* EMPTY STATE */}
          {nodes.length === 0 && graphData && (
            <div className="absolute inset-0 flex items-center justify-center text-gray-400 text-sm italic">
              No matching knowledge graph entities found for this query
            </div>
          )}

          {/* EDGES */}
          <svg className="absolute inset-0 w-full h-full z-[1]">
            {connections.map((conn, index) => {
              const from = nodes.find(n => n.id === conn.from);
              const to = nodes.find(n => n.id === conn.to);
              if (!from || !to) return null;

              const midX = (from.x + to.x) / 2;
              const midY = (from.y + to.y) / 2;

              return (
                <g key={index}>
                  {/* Outer Glow Line */}
                  <line
                    x1={`${from.x}%`}
                    y1={`${from.y}%`}
                    x2={`${to.x}%`}
                    y2={`${to.y}%`}
                    stroke="url(#gradient)"
                    strokeWidth="4"
                    opacity="0.2"
                    className="blur-sm"
                  />
                  {/* Flowing Dash Line */}
                  <line
                    x1={`${from.x}%`}
                    y1={`${from.y}%`}
                    x2={`${to.x}%`}
                    y2={`${to.y}%`}
                    stroke="url(#gradient)"
                    strokeWidth="2"
                    opacity="0.6"
                    strokeDasharray="10,5"
                    className="edge-animate-flow"
                  />
                  {conn.relationship && (
                    <g transform={`translate(0, -14)`}>
                      <rect
                        x={`${midX - 4}%`}
                        y={`${midY - 2}%`}
                        width="8%"
                        height="4%"
                        fill="white"
                        fillOpacity="0.8"
                        rx="4"
                        className="pointer-events-none"
                      />
                      <text
                        x={`${midX}%`}
                        y={`${midY}%`}
                        textAnchor="middle"
                        className="text-[10px] fill-indigo-700 font-bold pointer-events-none select-none tracking-wider uppercase"
                      >
                        {conn.relationship}
                      </text>
                    </g>
                  )}
                </g>
              );
            })}
            <defs>
              <linearGradient id="gradient">
                <stop offset="0%" stopColor="#6366f1" />
                <stop offset="50%" stopColor="#8b5cf6" />
                <stop offset="100%" stopColor="#06b6d4" />
              </linearGradient>
            </defs>
          </svg>

          {/* NODES */}
          {nodes.map((node, i) => (
            <div
              key={node.id}
              className={`absolute z-[2] transition-all hover:scale-110 cursor-pointer node-animate-pop ${
                i % 2 === 0 ? 'node-animate-float' : 'node-animate-float-reverse'
              }`}
              style={{ 
                left: `${node.x}%`, 
                top: `${node.y}%`,
                animationDelay: `${i * 0.1}s` 
              }}
            >
              <div
                className={`${getSizeClass(node.size)} bg-gradient-to-br ${getColorClass(node.color)} border-2 rounded-full flex items-center justify-center shadow-2xl relative group overflow-hidden ring-4 ring-white/20`}
              >
                {/* Internal Glow Pulse */}
                <div className="absolute inset-0 bg-white/20 animate-pulse rounded-full"></div>
                
                <span className="text-white text-[9px] sm:text-[11px] font-extrabold text-center px-2 break-all relative z-10 drop-shadow-lg tracking-tight uppercase">
                  {node.label}
                </span>

                {/* Hover Shine Effect */}
                <div className="absolute inset-0 opacity-0 group-hover:opacity-100 bg-gradient-to-tr from-transparent via-white/40 to-transparent translate-x-[-100%] group-hover:translate-x-[100%] transition-transform duration-700 ease-in-out"></div>
                
                {/* Type Badge on Hover */}
                <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 flex items-center justify-center transition-opacity">
                   <div className="text-[7px] text-white font-mono uppercase bg-white/20 px-1 backdrop-blur-md rounded">
                      {node.type || 'entity'}
                   </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}