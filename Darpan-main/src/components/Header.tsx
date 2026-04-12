import { Download, Database, Menu, X, BarChart3, Network, FileText, Brain, Focus, LogIn, LogOut, Library, BookmarkCheck } from 'lucide-react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { useState, useRef, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useLibrary } from '../contexts/LibraryContext';

interface HeaderProps {
  onMenuToggle?: () => void;
  isSidebarOpen?: boolean;
  focusMode?: boolean;
  setFocusMode?: (mode: boolean | ((prev: boolean) => boolean)) => void;
  focusTarget?: string;
  setFocusTarget?: (target: any) => void;
}

export default function Header({ 
  onMenuToggle, 
  isSidebarOpen,
  focusMode,
  setFocusMode,
  focusTarget,
  setFocusTarget
}: HeaderProps) {
  const [searchParams, setSearchParams] = useSearchParams();
  const activePanel = searchParams.get('panel') ?? 'intelligence';
  const { isAuthenticated, logout } = useAuth();
  const { addBookmark, isBookmarked, removeBookmark } = useLibrary();
  const navigate = useNavigate();

  const setPanel = (panel: string) => {
    if (!isAuthenticated) return;
    if (panel === 'intelligence') {
      setSearchParams({});
      return;
    }
    setSearchParams({ panel });
  };

  return (
    <header className="sticky top-0 z-[60] bg-white/70 backdrop-blur-xl border-b border-indigo-100/50 shadow-lg shadow-indigo-500/5">
      <div className="max-w-screen-2xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16 sm:h-20">
          <div className="flex items-center gap-2 sm:gap-3">
            {isAuthenticated && (
              <button 
                onClick={onMenuToggle}
                className="lg:hidden p-2 -ml-2 text-gray-600 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg transition-all"
              >
                {isSidebarOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
              </button>
            )}
            <div 
              onClick={() => {
                if (isAuthenticated) {
                  setPanel('intelligence');
                  if (setFocusMode) setFocusMode(false);
                }
              }}
              className={`flex items-center gap-2 sm:gap-3 ${isAuthenticated ? 'cursor-pointer' : ''}`}
            >
              <div className="w-8 h-8 sm:w-10 sm:h-10 bg-gradient-to-br from-indigo-500 to-violet-600 rounded-lg flex items-center justify-center transform rotate-45 transition-transform hover:scale-110">
                <div className="transform -rotate-45">
                  <Database className="w-4 h-4 sm:w-5 sm:h-5 text-white" />
                </div>
              </div>
              <div className="flex flex-col">
                <h1 className="text-lg sm:text-2xl font-bold bg-gradient-to-r from-indigo-600 to-violet-600 bg-clip-text text-transparent">
                  Darpan
                </h1>
                <p className="text-[10px] sm:text-xs text-gray-500 hidden xs:block">Global Intelligence Engine</p>
              </div>
            </div>
            {isAuthenticated && (
              <div className="ml-2 hidden md:flex items-center gap-2 px-3 py-1 bg-green-50 border border-green-200 rounded-full">
                <span className="relative flex h-2 w-2">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
                </span>
                <span className="text-xs font-medium text-green-700">Live</span>
              </div>
            )}
          </div>

          {isAuthenticated && (
            <nav className="hidden lg:flex items-center gap-1 bg-gray-50/50 p-1 rounded-xl border border-gray-100">
              {activePanel === 'intelligence' && setFocusMode && (
                <div className="relative group/focus">
                  <button 
                    onClick={() => setFocusMode(prev => !prev)}
                    className={`px-4 py-2 text-sm font-medium rounded-lg transition-all flex items-center gap-2 ${
                      focusMode 
                        ? 'text-white bg-gradient-to-r from-indigo-600 to-violet-600 shadow-md shadow-indigo-500/30' 
                        : 'text-gray-600 hover:text-indigo-600 hover:bg-white/50'
                    }`}
                  >
                    <Focus className="w-4 h-4" />
                    Focus Mode
                  </button>

                  {focusMode && setFocusTarget && (
                    <div className="absolute top-full left-0 pt-2 w-56 opacity-0 group-hover/focus:opacity-100 pointer-events-none group-hover/focus:pointer-events-auto transition-all z-50 transform origin-top scale-95 group-hover/focus:scale-100">
                      <div className="bg-white border border-gray-200 rounded-xl shadow-2xl py-2">
                        <div className="px-3 py-1 mb-1 border-b border-gray-100">
                          <p className="text-[10px] font-bold text-gray-400 uppercase tracking-wider">Navigate to</p>
                        </div>
                        <button
                          onClick={() => setFocusTarget('dashboard')}
                          className={`w-full px-4 py-2 text-xs font-semibold text-left transition-all hover:bg-indigo-50 flex items-center justify-between ${
                            focusTarget === 'dashboard' ? 'text-indigo-600 bg-indigo-50/50' : 'text-gray-600'
                          }`}
                        >
                          <span>Dashboard</span>
                          {focusTarget === 'dashboard' && <div className="w-1.5 h-1.5 bg-indigo-600 rounded-full" />}
                        </button>
                        <button
                          onClick={() => setFocusTarget('statistics')}
                          className={`w-full px-4 py-2 text-xs font-semibold text-left transition-all hover:bg-indigo-50 flex items-center justify-between ${
                            focusTarget === 'statistics' ? 'text-indigo-600 bg-indigo-50/50' : 'text-gray-600'
                          }`}
                        >
                          <span>Real-time Statistics</span>
                          {focusTarget === 'statistics' && <div className="w-1.5 h-1.5 bg-indigo-600 rounded-full" />}
                        </button>
                        <button
                          onClick={() => setFocusTarget('sources')}
                          className={`w-full px-4 py-2 text-xs font-semibold text-left transition-all hover:bg-indigo-50 flex items-center justify-between ${
                            focusTarget === 'sources' ? 'text-indigo-600 bg-indigo-50/50' : 'text-gray-600'
                          }`}
                        >
                          <span>Sources</span>
                          {focusTarget === 'sources' && <div className="w-1.5 h-1.5 bg-indigo-600 rounded-full" />}
                        </button>
                        <button
                          onClick={() => setFocusTarget('knowledge-graph')}
                          className={`w-full px-4 py-2 text-xs font-semibold text-left transition-all hover:bg-indigo-50 flex items-center justify-between ${
                            focusTarget === 'knowledge-graph' ? 'text-indigo-600 bg-indigo-50/50' : 'text-gray-600'
                          }`}
                        >
                          <span>Knowledge Graph</span>
                          {focusTarget === 'knowledge-graph' && <div className="w-1.5 h-1.5 bg-indigo-600 rounded-full" />}
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              )}
              <button 
                onClick={() => setPanel('intelligence')}
                className={`px-4 py-2 text-sm font-medium rounded-lg transition-all flex items-center gap-2 ${
                  activePanel === 'intelligence' && !focusMode
                    ? 'text-indigo-600 bg-white shadow-sm border border-indigo-100' 
                    : 'text-gray-600 hover:text-indigo-600 hover:bg-white/50'
                }`}
              >
                <Brain className="w-4 h-4" />
                Intelligence
              </button>
              <button 
                onClick={() => setPanel('knowledge-graph')}
                className={`px-4 py-2 text-sm font-medium rounded-lg transition-all flex items-center gap-2 ${
                  activePanel === 'knowledge-graph' 
                    ? 'text-indigo-600 bg-white shadow-sm border border-indigo-100' 
                    : 'text-gray-600 hover:text-indigo-600 hover:bg-white/50'
                }`}
              >
                <Network className="w-4 h-4" />
                Knowledge Graph
              </button>
              <button 
                onClick={() => setPanel('evidence')}
                className={`px-4 py-2 text-sm font-medium rounded-lg transition-all flex items-center gap-2 ${
                  activePanel === 'evidence' 
                    ? 'text-indigo-600 bg-white shadow-sm border border-indigo-100' 
                    : 'text-gray-600 hover:text-indigo-600 hover:bg-white/50'
                }`}
              >
                <FileText className="w-4 h-4" />
                Supporting Evidence
              </button>
              <button 
                onClick={() => setPanel('statistics')}
                className={`px-4 py-2 text-sm font-medium rounded-lg transition-all flex items-center gap-2 ${
                  activePanel === 'statistics' 
                    ? 'text-indigo-600 bg-white shadow-sm border border-indigo-100' 
                    : 'text-gray-600 hover:text-indigo-600 hover:bg-white/50'
                }`}
              >
                <BarChart3 className="w-4 h-4" />
                Statistics
              </button>
              <button 
                onClick={() => setPanel('library')}
                className={`px-4 py-2 text-sm font-medium rounded-lg transition-all flex items-center gap-2 ${
                  activePanel === 'library' 
                    ? 'text-indigo-600 bg-white shadow-sm border border-indigo-100' 
                    : 'text-gray-600 hover:text-indigo-600 hover:bg-white/50'
                }`}
              >
                <Library className="w-4 h-4" />
                Library
              </button>
            </nav>
          )}

          <div className="flex items-center gap-2 sm:gap-3">
            {isAuthenticated && (
              <div className="relative group">
                <button 
                  onClick={() => {
                    const id = 'report-main-download';
                    if (isBookmarked(id)) {
                      removeBookmark(id);
                    } else {
                      addBookmark({
                        id,
                        type: 'report',
                        title: 'Intelligence Report: Global Markets Outlook',
                        data: { generatedAt: new Date().toISOString() }
                      });
                    }
                  }}
                  title="dowload report"
                  className="p-2 sm:px-4 sm:py-2 text-gray-600 hover:text-indigo-600 hover:bg-gray-50 rounded-lg transition-all"
                >
                  {isBookmarked('report-main-download') ? (
                    <BookmarkCheck className="w-5 h-5 text-indigo-600" />
                  ) : (
                    <Download className="w-5 h-5" />
                  )}
                </button>
                <div className="absolute top-full mt-2 left-1/2 -translate-x-1/2 px-2 py-1 bg-gray-900 text-white text-[10px] font-medium rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none z-[60]">
                  {isBookmarked('report-main-download') ? 'Saved to Library' : 'dowload report'}
                </div>
              </div>
            )}
            {isAuthenticated ? (
              <button 
                onClick={() => {
                  logout();
                  navigate('/login');
                }}
                className="px-3 sm:px-6 py-2 bg-gradient-to-r from-red-600 to-rose-600 text-white text-sm font-medium rounded-lg hover:shadow-lg hover:shadow-rose-500/50 transition-all transform hover:scale-105 flex items-center gap-2"
              >
                <LogOut className="w-4 h-4" />
                <span className="hidden sm:inline">Logout</span>
              </button>
            ) : (
              <button 
                onClick={() => navigate('/login')}
                className="px-3 sm:px-6 py-2 bg-gradient-to-r from-indigo-600 to-violet-600 text-white text-sm font-medium rounded-lg hover:shadow-lg hover:shadow-indigo-500/50 transition-all transform hover:scale-105 flex items-center gap-2"
              >
                <LogIn className="w-4 h-4" />
                <span className="hidden sm:inline">Login</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </header>
  );
}
