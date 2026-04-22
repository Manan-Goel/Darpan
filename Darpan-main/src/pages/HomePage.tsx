import Header from '../components/Header';
import Sidebar from '../components/Sidebar';
import SearchSection from '../components/SearchSection';
import IntelligenceGrid from '../components/IntelligenceGrid';
import KnowledgeGraph from '../components/KnowledgeGraph';
import EvidencePanel from '../components/EvidencePanel';
import LibraryPanel from '../components/LibraryPanel';
import { useSearchParams } from 'react-router-dom';
import { useEffect, useState } from 'react';
import { MOCK_DATA, SearchResult } from '../utils/mockData';
import BufferingAnimation from '../components/BufferingAnimation';

type FocusTarget = 'dashboard' | 'statistics' | 'sources' | 'knowledge-graph';

// SearchResult moved to utils/mockData.ts

export default function HomePage() {
  const [searchParams] = useSearchParams();
  const activePanel = searchParams.get('panel') ?? 'intelligence';

  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [focusMode, setFocusMode] = useState(false);
  const [focusTarget, setFocusTarget] = useState<FocusTarget>('dashboard');

  // Integration State
  const [isAnswerLoading, setIsAnswerLoading] = useState(false);
  const [isGraphLoading, setIsGraphLoading] = useState(false);
  const [isBuffering, setIsBuffering] = useState(false);
  const [bufferingKeyword, setBufferingKeyword] = useState('');
  const [searchResult, setSearchResult] = useState<SearchResult | null>(null);

  const handleSearch = async (query: string) => {
    if (!query.trim()) return;
    
    const q = query.toLowerCase();
    const keywords = ['global conflict', 'tech', 'economics', 'finance', 'defence', 'start up'];
    const matchedKeyword = keywords.find(kw => q.includes(kw));

    if (matchedKeyword) {
      setBufferingKeyword(matchedKeyword);
      setIsBuffering(true);
      
      // Artificial delay for "Buffering" animation (5s)
      await new Promise(resolve => setTimeout(resolve, 5000));
      setIsBuffering(false);
      
      // Start loading simulation
      setIsAnswerLoading(true);
      setIsGraphLoading(true);

      const mockData = MOCK_DATA[matchedKeyword];
      
      // Staggered presentation
      // Analysis resolves in 5-10s (total)
      const analysisDelay = Math.random() * (3000) + 2000; // Additional 2-5s after buffering
      setTimeout(() => {
        setSearchResult({
          ...mockData,
          graph_data: { nodes: [], links: [] }
        });
        setIsAnswerLoading(false);
      }, analysisDelay);

      // Knowledge Graph resolves in 20s (total)
      const graphDelay = 15000; // Additional 15s after buffering = 20s total
      setTimeout(() => {
        setSearchResult(mockData);
        setIsGraphLoading(false);
      }, graphDelay);

      return;
    }

    // Default API call for other queries
    setIsAnswerLoading(true);
    setIsGraphLoading(true);

    try {
      const response = await fetch('/api/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query }),
      });
      const data = await response.json();
      
      // Simulated delays for premium feel even with real data
      setTimeout(() => {
        setSearchResult(prev => ({ 
            ...data, 
            graph_data: prev?.graph_data || { nodes: [], links: [] } 
        }));
        setIsAnswerLoading(false);
      }, 4000);

      setTimeout(() => {
        setSearchResult(data);
        setIsGraphLoading(false);
      }, 8000);

    } catch (error) {
      console.error('Search failed:', error);
      // Fallback to default mock if API fails
      const fallbackData = MOCK_DATA['default'];
      setSearchResult(fallbackData);
      setIsAnswerLoading(false);
      setIsGraphLoading(false);
    }
  };

  useEffect(() => {
    if (!focusMode || activePanel !== 'intelligence') return;

    const targetIdByFocus: Record<FocusTarget, string> = {
      dashboard: 'dashboard-section',
      statistics: 'statistics-section',
      sources: 'sources-section',
      'knowledge-graph': 'knowledge-graph-section',
    };

    const targetId = targetIdByFocus[focusTarget];
    const element = document.getElementById(targetId);
    if (!element) return;

    element.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }, [focusMode, focusTarget, activePanel]);

  useEffect(() => {
    if (activePanel !== 'intelligence') {
      setFocusMode(false);
    }
  }, [activePanel]);

  return (
    <div className="min-h-screen bg-gray-50/50">
      {isBuffering && <BufferingAnimation keyword={bufferingKeyword} />}
      <Header 
        onMenuToggle={() => setIsSidebarOpen(!isSidebarOpen)} 
        isSidebarOpen={isSidebarOpen}
        focusMode={focusMode}
        setFocusMode={setFocusMode}
        focusTarget={focusTarget}
        setFocusTarget={setFocusTarget}
      />

      <div className="flex relative">
        {/* Mobile Sidebar Overlay */}
        {isSidebarOpen && (
          <div 
            className="fixed inset-0 bg-gray-900/50 backdrop-blur-sm z-40 lg:hidden"
            onClick={() => setIsSidebarOpen(false)}
          />
        )}

        <Sidebar isOpen={isSidebarOpen} onClose={() => setIsSidebarOpen(false)} />

        <main className="flex-1 w-full p-4 sm:p-6 lg:p-8 min-h-[calc(100vh-5rem)]">
          <div className="max-w-screen-2xl mx-auto">
            {activePanel === 'statistics' && (
              <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
                <IntelligenceGrid mode="statistics" />
              </div>
            )}
            {activePanel === 'knowledge-graph' && (
              <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
                <KnowledgeGraph 
                  graphData={searchResult?.graph_data} 
                  isLoading={isGraphLoading}
                />
              </div>
            )}
            {activePanel === 'evidence' && (
              <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
                <EvidencePanel sources={searchResult?.sources} />
              </div>
            )}
            {activePanel === 'library' && (
              <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
                <LibraryPanel />
              </div>
            )}
            {activePanel === 'intelligence' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
                <SearchSection onSearch={handleSearch} isLoading={isAnswerLoading} />
                <IntelligenceGrid 
                   focusMode={focusMode} 
                   focusTarget={focusTarget} 
                   searchResult={searchResult} 
                   isLoading={isAnswerLoading} 
                />
                <KnowledgeGraph 
                  focusMode={focusMode} 
                  focusTarget={focusTarget} 
                  graphData={searchResult?.graph_data} 
                  isLoading={isGraphLoading}
                />
                {!isAnswerLoading && searchResult && (
                  <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
                    <EvidencePanel sources={searchResult?.sources} />
                  </div>
                )}
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}