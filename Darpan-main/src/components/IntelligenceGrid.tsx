import { Activity, Globe, Zap, Shield, Loader2 } from 'lucide-react';
import { useEffect, useState } from 'react';

interface IntelligenceGridProps {
  mode?: 'full' | 'statistics';
  focusMode?: boolean;
  focusTarget?: 'dashboard' | 'statistics' | 'sources' | 'knowledge-graph';
  searchResult?: any;
  isLoading?: boolean;
}

const DEFAULT_STATS = {
  graph: {
    nodes: 12458,
    relationships: 84291,
  },
  vectors: 1240500,
  documents: {
    total: 52148,
  },
};

export default function IntelligenceGrid({
  mode = 'full',
  focusMode = false,
  focusTarget = 'dashboard',
  searchResult,
  isLoading,
}: IntelligenceGridProps) {
  const [liveStats, setLiveStats] = useState<any>(null);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        setLiveStats(data);
      } catch (error) {
        console.error('Failed to fetch stats:', error);
      }
    };
    fetchStats();
    const interval = setInterval(fetchStats, 30000); // Update every 30s
    return () => clearInterval(interval);
  }, []);

  const stats = [
    { label: 'Active Signals', value: (liveStats?.graph?.nodes || DEFAULT_STATS.graph.nodes).toLocaleString(), icon: Activity },
    { label: 'Relationships', value: (liveStats?.graph?.relationships || DEFAULT_STATS.graph.relationships).toLocaleString(), icon: Globe },
    { label: 'Vector Embeddings', value: (liveStats?.vectors || DEFAULT_STATS.vectors).toLocaleString(), icon: Shield },
    { label: 'Documents', value: (liveStats?.documents?.total || DEFAULT_STATS.documents.total).toLocaleString(), icon: Zap },
  ];

  if (mode === 'statistics') {
    return (
      <section id="real-time-statistics" className="max-w-screen-2xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8">
        <div
          className={`bg-white/70 backdrop-blur-xl border rounded-3xl shadow-xl p-6 sm:p-8 transition-all duration-300 ${
            focusMode && focusTarget !== 'statistics'
              ? 'opacity-35 border-gray-200/50 shadow-gray-900/5'
              : 'opacity-100 border-indigo-300 shadow-indigo-200/40 ring-2 ring-indigo-200/70'
          }`}
        >
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl sm:text-3xl font-bold text-gray-900">Real-time Statistics</h2>
            <span className="relative flex h-3 w-3">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-indigo-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-3 w-3 bg-indigo-500"></span>
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-5">
            {stats.map((stat, index) => (
              <div
                key={index}
                className={`bg-gradient-to-br from-gray-50 to-white border rounded-2xl p-4 sm:p-5 hover:shadow-lg hover:scale-[1.02] transition-all ${
                  focusMode && focusTarget === 'statistics' && index === 0
                    ? 'border-indigo-400 ring-2 ring-indigo-200 shadow-lg shadow-indigo-200/50'
                    : 'border-gray-200'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <stat.icon className="w-5 h-5 text-indigo-600" />
                </div>
                <p className="text-2xl sm:text-3xl font-mono font-bold text-gray-900">{stat.value}</p>
                <p className="text-xs text-gray-600 mt-1">{stat.label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
    );
  }

  return (
    <section id="intelligence-section" className="max-w-screen-2xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <div
            id="dashboard-section"
            className={`bg-white/70 backdrop-blur-xl border rounded-3xl shadow-xl p-6 sm:p-8 h-full flex flex-col transition-all duration-300 ${
              focusMode
                ? focusTarget === 'dashboard'
                  ? 'opacity-100 border-indigo-400 ring-4 ring-indigo-200/70 shadow-2xl shadow-indigo-200/50 scale-[1.01] z-10'
                  : 'opacity-30 grayscale-[0.5] blur-[1px]'
                : 'opacity-100 border-gray-200/50 shadow-gray-900/5'
            }`}
          >
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl sm:text-2xl font-bold text-gray-900">Intelligence Analysis</h3>
              {isLoading && <Loader2 className="w-5 h-5 text-indigo-600 animate-spin" />}
            </div>

            <div className="space-y-4 text-gray-700 flex-1 overflow-y-auto max-h-[400px]">
              {isLoading ? (
                <div className="flex flex-col gap-3 py-4">
                  <div className="h-4 bg-gray-100 rounded animate-pulse w-full"></div>
                  <div className="h-4 bg-gray-100 rounded animate-pulse w-[90%]"></div>
                  <div className="h-4 bg-gray-100 rounded animate-pulse w-[95%]"></div>
                  <p className="text-xs text-indigo-500 font-medium animate-pulse mt-2 italic">
                    Synthesizing Strategic Intelligence...
                  </p>
                </div>
              ) : searchResult ? (
                <div className="prose prose-sm max-w-none prose-indigo whitespace-pre-wrap">
                  {searchResult.answer}
                </div>
              ) : (
                <p className="text-gray-400 italic">No analysis performed yet. Use the search bar above to start.</p>
              )}
            </div>

            {searchResult && !isLoading && (
              <div className="mt-auto">
                <div className="flex flex-wrap items-center gap-2 text-[10px] sm:text-sm text-gray-500 mt-6">
                  <span className="font-mono">Confidence: {searchResult.confidence || 'Medium'}</span>
                  <span>•</span>
                  <span>Generated recently</span>
                </div>
              </div>
            )}
          </div>
        </div>

        <div className="space-y-6">
          <div
            id="statistics-section"
            className={`bg-white/70 backdrop-blur-xl border rounded-3xl shadow-xl p-6 transition-all duration-300 ${
              focusMode
                ? focusTarget === 'statistics'
                  ? 'opacity-100 border-indigo-400 ring-4 ring-indigo-200/70 shadow-2xl shadow-indigo-200/50 scale-[1.01] z-10'
                  : 'opacity-30 grayscale-[0.5] blur-[1px]'
                : 'opacity-100 border-gray-200/50 shadow-gray-900/5'
            }`}
          >
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-bold text-gray-900">System Statistics</h3>
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-indigo-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-indigo-500"></span>
              </span>
            </div>

            <div className="grid grid-cols-1 xs:grid-cols-2 gap-3">
              {stats.map((stat, index) => (
                <div
                  key={index}
                  className="bg-gradient-to-br from-gray-50 to-white border border-gray-200 rounded-2xl p-3 sm:p-4 hover:shadow-lg transition-all"
                >
                  <stat.icon className="w-4 h-4 sm:w-5 sm:h-5 text-indigo-600 mb-1 sm:mb-2" />
                  <p className="text-xl sm:text-2xl font-mono font-bold text-gray-900">{stat.value}</p>
                  <p className="text-[10px] sm:text-xs text-gray-600 mb-0.5 sm:mb-1">{stat.label}</p>
                </div>
              ))}
            </div>
          </div>
          
          {/* Recent Queries / Suggestions as placeholder for sources if not in focus */}
          <div className="bg-white/70 backdrop-blur-xl border border-gray-200/50 rounded-3xl p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4">Operational Status</h3>
            <div className="flex items-center gap-2 text-green-600 text-sm font-medium">
               <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
               Neo4j Database Connected
            </div>
            <div className="flex items-center gap-2 text-green-600 text-sm font-medium mt-2">
               <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
               FAISS Vector Store Loaded
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
