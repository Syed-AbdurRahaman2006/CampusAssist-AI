function ModeSelector({ selectedMode, onModeChange, modelStatus }) {
  // Only disable once the backend explicitly reports generative_available=false.
  const generativeAvailable = modelStatus
    ? modelStatus.generative_available !== false
    : true;

  const modes = [
    {
      id: 'retrieval',
      name: 'Retrieval',
      subtitle: 'Campus FAQ',
      description: 'Exact answers from verified FAQs',
      icon: (
        <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
          <path d="M9 2a2 2 0 00-2 2v8a2 2 0 002 2h6a2 2 0 002-2V6.414A2 2 0 0016.414 5L14 2.586A2 2 0 0012.586 2H9z"/>
          <path d="M3 8a2 2 0 012-2v10h8a2 2 0 01-2 2H5a2 2 0 01-2-2V8z"/>
        </svg>
      ),
      color: 'blue',
    },
    {
      id: 'generative',
      name: 'Generative AI',
      subtitle: generativeAvailable ? 'SMU Fine-tuned' : 'Temporarily unavailable',
      description: generativeAvailable
        ? 'Conversational AI responses'
        : 'Generative AI is temporarily unavailable',
      icon: (
        <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
          <path d="M13 7H7v6h6V7z"/>
          <path fillRule="evenodd" d="M7 2a1 1 0 012 0v1h2V2a1 1 0 112 0v1h2a2 2 0 012 2v2h1a1 1 0 110 2h-1v2h1a1 1 0 110 2h-1v2a2 2 0 01-2 2h-2v1a1 1 0 11-2 0v-1H9v1a1 1 0 11-2 0v-1H5a2 2 0 01-2-2v-2H2a1 1 0 110-2h1V9H2a1 1 0 010-2h1V5a2 2 0 012-2h2V2zM5 5h10v10H5V5z" clipRule="evenodd" />
        </svg>
      ),
      color: 'purple',
      disabled: !generativeAvailable,
    },
    {
      id: 'compare',
      name: 'Compare Both',
      subtitle: generativeAvailable ? 'Side by Side' : 'Temporarily unavailable',
      description: generativeAvailable
        ? 'See both responses together'
        : 'Compare mode is temporarily unavailable',
      icon: (
        <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
          <path d="M3 6l3 1m0 0l-3 9a5.002 5.002 0 006.001 0M6 7l3 9M6 7l6-2m6 2l3-1m-3 1l-3 9a5.002 5.002 0 006.001 0M18 7l3 9m-3-9l-6-2m0-2v2m0 16V5m0 16H9m3 0h3" />
        </svg>
      ),
      color: 'indigo',
      disabled: !generativeAvailable,
    },
  ];

  const getButtonClasses = (mode) => {
    const isSelected = selectedMode === mode.id;
    const baseClasses = 'group relative flex flex-col items-center justify-center gap-2 px-5 py-4 rounded-2xl font-medium transition-all duration-300 min-w-[160px]';
    
    if (mode.disabled) {
      return `${baseClasses} bg-gray-100 text-gray-400 cursor-not-allowed opacity-60`;
    }
    
    if (isSelected) {
      if (mode.color === 'blue') {
        return `${baseClasses} bg-gradient-to-br from-blue-600 to-blue-700 text-white shadow-xl shadow-blue-200 scale-105 border-2 border-blue-400`;
      } else if (mode.color === 'purple') {
        return `${baseClasses} bg-gradient-to-br from-purple-600 to-purple-700 text-white shadow-xl shadow-purple-200 scale-105 border-2 border-purple-400`;
      } else if (mode.color === 'indigo') {
        return `${baseClasses} bg-gradient-to-br from-indigo-600 to-indigo-800 text-white shadow-xl shadow-indigo-200 scale-105 border-2 border-indigo-400`;
      }
    }
    
    return `${baseClasses} bg-white text-gray-700 border-2 border-gray-200 hover:border-${mode.color}-400 hover:shadow-lg hover:scale-105 hover:bg-${mode.color}-50`;
  };

  return (
    <div className="bg-gradient-to-r from-white via-gray-50 to-white border-b-2 border-gray-200 px-4 md:px-6 py-5 shadow-sm">
      <div className="max-w-4xl mx-auto">
        <div className="flex flex-wrap items-stretch justify-center gap-3 md:gap-4">
          {modes.map((mode) => (
            <button
              key={mode.id}
              onClick={() => !mode.disabled && onModeChange(mode.id)}
              disabled={mode.disabled}
              className={getButtonClasses(mode)}
              title={mode.description}
            >
              <div className={`${selectedMode === mode.id ? 'text-white' : 'text-' + mode.color + '-600'} transition-transform duration-300 ${selectedMode === mode.id ? 'scale-110' : 'group-hover:scale-110'}`}>
                {mode.icon}
              </div>
              <div className="text-center">
                <div className="font-bold text-sm md:text-base">{mode.name}</div>
                {mode.subtitle && (
                  <div className={`text-xs font-medium mt-1 ${selectedMode === mode.id ? 'text-white opacity-90' : 'text-gray-500'}`}>
                    {mode.subtitle}
                  </div>
                )}
              </div>
              {selectedMode === mode.id && (
                <div className="absolute -bottom-1 left-1/2 transform -translate-x-1/2 w-3 h-3 bg-white rotate-45 border-r-2 border-b-2 border-gray-200"></div>
              )}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

export default ModeSelector;
