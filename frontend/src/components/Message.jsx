function Message({ message }) {
  if (message.role === 'user') {
    return (
      <div className="flex justify-end mb-6">
        <div className="flex gap-3 max-w-[80%]">
          <div className="bg-blue-600 text-white rounded-2xl px-5 py-3 shadow-md">
            <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>
            <div className="flex items-center gap-2 mt-2">
              <span className="text-xs text-blue-100">
                You • {new Date(message.timestamp).toLocaleTimeString('en-US', { 
                  hour: '2-digit', 
                  minute: '2-digit' 
                })}
              </span>
            </div>
          </div>
          <div className="flex-shrink-0 w-10 h-10 rounded-full bg-gray-700 flex items-center justify-center">
            <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd" />
            </svg>
          </div>
        </div>
      </div>
    );
  }

  // Error message
  if (message.error) {
    return (
      <div className="flex justify-start mb-6">
        <div className="flex gap-3 max-w-[80%]">
          <div className="flex-shrink-0 w-10 h-10 rounded-full bg-red-500 flex items-center justify-center">
            <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
            </svg>
          </div>
          <div className="bg-red-50 border-2 border-red-200 rounded-2xl px-5 py-4">
            <p className="text-sm text-red-800 leading-relaxed whitespace-pre-wrap">{message.content}</p>
          </div>
        </div>
      </div>
    );
  }

  // Assistant messages - handle different modes
  if (message.mode === 'retrieval') {
    return <RetrievalMessage data={message.data} />;
  } else if (message.mode === 'generative') {
    return <GenerativeMessage data={message.data} />;
  } else if (message.mode === 'compare') {
    return <CompareMessage data={message.data} />;
  } else if (message.mode === 'rag') {
    return <RagMessage data={message.data} />;
  }

  return null;
}

function RetrievalMessage({ data }) {
  return (
    <div className="flex justify-start mb-6">
      <div className="flex gap-3 max-w-[90%]">
        <div className="flex-shrink-0 w-10 h-10 rounded-full bg-blue-500 flex items-center justify-center">
          <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
            <path d="M10.394 2.08a1 1 0 00-.788 0l-7 3a1 1 0 000 1.84L5.25 8.051a.999.999 0 01.356-.257l4-1.714a1 1 0 11.788 1.838L7.667 9.088l1.94.831a1 1 0 00.787 0l7-3a1 1 0 000-1.838l-7-3z"/>
          </svg>
        </div>
        <div className="flex-1">
          <div className="bg-white border-2 border-gray-200 rounded-2xl px-5 py-4 shadow-sm">
            <div className="flex items-center gap-2 mb-3">
              <span className="px-3 py-1 bg-green-100 text-green-700 text-xs font-semibold rounded-full border border-green-200">
                ✓ Verified Campus Info
              </span>
            </div>
            <p className="text-gray-800 leading-relaxed mb-4">{data.answer}</p>
            
            <div className="flex flex-wrap items-center gap-4 pt-3 border-t border-gray-200 text-sm">
              <div className="flex items-center gap-2">
                <svg className="w-4 h-4 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M6.267 3.455a3.066 3.066 0 001.745-.723 3.066 3.066 0 013.976 0 3.066 3.066 0 001.745.723 3.066 3.066 0 012.812 2.812c.051.643.304 1.254.723 1.745a3.066 3.066 0 010 3.976 3.066 3.066 0 00-.723 1.745 3.066 3.066 0 01-2.812 2.812 3.066 3.066 0 00-1.745.723 3.066 3.066 0 01-3.976 0 3.066 3.066 0 00-1.745-.723 3.066 3.066 0 01-2.812-2.812 3.066 3.066 0 00-.723-1.745 3.066 3.066 0 010-3.976 3.066 3.066 0 00.723-1.745 3.066 3.066 0 012.812-2.812zm7.44 5.252a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                </svg>
                <span className="font-medium text-green-700">Confidence: {(data.confidence * 100).toFixed(1)}%</span>
              </div>
              <div className="flex items-center gap-2 text-gray-500">
                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
                </svg>
                <span>Response time: {data.response_time_ms || 0}ms</span>
              </div>
              {data.matched_faq && (
                <div className="flex items-center gap-2 text-gray-500">
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z"/>
                    <path fillRule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm3 4a1 1 0 000 2h.01a1 1 0 100-2H7zm3 0a1 1 0 000 2h3a1 1 0 100-2h-3zm-3 4a1 1 0 100 2h.01a1 1 0 100-2H7zm3 0a1 1 0 100 2h3a1 1 0 100-2h-3z" clipRule="evenodd" />
                  </svg>
                  <span>Source: Campus Library FAQ (data.json)</span>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function GenerativeMessage({ data }) {
  return (
    <div className="flex justify-start mb-6">
      <div className="flex gap-3 max-w-[90%]">
        <div className="flex-shrink-0 w-10 h-10 rounded-full bg-purple-500 flex items-center justify-center">
          <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
            <path d="M13 7H7v6h6V7z"/>
            <path fillRule="evenodd" d="M7 2a1 1 0 012 0v1h2V2a1 1 0 112 0v1h2a2 2 0 012 2v2h1a1 1 0 110 2h-1v2h1a1 1 0 110 2h-1v2a2 2 0 01-2 2h-2v1a1 1 0 11-2 0v-1H9v1a1 1 0 11-2 0v-1H5a2 2 0 01-2-2v-2H2a1 1 0 110-2h1V9H2a1 1 0 010-2h1V5a2 2 0 012-2h2V2zM5 5h10v10H5V5z" clipRule="evenodd" />
          </svg>
        </div>
        <div className="flex-1">
          <div className="bg-gradient-to-br from-purple-50 to-white border-2 border-purple-200 rounded-2xl px-5 py-4 shadow-sm">
            <div className="flex items-center gap-2 mb-3">
              <span className="px-3 py-1 bg-purple-100 text-purple-700 text-xs font-semibold rounded-full border border-purple-200">
                Experimental — Fine-tuned on SMU FAQ
              </span>
            </div>
            <p className="text-gray-800 leading-relaxed mb-4">{data.answer}</p>
            
            <div className="space-y-2 pt-3 border-t border-purple-200 text-sm">
              <div className="flex flex-wrap items-center gap-4">
                <div className="flex items-center gap-2 text-gray-700">
                  <svg className="w-4 h-4 text-purple-600" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M13 7H7v6h6V7z"/>
                    <path fillRule="evenodd" d="M7 2a1 1 0 012 0v1h2V2a1 1 0 112 0v1h2a2 2 0 012 2v2h1a1 1 0 110 2h-1v2h1a1 1 0 110 2h-1v2a2 2 0 01-2 2h-2v1a1 1 0 11-2 0v-1H9v1a1 1 0 11-2 0v-1H5a2 2 0 01-2-2v-2H2a1 1 0 110-2h1V9H2a1 1 0 010-2h1V5a2 2 0 012-2h2V2zM5 5h10v10H5V5z" clipRule="evenodd" />
                  </svg>
                  <span><strong>Model:</strong> {data.model_name || 'DialoGPT-small (LoRA)'}</span>
                </div>
                <div className="flex items-center gap-2 text-gray-700">
                  <svg className="w-4 h-4 text-purple-600" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M9 2a2 2 0 00-2 2v8a2 2 0 002 2h6a2 2 0 002-2V6.414A2 2 0 0016.414 5L14 2.586A2 2 0 0012.586 2H9z"/>
                    <path d="M3 8a2 2 0 012-2v10h8a2 2 0 01-2 2H5a2 2 0 01-2-2V8z"/>
                  </svg>
                  <span><strong>Trained on:</strong> SMU University FAQ (Saint Mary's University, Canada)</span>
                </div>
              </div>
              <div className="flex items-center gap-2 text-gray-500">
                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
                </svg>
                <span>Response time: {data.response_time_ms || 0}ms</span>
              </div>
              {data.disclaimer && (
                <div className="flex items-start gap-2 mt-3 p-3 bg-purple-50 border border-purple-200 rounded-lg">
                  <svg className="w-5 h-5 text-purple-600 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
                  </svg>
                  <p className="text-xs text-purple-800 leading-relaxed italic">{data.disclaimer}</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function RagMessage({ data }) {
  const isRetrieved = data.source === 'retrieved' || data.source === 'retrieval_fallback';
  const isFallback = data.source === 'fallback';

  return (
    <div className="flex justify-start mb-6">
      <div className="flex gap-3 max-w-[90%]">
        <div className="flex-shrink-0 w-10 h-10 rounded-full bg-emerald-500 flex items-center justify-center">
          <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
            <path d="M11 3a1 1 0 10-2 0v1a1 1 0 102 0V3zM15.657 5.757a1 1 0 00-1.414-1.414l-.707.707a1 1 0 001.414 1.414l.707-.707zM18 10a1 1 0 01-1 1h-1a1 1 0 110-2h1a1 1 0 011 1zM5.05 6.464A1 1 0 106.464 5.05l-.707-.707a1 1 0 00-1.414 1.414l.707.707zM5 10a1 1 0 01-1 1H3a1 1 0 110-2h1a1 1 0 011 1zM8 16v-1h4v1a2 2 0 11-4 0zM12 14c.015-.34.208-.646.477-.859a4 4 0 10-4.954 0c.27.213.462.519.476.859h4.002z"/>
          </svg>
        </div>
        <div className="flex-1">
          <div className="bg-gradient-to-br from-emerald-50 to-white border-2 border-emerald-200 rounded-2xl px-5 py-4 shadow-sm">
            <div className="flex items-center gap-2 mb-3">
              <span className={`px-3 py-1 text-xs font-semibold rounded-full border ${
                isFallback
                  ? 'bg-yellow-100 text-yellow-700 border-yellow-200'
                  : isRetrieved
                  ? 'bg-green-100 text-green-700 border-green-200'
                  : 'bg-emerald-100 text-emerald-700 border-emerald-200'
              }`}>
                {isFallback ? '⚠ No Match Found' : isRetrieved ? '✓ Verified Campus Info (RAG)' : '⚡ AI-Enhanced Answer (RAG)'}
              </span>
            </div>
            <p className="text-gray-800 leading-relaxed mb-4">{data.answer}</p>
            
            <div className="space-y-2 pt-3 border-t border-emerald-200 text-sm">
              <div className="flex flex-wrap items-center gap-4">
                {data.retrieval_confidence != null && (
                  <div className="flex items-center gap-2">
                    <svg className="w-4 h-4 text-emerald-600" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M6.267 3.455a3.066 3.066 0 001.745-.723 3.066 3.066 0 013.976 0 3.066 3.066 0 001.745.723 3.066 3.066 0 012.812 2.812c.051.643.304 1.254.723 1.745a3.066 3.066 0 010 3.976 3.066 3.066 0 00-.723 1.745 3.066 3.066 0 01-2.812 2.812 3.066 3.066 0 00-1.745.723 3.066 3.066 0 01-3.976 0 3.066 3.066 0 00-1.745-.723 3.066 3.066 0 01-2.812-2.812 3.066 3.066 0 00-.723-1.745 3.066 3.066 0 010-3.976 3.066 3.066 0 00.723-1.745 3.066 3.066 0 012.812-2.812zm7.44 5.252a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    </svg>
                    <span className="font-medium text-emerald-700">Confidence: {(data.retrieval_confidence * 100).toFixed(1)}%</span>
                  </div>
                )}
                <div className="flex items-center gap-2 text-gray-500">
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
                  </svg>
                  <span>Response time: {data.response_time_ms || 0}ms</span>
                </div>
              </div>
              {data.retrieved_faq_question && (
                <div className="flex items-start gap-2 text-gray-600 mt-1">
                  <svg className="w-4 h-4 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z"/>
                    <path fillRule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm3 4a1 1 0 000 2h.01a1 1 0 100-2H7zm3 0a1 1 0 000 2h3a1 1 0 100-2h-3zm-3 4a1 1 0 100 2h.01a1 1 0 100-2H7zm3 0a1 1 0 100 2h3a1 1 0 100-2h-3z" clipRule="evenodd" />
                  </svg>
                  <span><strong>Matched FAQ:</strong> {data.retrieved_faq_question}</span>
                </div>
              )}
              <div className="flex items-start gap-2 mt-2 p-3 bg-emerald-50 border border-emerald-200 rounded-lg">
                <svg className="w-5 h-5 text-emerald-600 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
                </svg>
                <p className="text-xs text-emerald-800 leading-relaxed italic">
                  {isRetrieved
                    ? 'This answer is sourced directly from the campus FAQ knowledge base.'
                    : isFallback
                    ? 'No matching FAQ was found. Please contact your campus helpdesk for assistance.'
                    : 'This answer was generated using retrieved FAQ context. Verify important details with campus staff.'}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function CompareMessage({ data }) {
  const hasRetrieval = data.retrieval_result !== null;
  const hasGenerative = data.generative_result !== null;

  return (
    <div className="mb-6">
      <div className="flex justify-start mb-3">
        <div className="flex gap-3">
          <div className="flex-shrink-0 w-10 h-10 rounded-full bg-indigo-500 flex items-center justify-center">
            <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 20 20">
              <path d="M3 6l3 1m0 0l-3 9a5.002 5.002 0 006.001 0M6 7l3 9M6 7l6-2m6 2l3-1m-3 1l-3 9a5.002 5.002 0 006.001 0M18 7l3 9m-3-9l-6-2m0-2v2m0 16V5m0 16H9m3 0h3" />
            </svg>
          </div>
          <div className="bg-indigo-50 border-2 border-indigo-200 rounded-xl px-4 py-2">
            <p className="text-sm font-semibold text-indigo-900">Here are the responses from both models:</p>
          </div>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-4 ml-13">
        {/* Retrieval Result */}
        {hasRetrieval ? (
          <div className="bg-green-50 border-2 border-green-200 rounded-2xl p-5 shadow-sm">
            <div className="flex items-center gap-2 mb-3">
              <svg className="w-5 h-5 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                <path d="M9 2a2 2 0 00-2 2v8a2 2 0 002 2h6a2 2 0 002-2V6.414A2 2 0 0016.414 5L14 2.586A2 2 0 0012.586 2H9z"/>
              </svg>
              <h3 className="font-bold text-green-900">Retrieval-Based Response</h3>
            </div>
            <div className="flex items-center gap-2 mb-3">
              <span className="px-2 py-1 bg-green-100 text-green-700 text-xs font-semibold rounded border border-green-300">
                ✓ Verified Campus Info
              </span>
            </div>
            <p className="text-gray-800 leading-relaxed mb-3">{data.retrieval_result.answer}</p>
            <div className="space-y-1 pt-3 border-t border-green-200 text-xs">
              <div className="flex items-center gap-2 text-gray-700">
                <svg className="w-3 h-3 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M6.267 3.455a3.066 3.066 0 001.745-.723 3.066 3.066 0 013.976 0 3.066 3.066 0 001.745.723 3.066 3.066 0 012.812 2.812c.051.643.304 1.254.723 1.745a3.066 3.066 0 010 3.976 3.066 3.066 0 00-.723 1.745 3.066 3.066 0 01-2.812 2.812 3.066 3.066 0 00-1.745.723 3.066 3.066 0 01-3.976 0 3.066 3.066 0 00-1.745-.723 3.066 3.066 0 01-2.812-2.812 3.066 3.066 0 00-.723-1.745 3.066 3.066 0 010-3.976 3.066 3.066 0 00.723-1.745 3.066 3.066 0 012.812-2.812zm7.44 5.252a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                </svg>
                <span><strong>Confidence:</strong> {(data.retrieval_result.confidence * 100).toFixed(0)}%</span>
              </div>
              <div className="flex items-center gap-2 text-gray-600">
                <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
                </svg>
                <span><strong>Response time:</strong> {data.retrieval_result.response_time_ms || 0}ms</span>
              </div>
              <div className="flex items-center gap-2 text-gray-600">
                <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z"/>
                  <path fillRule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm3 4a1 1 0 000 2h.01a1 1 0 100-2H7zm3 0a1 1 0 000 2h3a1 1 0 100-2h-3zm-3 4a1 1 0 100 2h.01a1 1 0 100-2H7zm3 0a1 1 0 100 2h3a1 1 0 100-2h-3z" clipRule="evenodd" />
                </svg>
                <span><strong>Source:</strong> Campus Library FAQ (data.json)</span>
              </div>
            </div>
          </div>
        ) : (
          <div className="bg-gray-100 border-2 border-gray-300 rounded-2xl p-5 text-center">
            <p className="text-gray-500">Retrieval not available</p>
          </div>
        )}

        {/* Generative Result */}
        {hasGenerative ? (
          <div className="bg-purple-50 border-2 border-purple-200 rounded-2xl p-5 shadow-sm">
            <div className="flex items-center gap-2 mb-3">
              <svg className="w-5 h-5 text-purple-600" fill="currentColor" viewBox="0 0 20 20">
                <path d="M13 7H7v6h6V7z"/>
                <path fillRule="evenodd" d="M7 2a1 1 0 012 0v1h2V2a1 1 0 112 0v1h2a2 2 0 012 2v2h1a1 1 0 110 2h-1v2h1a1 1 0 110 2h-1v2a2 2 0 01-2 2h-2v1a1 1 0 11-2 0v-1H9v1a1 1 0 11-2 0v-1H5a2 2 0 01-2-2v-2H2a1 1 0 110-2h1V9H2a1 1 0 010-2h1V5a2 2 0 012-2h2V2zM5 5h10v10H5V5z" clipRule="evenodd" />
              </svg>
              <h3 className="font-bold text-purple-900">Fine-Tuned Generative Response</h3>
            </div>
            <div className="flex items-center gap-2 mb-3">
              <span className="px-2 py-1 bg-purple-100 text-purple-700 text-xs font-semibold rounded border border-purple-300">
                Experimental — SMU FAQ
              </span>
            </div>
            <p className="text-gray-800 leading-relaxed mb-3">{data.generative_result.answer}</p>
            <div className="space-y-1 pt-3 border-t border-purple-200 text-xs">
              <div className="flex items-center gap-2 text-gray-700">
                <svg className="w-3 h-3 text-purple-600" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M13 7H7v6h6V7z"/>
                </svg>
                <span><strong>Model:</strong> {data.generative_result.model_name || 'DialoGPT-small + LoRA'}</span>
              </div>
              <div className="flex items-center gap-2 text-gray-600">
                <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
                </svg>
                <span><strong>Response time:</strong> {data.generative_result.response_time_ms || 0}ms</span>
              </div>
              <div className="flex items-center gap-2 text-gray-600">
                <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M9 2a2 2 0 00-2 2v8a2 2 0 002 2h6a2 2 0 002-2V6.414A2 2 0 0016.414 5L14 2.586A2 2 0 0012.586 2H9z"/>
                </svg>
                <span><strong>Trained on:</strong> {data.generative_result.model_dataset || 'SMU University FAQ Dataset (Saint Mary\'s University, Canada)'}</span>
              </div>
              {data.generative_result.disclaimer && (
                <div className="mt-2 p-2 bg-purple-100 border border-purple-300 rounded text-purple-800 italic">
                  <p className="text-xs leading-relaxed">{data.generative_result.disclaimer}</p>
                </div>
              )}
            </div>
          </div>
        ) : (
          <div className="bg-gray-100 border-2 border-gray-300 rounded-2xl p-5 text-center">
            <p className="text-gray-500">Generative not available</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default Message;
