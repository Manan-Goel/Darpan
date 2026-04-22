import { Loader2, Globe, Cpu, TrendingUp, Landmark, Shield, Rocket } from 'lucide-react';

interface BufferingAnimationProps {
  keyword?: string;
}

const keywordIcons: Record<string, any> = {
  'global conflict': Globe,
  'tech': Cpu,
  'economics': TrendingUp,
  'finance': Landmark,
  'defence': Shield,
  'start up': Rocket,
};

export default function BufferingAnimation({ keyword = '' }: BufferingAnimationProps) {
  const Icon = keywordIcons[keyword.toLowerCase()] || Loader2;

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center bg-gray-900/40 backdrop-blur-md animate-in fade-in duration-500">
      <div className="relative p-8 sm:p-12 bg-white/10 backdrop-blur-2xl rounded-[2.5rem] border border-white/20 shadow-2xl flex flex-col items-center text-center max-w-sm mx-4">
        {/* Animated Background Glow */}
        <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/20 to-violet-500/20 rounded-[2.5rem] blur-3xl -z-10 animate-pulse"></div>

        <div className="relative">
          {/* Outer Rotating Ring */}
          <div className="w-24 h-24 sm:w-32 sm:h-32 rounded-full border-4 border-white/10 border-t-indigo-500 animate-spin transition-all"></div>
          
          {/* Inner Pulsing Icon */}
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="p-4 bg-white/10 rounded-full backdrop-blur-xl border border-white/20 animate-pulse">
              <Icon className="w-8 h-8 sm:w-10 sm:h-10 text-white" />
            </div>
          </div>
        </div>

        <div className="mt-8 space-y-3">
          <h3 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
            Synthesizing Intelligence
          </h3>
          <p className="text-indigo-100/70 text-sm sm:text-base font-medium max-w-[240px]">
            {keyword ? `Parsing global vectors for "${keyword}"...` : 'Analyzing strategic knowledge nodes...'}
          </p>
        </div>

        {/* Progress Dots */}
        <div className="mt-8 flex gap-2">
          {[...Array(3)].map((_, i) => (
            <div 
              key={i} 
              className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce" 
              style={{ animationDelay: `${i * 0.15}s` }}
            ></div>
          ))}
        </div>

        {/* Status Text (Sequential) */}
        <div className="mt-6 h-4 overflow-hidden">
          <p className="text-[10px] sm:text-xs font-mono text-indigo-300 uppercase tracking-widest animate-[slide-up_5s_infinite]">
            <span className="block h-4">Accessing Global Ontology...</span>
            <span className="block h-4">Traversing Neo4j Graph...</span>
            <span className="block h-4">Retrieving Vector Embeddings...</span>
            <span className="block h-4">Synthesizing Strategic Intelligence...</span>
            <span className="block h-4">Finalizing Decision Nodes...</span>
          </p>
        </div>
      </div>

      <style>{`
        @keyframes slide-up {
          0%, 15% { transform: translateY(0); }
          20%, 35% { transform: translateY(-1rem); }
          40%, 55% { transform: translateY(-2rem); }
          60%, 75% { transform: translateY(-3rem); }
          80%, 95% { transform: translateY(-4rem); }
          100% { transform: translateY(0); }
        }
      `}</style>
    </div>
  );
}
