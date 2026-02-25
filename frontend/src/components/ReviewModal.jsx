import React, { useState } from 'react';
import { Check, X, MessageSquare, AlertOctagon } from 'lucide-react';

const ReviewModal = ({ isOpen, data, filename, onSubmit }) => {
    const [feedback, setFeedback] = useState('');

    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-in fade-in duration-300">
            <div className="bg-white rounded-2xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-hidden flex flex-col">
                {/* Header */}
                <div className="px-6 py-4 bg-yellow-50 border-b border-yellow-100 flex items-center gap-3">
                    <div className="bg-yellow-100 p-2 rounded-full">
                        <AlertOctagon className="h-6 w-6 text-yellow-600" />
                    </div>
                    <div>
                        <h2 className="text-lg font-bold text-yellow-800">Manager Review Required</h2>
                        <p className="text-sm text-yellow-600">The agent requires your approval to proceed.</p>
                        {filename && (
                            <p className="text-md font-semibold text-yellow-800 mt-1">{filename}</p>
                        )}
                        {!filename && data?.candidate_id && (
                            <p className="text-xs text-yellow-600 font-mono mt-1">ID: {data.candidate_id}</p>
                        )}
                    </div>
                </div>

                {/* Content */}
                <div className="p-6 overflow-y-auto flex-1">
                    <div className="prose prose-sm max-w-none bg-gray-50 p-4 rounded-xl border border-gray-100 mb-6">
                        <h4 className="font-semibold text-gray-700 mb-2">Agent Report:</h4>
                        <pre className="whitespace-pre-wrap font-sans text-sm text-gray-600">{data?.report}</pre>
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center gap-2">
                            <MessageSquare className="h-4 w-4" />
                            Feedback / Revision Instructions
                        </label>
                        <textarea
                            className="w-full rounded-xl border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 min-h-[100px] p-3 text-sm border resize-none"
                            placeholder="Enter feedback if requesting a revision (e.g., 'Check for specific certification')..."
                            value={feedback}
                            onChange={(e) => setFeedback(e.target.value)}
                        />
                    </div>
                </div>

                {/* Footer */}
                <div className="px-6 py-4 bg-gray-50 border-t border-gray-100 flex gap-3 justify-end">
                    <button
                        onClick={() => onSubmit(false, feedback)}
                        className="px-4 py-2 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 font-medium transition-colors flex items-center gap-2"
                    >
                        <X className="h-4 w-4" />
                        Request Revision
                    </button>
                    <button
                        onClick={() => onSubmit(true, feedback)}
                        className="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 font-medium shadow-sm transition-colors flex items-center gap-2"
                    >
                        <Check className="h-4 w-4" />
                        Approve Candidate
                    </button>
                </div>
            </div>
        </div>
    );
};

export default ReviewModal;
